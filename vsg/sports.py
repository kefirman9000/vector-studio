"""Sports and fitness: sports balls, gym and fitness doodles, and a running track background. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, luminance, \
    regular_polygon
from .params import S, cells, count, blocked, get
from .layout import points

STYLES = {
    "balls": "Sports balls",
    "fitness": "Gym and fitness",
    "track": "Running track lanes",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["sport", "sports", "game", "active", "competition"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 18, "ss_categories": ["Sports/Recreation", "Backgrounds/Textures"]}


def soccer(doc, x, y, r, a):
    doc.add("Balls", Shape(circle(x, y, r), fill="#FFFFFF", stroke="#263238", width=r * 0.05))
    doc.add("Balls", Shape(regular_polygon(x, y, r * 0.3, 5, rot=a - math.pi / 2), fill="#263238"))
    for k in range(5):
        t = a - math.pi / 2 + k * math.tau / 5
        cx, cy = x + math.cos(t) * r * 0.78, y + math.sin(t) * r * 0.78
        doc.add("Balls", Shape(regular_polygon(cx, cy, r * 0.24, 5, rot=t + math.pi / 2), fill="#263238"))
        doc.add("Balls", Shape(polygon([(x + math.cos(t) * r * 0.3, y + math.sin(t) * r * 0.3), (cx - math.cos(t) * r * 0.2, cy - math.sin(t) * r * 0.2)],
                                       closed=False), stroke="#263238", width=r * 0.04))
    doc.add("Balls", Shape(circle(x, y, r), stroke="#263238", width=r * 0.05))


def basketball(doc, x, y, r, a):
    doc.add("Balls", Shape(circle(x, y, r), fill="#F57C00"))
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + (u * ca - v * sa) * r, y + (u * sa + v * ca) * r)
    lw = r * 0.05
    doc.add("Balls", Shape(polygon([T(-1, 0), T(1, 0)], closed=False), stroke="#3E2723", width=lw))
    doc.add("Balls", Shape(polygon([T(0, -1), T(0, 1)], closed=False), stroke="#3E2723", width=lw))
    for sx in (-1, 1):
        doc.add("Balls", Shape(smooth_open([T(sx * 0.62, -0.78), T(sx * 0.4, 0), T(sx * 0.62, 0.78)]), stroke="#3E2723", width=lw))
    doc.add("Balls", Shape(circle(x, y, r), stroke="#3E2723", width=lw))


def tennis(doc, x, y, r, a):
    doc.add("Balls", Shape(circle(x, y, r), fill="#D4E157"))
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + (u * ca - v * sa) * r, y + (u * sa + v * ca) * r)
    for sx in (-1, 1):
        doc.add("Balls", Shape(smooth_open([T(sx * 0.98, -0.25), T(sx * 0.55, 0), T(sx * 0.98, 0.25)]), stroke="#FFFFFF", width=r * 0.08))
    doc.add("Balls", Shape(smooth_open([T(-0.2, -0.98), T(0, -0.55), T(0.2, -0.98)]), stroke="#FFFFFF", width=r * 0.08))
    doc.add("Balls", Shape(smooth_open([T(-0.2, 0.98), T(0, 0.55), T(0.2, 0.98)]), stroke="#FFFFFF", width=r * 0.08))


def baseball(doc, x, y, r, a):
    doc.add("Balls", Shape(circle(x, y, r), fill="#FAFAFA", stroke="#B0BEC5", width=r * 0.04))
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + (u * ca - v * sa) * r, y + (u * sa + v * ca) * r)
    for sx in (-1, 1):
        pts = [T(sx * (0.62 - 0.25 * math.cos(t)), math.sin(t) * 0.85) for t in [-1.2 + 2.4 * k / 10 for k in range(11)]]
        doc.add("Balls", Shape(smooth_open(pts), stroke="#E53935", width=r * 0.04))
        for (px, py) in pts[1:-1]:
            doc.add("Balls", Shape(polygon([(px - r * 0.06, py - r * 0.03), (px + r * 0.06, py + r * 0.03)], closed=False), stroke="#E53935", width=r * 0.03))


def football(doc, x, y, r, a):
    doc.add("Balls", Shape(ellipse(x, y, r * 1.1, r * 0.68, a), fill="#8D4B2A"))
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + (u * ca - v * sa) * r, y + (u * sa + v * ca) * r)
    doc.add("Balls", Shape(polygon([T(-0.4, 0), T(0.4, 0)], closed=False), stroke="#FFFFFF", width=r * 0.06))
    for k in range(5):
        u = -0.3 + k * 0.15
        doc.add("Balls", Shape(polygon([T(u, -0.1), T(u, 0.1)], closed=False), stroke="#FFFFFF", width=r * 0.05))
    for sx in (-1, 1):
        doc.add("Balls", Shape(polygon([T(sx * 0.75, -0.42), T(sx * 0.75, 0.42)], closed=False), stroke="#FFFFFF", width=r * 0.05))


def volleyball(doc, x, y, r, a):
    doc.add("Balls", Shape(circle(x, y, r), fill="#FFFFFF", stroke="#1565C0", width=r * 0.05))
    for k in range(3):
        t = a + k * math.tau / 3
        pts = [(x + math.cos(t + q) * r * d, y + math.sin(t + q) * r * d) for q, d in ((0, 0), (0.3, 0.5), (0.6, 0.98))]
        doc.add("Balls", Shape(smooth_open(pts), stroke="#1565C0", width=r * 0.05))
        mid = (x + math.cos(t + 1.0) * r * 0.65, y + math.sin(t + 1.0) * r * 0.65)
        doc.add("Balls", Shape(smooth_open([(x + math.cos(t + 0.35) * r * 0.55, y + math.sin(t + 0.35) * r * 0.55), mid,
                                            (x + math.cos(t + 1.6) * r * 0.98, y + math.sin(t + 1.6) * r * 0.98)]), stroke="#FFC107", width=r * 0.05))


BALLS = [soccer, basketball, tennis, baseball, football, volleyball]


def balls(rng, W, H, pal):
    bg = pal.bg if rng.random() < 0.6 else rng.choice(["#2E7D32", "#1E3A5F", "#F5F5F5", "#263238"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.13, 0.18))
    pts, tilt, _ = points(rng, W, H, cell, 300)
    for (x, y) in pts:
        rng.choice(BALLS)(doc, x, y, cell * rng.uniform(0.3, 0.38), rng.uniform(0, math.tau) * max(tilt, 0.2))
    return doc, _info("balls", "Sports Balls Background", ["soccer ball", "basketball", "tennis ball", "baseball", "football"],
                      ["volleyball", "team sports", "athletics", "play", "school sports", "fitness"], ["#F57C00", "#D4E157"], bg)


def _R(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def dumbbell(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Gym", Shape(polygon([T(-s * 0.3, -s * 0.03), T(s * 0.3, -s * 0.03), T(s * 0.3, s * 0.03), T(-s * 0.3, s * 0.03)]), fill="#90A4AE"))
    for sx in (-1, 1):
        for d, h in ((0.22, 0.22), (0.32, 0.16)):
            doc.add("Gym", Shape(polygon([T(sx * s * d - s * 0.045, -s * h), T(sx * s * d + s * 0.045, -s * h), T(sx * s * d + s * 0.045, s * h),
                                          T(sx * s * d - s * 0.045, s * h)]), fill=col if d == 0.22 else shade(col, -0.2)))


def kettlebell(doc, x, y, s, a, col):
    doc.add("Gym", Shape(smooth_open([(x - s * 0.18, y - s * 0.05), (x - s * 0.2, y - s * 0.35), (x, y - s * 0.42), (x + s * 0.2, y - s * 0.35), (x + s * 0.18, y - s * 0.05)]),
                         stroke="#37474F", width=s * 0.08, cap="round"))
    doc.add("Gym", Shape(smooth_closed([(x - s * 0.32, y + s * 0.1), (x - s * 0.22, y - s * 0.15), (x + s * 0.22, y - s * 0.15), (x + s * 0.32, y + s * 0.1),
                                        (x + s * 0.2, y + s * 0.38), (x - s * 0.2, y + s * 0.38)], tension=0.8), fill="#37474F"))
    doc.add("Gym", Shape(circle(x, y + s * 0.12, s * 0.1), fill=col))


def sneaker(doc, x, y, s, a, col):
    T = _R(x, y, a * 0.3)
    doc.add("Gym", Shape(smooth_closed([T(-s * 0.42, s * 0.12), T(-s * 0.4, -s * 0.18), T(-s * 0.15, -s * 0.2), T(0, -s * 0.05), T(s * 0.3, 0.0),
                                        T(s * 0.45, s * 0.1), T(s * 0.42, s * 0.15)], tension=0.6), fill=col))
    doc.add("Gym", Shape(polygon([T(-s * 0.43, s * 0.12), T(s * 0.44, s * 0.12), T(s * 0.42, s * 0.2), T(-s * 0.42, s * 0.2)]), fill="#FFFFFF"))
    for k in range(3):
        doc.add("Gym", Shape(polygon([T(-s * 0.12 + k * s * 0.07, -s * 0.12), T(-s * 0.06 + k * s * 0.07, -s * 0.04)], closed=False), stroke="#FFFFFF", width=s * 0.025))
    doc.add("Gym", Shape(smooth_open([T(-s * 0.3, s * 0.0), T(0, s * 0.05), T(s * 0.25, s * 0.06)]), stroke=shade(col, 0.3), width=s * 0.03, cap="round"))


def bottle(doc, x, y, s, a, col):
    T = _R(x, y, a * 0.4)
    doc.add("Gym", Shape(smooth_closed([T(-s * 0.14, -s * 0.28), T(s * 0.14, -s * 0.28), T(s * 0.16, s * 0.42), T(-s * 0.16, s * 0.42)], tension=0.15), fill=col))
    doc.add("Gym", Shape(polygon([T(-s * 0.08, -s * 0.28), T(s * 0.08, -s * 0.28), T(s * 0.08, -s * 0.4), T(-s * 0.08, -s * 0.4)]), fill="#37474F"))
    doc.add("Gym", Shape(polygon([T(-s * 0.15, -s * 0.0), T(s * 0.15, -s * 0.0), T(s * 0.15, s * 0.12), T(-s * 0.15, s * 0.12)]), fill=shade(col, 0.35)))


def stopwatch(doc, x, y, s, a, col):
    doc.add("Gym", Shape(rect(x - s * 0.06, y - s * 0.45, s * 0.12, s * 0.1), fill="#37474F"))
    doc.add("Gym", Shape(circle(x, y, s * 0.34), fill=col))
    doc.add("Gym", Shape(circle(x, y, s * 0.27), fill="#FFFFFF"))
    doc.add("Gym", Shape(polygon([(x, y), (x + s * 0.12, y - s * 0.15)], closed=False), stroke="#263238", width=s * 0.04, cap="round"))


GYM = [dumbbell, kettlebell, sneaker, bottle, stopwatch, dumbbell]


def fitness(rng, W, H, pal):
    bg = rng.choice(["#F5F5F5", "#E3F2FD", "#FFF3E0", "#ECEFF1", "#212121", "#E8F5E9"])
    cols = [c for c in pal.colors if contrast(c, bg) > 1.6] or ["#FF5252", "#40C4FF", "#FFD740"]
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.14, 0.18))
    pts, tilt, _ = points(rng, W, H, cell, 300)
    for (x, y) in pts:
        rng.choice(GYM)(doc, x, y, cell * 0.85, rng.uniform(-0.8, 0.8) * tilt, rng.choice(cols))
    return doc, _info("fitness", "Gym and Fitness Doodles", ["dumbbell", "kettlebell", "sneakers", "water bottle", "stopwatch"],
                      ["workout", "gym", "training", "healthy lifestyle", "exercise", "bodybuilding"], cols[:3], bg)


def track(rng, W, H, pal):
    bg = rng.choice(["#C0392B", "#D35400", "#1565C0", "#2E7D32", "#6A1B9A"])
    doc = Doc(W, H, bg)
    lanes = rng.randint(5, 8)
    cx, cy = W * rng.uniform(-0.1, 0.25), H * rng.uniform(1.1, 1.5)
    R0 = math.hypot(W, H) * rng.uniform(0.45, 0.6)
    gap = min(W, H) * 0.09
    lw = gap * 0.08
    for k in range(lanes + 1):
        r = R0 + k * gap
        pts = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in [math.pi * (1.0 + 0.8 * i / 60) for i in range(61)]]
        doc.add("Lanes", Shape(smooth_open(pts), stroke="#FFFFFF", width=lw, cap="butt"))
    a_start = rng.uniform(1.3, 1.6) * math.pi
    for k in range(lanes):
        r1, r2 = R0 + k * gap, R0 + (k + 1) * gap
        a = a_start + k * 0.02
        doc.add("Marks", Shape(polygon([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + r2 * math.cos(a), cy + r2 * math.sin(a))], closed=False),
                               stroke="#FFFFFF", width=lw * 1.5))
        mid = (R0 + (k + 0.5) * gap)
        px, py = cx + mid * math.cos(a + 0.04), cy + mid * math.sin(a + 0.04)
        from .lettering import text
        for sh in text(str(k + 1), px, py, gap * 0.45, None, "#FFFFFF", 1.4)[0]:
            doc.add("Numbers", sh)
    doc.add("Field", Shape(circle(cx, cy, R0 - gap * 0.3), fill=rng.choice(["#43A047", "#66BB6A", "#388E3C"])))
    return doc, _info("track", "Running Track Lanes", ["running track", "athletics track", "lanes", "stadium", "race"],
                      ["marathon", "olympics", "sprint", "athletics", "start line", "competition"], [bg, "#FFFFFF"], bg)


GENERATORS = {"balls": balls, "fitness": fitness, "track": track}


from . import iso as _iso      # noqa: E402  (loads iso2 through iso, avoiding a circular import)
_i2 = _iso._i2
def track_lanes(rng, W, H, pal):
    """A close, low view down the running lanes: tartan surface, white lines, big lane numbers and a start line,
    in perspective, optionally curving into the bend."""
    from .lettering import text
    tartan = rng.choice(["#C2412D", "#B93A2B", "#D0532F", "#1F5FA8", "#2F7D4F", "#7A3E9D", "#C2412D"])
    doc = Doc(W, H, tartan)
    lanes = rng.choice([6, 8, 8, 9])
    lw_ = 1.22
    f = W * rng.uniform(0.5, 0.75)
    camh = rng.uniform(2.2, 3.4)
    horizon = H * rng.uniform(-0.35, 0.08)                   # often above the frame, so the track fills the picture
    camx = lanes * lw_ * rng.uniform(0.3, 0.7)
    bend = rng.choice([0.0, 0.0, rng.uniform(0.004, 0.012) * rng.choice([-1, 1])])
    tilt = rng.uniform(-0.25, 0.25)

    def Pj(x, z):
        x = x + bend * z * z
        sx = W / 2 + (x - camx) * f / z
        sy = horizon + camh * f / z
        # turn the view a little so lanes run diagonally
        cx, cy = W / 2, H / 2
        return cx + (sx - cx) * math.cos(tilt) - (sy - cy) * math.sin(tilt), cy + (sx - cx) * math.sin(tilt) + (sy - cy) * math.cos(tilt)

    z0, z1 = 0.6, 60.0
    zs = [z0 * (z1 / z0) ** (i / 60) for i in range(61)]
    shade_l = shade(tartan, -0.06)
    for k in range(lanes):                                   # alternate lane tint a touch
        if k % 2:
            pts = [Pj(k * lw_, z) for z in zs] + [Pj((k + 1) * lw_, z) for z in zs[::-1]]
            doc.add("Lanes", Shape(polygon(pts), fill=shade_l))
    edge = rng.choice(["#2E7D32", "#43A047", "#9E9E9E"])
    for side in (-1, 1):                                     # infield/outfield beyond the lanes
        xa = -40 if side < 0 else lanes * lw_
        xb = 0 if side < 0 else lanes * lw_ + 40
        pts = [Pj(xa, z) for z in zs] + [Pj(xb, z) for z in zs[::-1]]
        doc.add("Field", Shape(polygon(pts), fill=edge if side < 0 else shade(tartan, -0.15)))
    w = 0.05
    for k in range(lanes + 1):
        x = k * lw_
        pts = [Pj(x - w, z) for z in zs] + [Pj(x + w, z) for z in zs[::-1]]
        doc.add("Lines", Shape(polygon(pts), fill="#FFFFFF"))
    zstart = rng.uniform(4.5, 7.0)
    while zstart > 1.5 and Pj(lanes * lw_ / 2, zstart + 1.2)[1] < H * rng.uniform(0.28, 0.4):
        zstart *= 0.9                                         # keep the painted numbers well inside the picture
    for dz in (0.0,):                                        # start line and staggered marks
        pts = [Pj(0, zstart), Pj(lanes * lw_, zstart), Pj(lanes * lw_, zstart + 0.1), Pj(0, zstart + 0.1)]
        doc.add("Lines", Shape(polygon(pts), fill="#FFFFFF"))
    for k in range(lanes):
        zz = zstart + 6 + k * 0.9
        pts = [Pj(k * lw_ + 0.05, zz), Pj((k + 1) * lw_ - 0.05, zz), Pj((k + 1) * lw_ - 0.05, zz + 0.08), Pj(k * lw_ + 0.05, zz + 0.08)]
        doc.add("Lines", Shape(polygon(pts), fill="#FFFFFF"))
    for k in range(lanes):                                   # painted numbers lying on the track
        cxw, czw = (k + 0.5) * lw_, zstart + 1.2
        from . import fonts as _F
        sh = _F.text("montserrat_bold", str(k + 1), 0, 0, 100, None, "#FFFFFF")[0]
        a_, b_ = Pj(cxw, czw), Pj(cxw + 0.55, czw)
        ksc = math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / 100          # glyph px -> screen px here
        for g in sh:
            m = g.path.map(lambda x, y, cxw=cxw, czw=czw: Pj(cxw + x / 100 * 0.55, czw - y / 100 * 0.9))
            doc.add("Numbers", Shape(m, fill=g.fill and "#FFFFFF", stroke=g.stroke and "#FFFFFF", width=g.width * ksc, cap=g.cap,
                                     join=g.join, evenodd=g.evenodd))
    return doc, _info("track", "Running Track Lanes", ["running track", "athletics track", "lanes", "lane numbers", "start line"],
                      ["marathon", "olympics", "sprint", "athletics", "race", "competition", "stadium"], [tartan, "#FFFFFF"], tartan)


def _track(rng, W, H, pal):
    if rng.random() < 0.55:
        return track_lanes(rng, W, H, pal)
    return _i2.track(rng, W, H, pal, "track")


GENERATORS["track"] = _track

from . import balls3d as _b3      # noqa: E402  shaded 3D sports balls
GENERATORS["balls"] = _b3.balls

from . import sports3 as _s3      # noqa: E402  more sports vectors
for _k in ['score_bug', 'gameday_poster', 'bracket', 'equipment_icons', 'jersey', 'sports_awards', 'stadium_bg', 'sport_pattern', 'field_closeup', 'big_game']:
    STYLES[_k] = _s3.STYLES[_k]
    GENERATORS[_k] = _s3.GENERATORS[_k]

from . import arena as _ar      # noqa: E402  isometric stadium, spotlight hero
STYLES.update(_ar.STYLES)
GENERATORS.update(_ar.GENERATORS)

from . import sports4 as _s4    # noqa: E402  flat gear sets, cartoon and collage stadiums, bracket, low-poly rays, esports stage
STYLES.update(_s4.STYLES)
GENERATORS.update(_s4.GENERATORS)

from . import art7 as _a7s      # noqa: E402  racing flags, varsity patches
for _k, (_label, _fn) in _a7s.SPORTS.items():
    STYLES[_k] = _label
    GENERATORS[_k] = _fn
