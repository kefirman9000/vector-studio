"""Sports fields & plays: top-view soccer, basketball, American football, tennis, volleyball and ice hockey fields drawn to
real proportions, blank or with a play diagram (X and O players, run arrows, dashed pass arrows), in realistic,
chalkboard or minimal flat looks; plus sets of four court diagrams."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, polygon, smooth_open, shade, mix
from .brand import Pen

SPORTS = {
    #           length, width (m), run-off
    "soccer": (105.0, 68.0, 5.0),
    "basketball": (28.0, 15.0, 2.0),
    "football": (109.7, 48.8, 4.0),
    "tennis": (23.77, 10.97, 5.0),
    "volleyball": (18.0, 9.0, 3.0),
    "hockey": (60.0, 26.0, 2.0),
}
NAMES = {"soccer": "Soccer Field", "basketball": "Basketball Court", "football": "American Football Field",
         "tennis": "Tennis Court", "volleyball": "Volleyball Court", "hockey": "Ice Hockey Rink"}
LOOKS = {
    "real": {"soccer": ("#3E8E41", "#358238"), "basketball": ("#D9A066", "#C98F55"), "football": ("#3E8E41", "#358238"),
             "tennis": ("#3A6EA5", "#5B8F4E"), "volleyball": ("#E07A3F", "#3A6EA5"), "hockey": ("#F4F8FB", "#DDE7EE"),
             "line": "#FFFFFF", "bg": "#2B2B2B", "x": "#FFFFFF", "o": "#FFD166", "arrow": "#FFFFFF"},
    "chalk": {"line": "#F2F2EE", "bg": "#2F4F3E", "field": "#2F4F3E", "x": "#F2F2EE", "o": "#FFE082", "arrow": "#F2F2EE"},
    "minimal": {"line": "#1F2937", "bg": "#F3F4F6", "field": "#FFFFFF", "x": "#2563EB", "o": "#DC2626", "arrow": "#111827"},
    "night": {"line": "#9AD1FF", "bg": "#0B1324", "field": "#0F1B33", "x": "#9AD1FF", "o": "#FFB86B", "arrow": "#E5F2FF"},
    "pastel": {"line": "#FFFFFF", "bg": "#F6F1EA", "field": "#9CC5A1", "x": "#3D5A80", "o": "#E07A5F", "arrow": "#FFFFFF"},
    "whiteboard": {"line": "#1E3A8A", "bg": "#E5E7EB", "field": "#FAFAFA", "x": "#DC2626", "o": "#1E3A8A", "arrow": "#111827"},
    "retro": {"line": "#FDF0D5", "bg": "#3D2B1F", "field": "#C1642B", "x": "#FDF0D5", "o": "#F2CC8F", "arrow": "#FDF0D5"},
}


class F:
    """Field coordinates (u along the length, v across, metres, origin at the centre) mapped onto the canvas."""

    def __init__(self, pen, cx, cy, scale, rot, lw, col):
        self.pen, self.cx, self.cy, self.k, self.rot, self.lw, self.col = pen, cx, cy, scale, rot, lw, col

    def to(self, u, v):
        if self.rot:
            u, v = -v, u
        return (self.cx + u * self.k, self.cy + v * self.k)

    def poly(self, pts, closed=False, fill=None, w=1.0, col=None):
        P = [self.to(u, v) for u, v in pts]
        p = Path().M(*P[0])
        for q in P[1:]:
            p.L(*q)
        if closed:
            p.Z()
        if fill:
            self.pen(p, fill=fill)
        else:
            self.pen(p, stroke=col or self.col, width=self.lw * w, cap="butt" if closed else "round", join="miter")

    def rect(self, u, v, w, h, fill=None, lw=1.0):
        self.poly([(u, v), (u + w, v), (u + w, v + h), (u, v + h)], True, fill, lw)

    def arc(self, u, v, r, a0, a1, w=1.0, n=48, col=None):
        self.poly([(u + r * math.cos(a0 + (a1 - a0) * i / n), v + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)], w=w, col=col)

    def circ(self, u, v, r, fill=None, w=1.0):
        x, y = self.to(u, v)
        if fill:
            self.pen(circle(x, y, r * self.k), fill=fill)
        else:
            self.pen(circle(x, y, r * self.k), stroke=self.col, width=self.lw * w)

    def dot(self, u, v, r_px, col):
        x, y = self.to(u, v)
        self.pen(circle(x, y, r_px), fill=col)


def _surface(f, sport, L, Wd, run, look):
    if "field" in look:
        f.rect(-L / 2 - run, -Wd / 2 - run, L + 2 * run, Wd + 2 * run, fill=look["field"])
        return
    c0, c1 = look[sport]
    f.rect(-L / 2 - run, -Wd / 2 - run, L + 2 * run, Wd + 2 * run, fill=c1 if sport in ("tennis", "volleyball") else shade(c0, -0.1))
    if sport in ("soccer", "football"):
        n = 12 if sport == "soccer" else 10
        for i in range(n):
            f.rect(-L / 2 + L * i / n, -Wd / 2, L / n, Wd, fill=c0 if i % 2 else c1)
    elif sport in ("tennis", "volleyball"):
        f.rect(-L / 2, -Wd / 2, L, Wd, fill=c0)
    elif sport == "basketball":
        for i in range(int(Wd / 0.9)):
            f.rect(-L / 2, -Wd / 2 + i * 0.9, L, 0.9, fill=c0 if i % 2 else c1)
    else:
        f.rect(-L / 2, -Wd / 2, L, Wd, fill=c0)


def _markings(f, sport, L, Wd, look):
    hl, hw = L / 2, Wd / 2
    if sport != "hockey":
        f.rect(-hl, -hw, L, Wd)
    if sport == "soccer":
        f.poly([(0, -hw), (0, hw)])
        f.circ(0, 0, 9.15)
        f.dot(0, 0, f.lw * 1.6, f.col)
        for s in (-1, 1):
            f.poly([(s * hl, -20.16), (s * (hl - 16.5), -20.16), (s * (hl - 16.5), 20.16), (s * hl, 20.16)])
            f.poly([(s * hl, -9.16), (s * (hl - 5.5), -9.16), (s * (hl - 5.5), 9.16), (s * hl, 9.16)])
            f.dot(s * (hl - 11), 0, f.lw * 1.4, f.col)
            a = math.acos(5.5 / 9.15)
            f.arc(s * (hl - 11), 0, 9.15, (math.pi if s > 0 else 0) - a, (math.pi if s > 0 else 0) + a)
            f.poly([(s * hl, -3.66), (s * (hl + 2), -3.66), (s * (hl + 2), 3.66), (s * hl, 3.66)])
            for t in (-1, 1):
                mid = math.atan2(-t, -s)                     # corner arcs face into the field
                f.arc(s * hl, t * hw, 1, mid - math.pi / 4, mid + math.pi / 4, n=12)
    elif sport == "basketball":
        f.poly([(0, -hw), (0, hw)])
        f.circ(0, 0, 1.8)
        for s in (-1, 1):
            x0 = s * hl
            x1 = s * (hl - 5.8)
            f.poly([(x0, -2.45), (x1, -2.45), (x1, 2.45), (x0, 2.45)])
            f.arc(x1, 0, 1.8, -math.pi / 2, math.pi / 2) if s < 0 else f.arc(x1, 0, 1.8, math.pi / 2, 3 * math.pi / 2)
            hoop = s * (hl - 1.575)
            a = math.asin(6.6 / 6.75)
            f.poly([(x0, -6.6), (s * (hl - 2.99), -6.6)])
            f.poly([(x0, 6.6), (s * (hl - 2.99), 6.6)])
            base = math.pi if s > 0 else 0
            f.arc(hoop, 0, 6.75, base - a, base + a)
            f.circ(hoop, 0, 0.23)
            f.poly([(s * (hl - 1.2), -0.9), (s * (hl - 1.2), 0.9)], w=1.4)
    elif sport == "football":
        ez = 9.14
        f.poly([(-hl + ez, -hw), (-hl + ez, hw)], w=1.6)
        f.poly([(hl - ez, -hw), (hl - ez, hw)], w=1.6)
        for i in range(1, 20):
            x = -hl + ez + i * 4.572
            f.poly([(x, -hw), (x, hw)], w=1.0 if i % 2 == 0 else 0.6)
            for t in (-1, 1):
                for yy in (t * 7.0, t * (hw - 1.0)):
                    if i % 2 == 1:
                        f.poly([(x - 0.4, yy), (x + 0.4, yy)], w=0.6)
        for i in range(1, 10):
            x = -hl + ez + i * 9.144
            num = str(min(i, 10 - i) * 10)
            for t in (-1, 1):
                px, py = f.to(x, t * (hw - 4.5))
                f.pen.text(num, px, py, f.k * 1.7, f.col, None, 1.6)
    elif sport == "tennis":
        sw = 8.23 / 2
        f.poly([(-hl, -sw), (hl, -sw)])
        f.poly([(-hl, sw), (hl, sw)])
        f.poly([(-6.4, -sw), (-6.4, sw)])
        f.poly([(6.4, -sw), (6.4, sw)])
        f.poly([(-6.4, 0), (6.4, 0)])
        f.poly([(0, -hw - 0.9), (0, hw + 0.9)], w=1.8)
        for s in (-1, 1):
            f.poly([(s * hl, 0), (s * (hl - 0.3), 0)])
    elif sport == "volleyball":
        f.poly([(0, -hw - 1), (0, hw + 1)], w=1.8)
        for s in (-1, 1):
            f.poly([(s * 3, -hw), (s * 3, hw)])
    else:                                                  # hockey rink with rounded corners
        r = 8.5
        pts = []
        for (cx_, cy_, a0) in ((hl - r, -hw + r, -math.pi / 2), (hl - r, hw - r, 0), (-hl + r, hw - r, math.pi / 2), (-hl + r, -hw + r, math.pi)):
            for i in range(13):
                a = a0 + (math.pi / 2) * i / 12
                pts.append((cx_ + r * math.cos(a), cy_ + r * math.sin(a)))
        f.poly(pts, True, w=1.6)
        f.poly([(0, -hw), (0, hw)], w=2.2, col="#D62828")
        for s in (-1, 1):
            f.poly([(s * 7.6, -hw), (s * 7.6, hw)], w=2.2, col="#1D4ED8")
            f.poly([(s * (hl - 4), -hw + 0.6), (s * (hl - 4), hw - 0.6)], w=0.8, col="#D62828")
            for t in (-1, 1):
                f.circ(s * (hl - 10), t * 6.7, 4.5)
                f.dot(s * (hl - 10), t * 6.7, f.lw * 2.5, "#D62828")
            f.arc(s * (hl - 4), 0, 1.8, math.pi / 2 if s > 0 else -math.pi / 2, 3 * math.pi / 2 if s > 0 else math.pi / 2, w=0.8, col="#D62828")
        f.circ(0, 0, 4.5)
        f.dot(0, 0, f.lw * 2, "#1D4ED8")


def _arrow(f, pts, col, dashed, lw, head):
    P = [f.to(u, v) for u, v in pts]
    curve = smooth_open(P) if len(P) > 2 else Path().M(*P[0]).L(*P[1])
    if dashed:
        seq = []
        for c in curve.cmds:
            seq += [(c[i], c[i + 1]) for i in range(1, len(c) - 1, 2)]
        on, acc, d, g = True, 0.0, head * 1.2, head * 0.8
        for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
            Lg = math.hypot(x1 - x0, y1 - y0) or 1e-9
            t = 0.0
            while t < Lg:
                stp = min((d if on else g) - acc, Lg - t)
                if on:
                    f.pen(Path().M(x0 + (x1 - x0) * t / Lg, y0 + (y1 - y0) * t / Lg).L(x0 + (x1 - x0) * (t + stp) / Lg, y0 + (y1 - y0) * (t + stp) / Lg),
                          stroke=col, width=lw)
                t += stp
                acc += stp
                if acc >= (d if on else g) - 1e-9:
                    acc, on = 0.0, not on
    else:
        f.pen(curve, stroke=col, width=lw)
    (ax, ay), (bx, by) = P[-2], P[-1]
    a = math.atan2(by - ay, bx - ax)
    f.pen(polygon([(bx + head * math.cos(a), by + head * math.sin(a)), (bx + head * 0.6 * math.cos(a + 2.4), by + head * 0.6 * math.sin(a + 2.4)),
                   (bx + head * 0.6 * math.cos(a - 2.4), by + head * 0.6 * math.sin(a - 2.4))]), fill=col)


def _play(f, rng, sport, L, Wd, look, size):
    """X attackers moving right, O defenders, a few run and pass arrows."""
    hl, hw = L / 2, Wd / 2
    n = {"soccer": 6, "basketball": 5, "football": 7, "tennis": 2, "volleyball": 4, "hockey": 5}[sport]
    xs = []
    for i in range(n):
        u = rng.uniform(-hl * 0.55, hl * 0.25) if sport not in ("tennis", "volleyball") else rng.uniform(-hl * 0.85, -hl * 0.2)
        v = -hw * 0.75 + 1.5 * hw * (i + 0.5) / n + rng.uniform(-hw * 0.08, hw * 0.08)
        xs.append((u, v))
    os_ = [(u + rng.uniform(hl * 0.12, hl * 0.3) if sport not in ("tennis", "volleyball") else -u * rng.uniform(0.6, 1.0),
            v + rng.uniform(-hw * 0.12, hw * 0.12)) for u, v in xs[:max(1, n - 1)]]
    lw = size * 0.11
    head = size * 0.65
    for k, (u, v) in enumerate(xs[:min(4, n)]):
        tgt = (min(hl * 0.85, u + rng.uniform(hl * 0.25, hl * 0.55)), max(-hw * 0.9, min(hw * 0.9, v + rng.uniform(-hw * 0.4, hw * 0.4))))
        mid = ((u + tgt[0]) / 2 + rng.uniform(-2, 2), (v + tgt[1]) / 2 + rng.uniform(-hw * 0.2, hw * 0.2))
        _arrow(f, [(u + size / f.k * 0.9, v), mid, tgt], look["arrow"], False, lw, head)
    a, b = rng.sample(range(n), 2) if n > 1 else (0, 0)
    if a != b:
        _arrow(f, [xs[a], ((xs[a][0] + xs[b][0]) / 2, (xs[a][1] + xs[b][1]) / 2), (xs[b][0] - size / f.k, xs[b][1])], look["arrow"], True, lw * 0.9, head)
    for u, v in os_:
        x, y = f.to(u, v)
        f.pen(circle(x, y, size * 0.8), stroke=look["o"], width=lw * 1.3)
    for u, v in xs:
        x, y = f.to(u, v)
        d = size * 0.7
        f.pen(Path().M(x - d, y - d).L(x + d, y + d), stroke=look["x"], width=lw * 1.4)
        f.pen(Path().M(x - d, y + d).L(x + d, y - d), stroke=look["x"], width=lw * 1.4)
    bu, bv = xs[0]
    f.dot(bu + 1.2 * size / f.k, bv - 1.2 * size / f.k, size * 0.35, "#FFFFFF" if look["arrow"] != "#111827" else "#111827")


def _draw(pen, rng, sport, x, y, w, h, look, play):
    L, Wd, run = SPORTS[sport]
    rot = h > w * 1.15
    tl, tw = L + 2 * run, Wd + 2 * run
    k = min((h if rot else w) / tl, (w if rot else h) / tw)
    f = F(pen, x + w / 2, y + h / 2, k, rot, max(1.0, min(w, h) * 0.0032), look["line"])
    _surface(f, sport, L, Wd, run, look)
    _markings(f, sport, L, Wd, look)
    if play:
        _play(f, rng, sport, L, Wd, look, min(w, h) * 0.03)
    return f


def sports_field(rng, W, H, pal):
    sport = rng.choice(list(SPORTS))
    lk = rng.choice(list(LOOKS))
    look = LOOKS[lk]
    play = rng.random() < 0.6
    doc = Doc(W, H, look["bg"])
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.06
    _draw(pen, rng, sport, m, m, W - 2 * m, H - 2 * m, look, play)
    nm = NAMES[sport]
    lw_ = {"real": "Realistic", "chalk": "Chalkboard", "minimal": "Minimal Flat", "night": "Dark Blueprint", "pastel": "Pastel Flat",
           "whiteboard": "Whiteboard", "retro": "Retro Orange"}[lk]
    if play:
        full = (f"{nm} Play Diagram, {lw_} Top View with Player Positions, Run and Pass Arrows, Coaching Tactics Board "
                f"Vector Template for Team Strategy")
        shorts = [f"{nm} Play Diagram with Tactics Arrows", f"{nm} Play Diagram", "Tactics Board"]
        desc = f"{lw_.lower()} top view of a {nm.lower()} with X and O players, run arrows and a dashed pass arrow, for coaching."
    else:
        full = (f"{nm} Top View, {lw_} Diagram with Official Line Markings to Scale, Blank Vector Template for Coaching, "
                f"Sports Apps and Infographics")
        shorts = [f"{nm} Top View with Line Markings", f"{nm} Top View", nm]
        desc = f"{lw_.lower()} top view of a {nm.lower()} with its line markings drawn to real proportions."
    sp = sport if sport != "football" else "american football"
    return doc, {"kind": "infographic", "style": "sports_field", "subject": nm, "motifs": [nm.lower(), "top view", "line markings"],
                 "tags": [sp, nm.lower(), "top view", "court", "field", "diagram", "coaching", "tactics", "playbook", "sports",
                          lk if lk != "real" else "realistic"] + (["play", "strategy", "arrows", "formation"] if play else ["blank", "template"]),
                 "colors": [look["bg"], look["line"]], "bg": look["bg"], "size_class": "design_elements",
                 "title_parts": (full, shorts, desc), "must": [sp, "diagram", "top view"], "generic_key": "sports_field"}


def field_set(rng, W, H, pal):
    lk = rng.choice(list(LOOKS))
    look = LOOKS[lk]
    doc = Doc(W, H, look["bg"])
    pen = Pen(doc)
    s = min(W, H)
    sports = rng.sample(list(SPORTS), 4)
    play = rng.random() < 0.4
    m = s * 0.05
    gw, gh = (W - 3 * m) / 2, (H - 3 * m) / 2
    for i, sp in enumerate(sports):
        x = m + (i % 2) * (gw + m)
        y = m + (i // 2) * (gh + m)
        _draw(pen, rng, sp, x, y, gw, gh * 0.88, look, play)
        pen.text(NAMES[sp].upper(), x + gw / 2, y + gh * 0.95, s * 0.02, look["line"] if lk != "real" else "#FFFFFF", gw * 0.8, 1.5)
    names = [NAMES[sp] for sp in sports]
    lw_ = {"real": "Realistic", "chalk": "Chalkboard", "minimal": "Minimal Flat", "night": "Dark Blueprint", "pastel": "Pastel Flat",
           "whiteboard": "Whiteboard", "retro": "Retro Orange"}[lk]
    full = (f"Sports Fields and Courts Set, {lw_} Top View Diagrams of {', '.join(names[:3])} and {names[3]}, "
            f"Vector Templates for Coaching, Sports Apps and Infographics")
    shorts = ["Sports Fields and Courts Top View Set", "Sports Fields and Courts Set", "Sports Courts Set"]
    desc = f"Set of four {lw_.lower()} top-view sports diagrams: {', '.join(n.lower() for n in names)}."
    return doc, {"kind": "infographic", "style": "field_set", "subject": "Sports Fields Set", "motifs": [n.lower() for n in names],
                 "tags": ["sports", "field", "court", "top view", "diagram", "set", "collection", "coaching", "stadium", "arena"]
                 + [sp if sp != "football" else "american football" for sp in sports], "colors": [look["bg"], look["line"]],
                 "bg": look["bg"], "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["sports field", "court", "top view"], "generic_key": "sports_field"}


STYLES = {"sports_field": "Sports field or court (blank or play)", "field_set": "Set of four courts"}
GENERATORS = {"sports_field": sports_field, "field_set": field_set}


from . import iso as _iso      # noqa: E402  (loads iso2 through iso, avoiding a circular import)
_i2 = _iso._i2
_flat_field = GENERATORS["sports_field"]


def _sports_field(rng, W, H, pal):
    """Isometric stadium or court most of the time; the flat blank court template otherwise."""
    if rng.random() < 0.65:
        return _i2.court(rng, W, H, pal, "sports_field")
    return _flat_field(rng, W, H, pal)


GENERATORS["sports_field"] = _sports_field
