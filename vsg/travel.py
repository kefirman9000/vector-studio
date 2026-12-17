"""Travel and summer: travel doodles, a beach scene and hot air balloons. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix
from .params import S, count, blocked, get
from .layout import points

STYLES = {
    "doodles": "Travel doodles",
    "beach": "Beach scene",
    "balloons": "Hot air balloons",
}

SUNNY = ["#FF6B6B", "#FFB347", "#FFD93D", "#4ECDC4", "#4D96FF", "#F78C6B", "#2EC4B6", "#FF8FB1"]


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["travel", "vacation", "holiday", "tourism", "summer"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 21, "ss_categories": ["Transportation", "Backgrounds/Textures"]}


def _R(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def suitcase(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(smooth_open([T(-s * 0.12, -s * 0.28), T(-s * 0.12, -s * 0.4), T(s * 0.12, -s * 0.4), T(s * 0.12, -s * 0.28)]),
                           stroke=shade(col, -0.3), width=s * 0.05, cap="round"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.38, -s * 0.28), T(s * 0.38, -s * 0.28), T(s * 0.38, s * 0.36), T(-s * 0.38, s * 0.36)], tension=0.15), fill=col))
    for u in (-0.2, 0.2):
        doc.add("Items", Shape(polygon([T(u * s - s * 0.03, -s * 0.28), T(u * s + s * 0.03, -s * 0.28), T(u * s + s * 0.03, s * 0.36), T(u * s - s * 0.03, s * 0.36)]),
                               fill=shade(col, -0.2)))
    doc.add("Items", Shape(circle(*T(s * 0.25, -s * 0.05), s * 0.07), fill="#FFFFFF"))


def plane(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(smooth_closed([T(-s * 0.48, 0), T(-s * 0.4, -s * 0.07), T(s * 0.4, -s * 0.07), T(s * 0.5, 0), T(s * 0.4, s * 0.06), T(-s * 0.4, s * 0.06)],
                                         tension=0.5), fill="#FFFFFF"))
    doc.add("Items", Shape(polygon([T(-s * 0.05, -s * 0.05), T(-s * 0.2, -s * 0.4), T(-s * 0.08, -s * 0.4), T(s * 0.15, -s * 0.05)]), fill=col))
    doc.add("Items", Shape(polygon([T(-s * 0.05, s * 0.05), T(-s * 0.2, s * 0.35), T(-s * 0.08, s * 0.35), T(s * 0.15, s * 0.05)]), fill=shade(col, -0.15)))
    doc.add("Items", Shape(polygon([T(-s * 0.38, -s * 0.05), T(-s * 0.48, -s * 0.22), T(-s * 0.4, -s * 0.22), T(-s * 0.28, -s * 0.05)]), fill=col))
    for k in range(5):
        doc.add("Items", Shape(circle(*T(-s * 0.2 + k * s * 0.1, -s * 0.015), s * 0.018), fill="#90CAF9"))


def camera(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(smooth_closed([T(-s * 0.38, -s * 0.18), T(s * 0.38, -s * 0.18), T(s * 0.38, s * 0.28), T(-s * 0.38, s * 0.28)], tension=0.15), fill=col))
    doc.add("Items", Shape(polygon([T(-s * 0.12, -s * 0.18), T(-s * 0.06, -s * 0.28), T(s * 0.12, -s * 0.28), T(s * 0.18, -s * 0.18)]), fill=shade(col, -0.2)))
    doc.add("Items", Shape(circle(*T(0, s * 0.05), s * 0.17), fill="#37474F"))
    doc.add("Items", Shape(circle(*T(0, s * 0.05), s * 0.1), fill="#81D4FA"))
    doc.add("Items", Shape(circle(*T(s * 0.28, -s * 0.08), s * 0.04), fill="#FFEB3B"))


def sunglasses(doc, x, y, s, a, col):
    T = _R(x, y, a)
    for sx in (-1, 1):
        doc.add("Items", Shape(smooth_closed([T(sx * s * 0.05, -s * 0.1), T(sx * s * 0.4, -s * 0.12), T(sx * s * 0.36, s * 0.12), T(sx * s * 0.08, s * 0.1)],
                                             tension=0.7), fill="#263238"))
    doc.add("Items", Shape(smooth_open([T(-s * 0.06, -s * 0.06), T(0, -s * 0.1), T(s * 0.06, -s * 0.06)]), stroke=col, width=s * 0.04, cap="round"))
    doc.add("Items", Shape(polygon([T(-s * 0.4, -s * 0.11), T(s * 0.4, -s * 0.11)], closed=False), stroke=col, width=s * 0.04, cap="round"))


def palm(doc, x, y, s, a, col):
    T = _R(x, y, a * 0.3)
    doc.add("Items", Shape(smooth_open([T(0, s * 0.45), T(s * 0.05, 0), T(s * 0.02, -s * 0.3)]), stroke="#A0703D", width=s * 0.07, cap="round"))
    from .eco import leaf
    for k in range(5):
        ang = -math.pi / 2 + (k - 2) * 0.65 + a * 0.3
        tx, ty = T(s * 0.02, -s * 0.3)
        doc.add("Items", Shape(leaf(tx, ty, s * 0.42, ang, 0.3), fill="#43A047"))


def beachball(doc, x, y, s, a, col):
    r = s * 0.36
    cols = ["#FF6B6B", "#FFFFFF", "#4D96FF", "#FFFFFF", "#FFD93D", "#FFFFFF"]
    for k in range(6):
        t0 = a + k * math.tau / 6
        pts = [(x, y)] + [(x + r * math.cos(t0 + q), y + r * math.sin(t0 + q)) for q in [math.tau / 6 * i / 6 for i in range(7)]]
        doc.add("Items", Shape(polygon(pts), fill=cols[k]))
    doc.add("Items", Shape(circle(x, y, r), stroke="#E0E0E0", width=s * 0.015))
    doc.add("Items", Shape(circle(x, y, r * 0.15), fill="#FFFFFF"))


def pin(doc, x, y, s, a, col):
    pts = [(x, y + s * 0.42)]
    for t in range(21):
        q = math.pi * (0.8 + 1.4 * t / 20)
        pts.append((x + s * 0.3 * math.cos(q), y - s * 0.08 + s * 0.3 * math.sin(q)))
    doc.add("Items", Shape(smooth_closed(pts, tension=0.3), fill=col))
    doc.add("Items", Shape(circle(x, y - s * 0.08, s * 0.12), fill="#FFFFFF"))


def compass(doc, x, y, s, a, col):
    doc.add("Items", Shape(circle(x, y, s * 0.36), fill=col))
    doc.add("Items", Shape(circle(x, y, s * 0.29), fill="#FFFFFF"))
    T = _R(x, y, a)
    doc.add("Items", Shape(polygon([T(0, -s * 0.25), T(s * 0.06, 0), T(-s * 0.06, 0)]), fill="#E53935"))
    doc.add("Items", Shape(polygon([T(0, s * 0.25), T(s * 0.06, 0), T(-s * 0.06, 0)]), fill="#90A4AE"))


ITEMS = [suitcase, plane, camera, sunglasses, palm, beachball, pin, compass]


def doodles(rng, W, H, pal):
    bg = rng.choice(["#E0F7FA", "#FFF8E1", "#FCE4EC", "#E8F5E9", "#FFFFFF", "#1E3A5F"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.14, 0.19))
    pts, tilt, _ = points(rng, W, H, cell, 300)
    for (x, y) in pts:
        rng.choice(ITEMS)(doc, x, y, cell * 0.85, rng.uniform(-0.6, 0.6) * tilt, rng.choice(SUNNY))
    return doc, _info("doodles", "Travel and Vacation Doodles", ["suitcase", "airplane", "camera", "sunglasses", "palm tree"],
                      ["journey", "trip", "adventure", "tourism", "beach holiday", "wanderlust"], SUNNY[:3], bg)


def _balloon(doc, x, y, r, cols, outline):
    """Hot air balloon: envelope of curved panels, rope lines and a woven basket. (x, y) = envelope center."""
    # right half of a classic envelope: round crown, full shoulders, tapering to a narrow mouth
    half = [(0.0, -1.0), (0.38, -0.93), (0.7, -0.72), (0.9, -0.4), (0.94, -0.05), (0.82, 0.3), (0.58, 0.58), (0.36, 0.78), (0.26, 0.88)]
    from .core import Path as _P
    def side(k):
        pts = [(x + u * r * k, y + v * r) for u, v in half]
        return pts
    def smooth_pts(pts, n=6):   # Catmull-Rom through the half profile, as points
        out = []
        for i in range(len(pts) - 1):
            p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
            for t in [j / n for j in range(n)]:
                t2, t3 = t * t, t * t * t
                out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 +
                                        (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
        out.append(pts[-1])
        return out
    env = smooth_pts(side(1)) + smooth_pts(side(-1))[::-1]
    doc.add("Balloons", Shape(polygon(env), fill=cols[0]))
    edges = [-1, -0.6, -0.2, 0.2, 0.6, 1]
    for i in range(0, len(edges) - 1, 2):
        gore = smooth_pts(side(edges[i])) + smooth_pts(side(edges[i + 1]))[::-1]
        doc.add("Balloons", Shape(polygon(gore), fill=cols[1]))
    doc.add("Balloons", Shape(polygon(env), stroke=outline, width=r * 0.03, join="round"))
    ys = [y + 0.88 * r]
    ws = [0.26 * r]
    bot = ys[-1]
    bw = ws[-1]
    doc.add("Balloons", Shape(polygon([(x - bw, bot), (x + bw, bot), (x + bw * 0.9, bot + r * 0.08), (x - bw * 0.9, bot + r * 0.08)]), fill=shade(cols[0], -0.3)))
    bt = bot + r * 0.5
    for sx in (-1, 1):
        doc.add("Ropes", Shape(polygon([(x + sx * bw * 0.85, bot + r * 0.08), (x + sx * r * 0.2, bt)], closed=False), stroke=outline, width=r * 0.018))
    doc.add("Basket", Shape(rounded_rect(x - r * 0.24, bt, r * 0.48, r * 0.3, r * 0.05), fill="#B5835A", stroke=outline, width=r * 0.025))
    for k in range(1, 4):
        doc.add("Basket", Shape(polygon([(x - r * 0.24 + k * r * 0.12, bt), (x - r * 0.24 + k * r * 0.12, bt + r * 0.3)], closed=False),
                                stroke="#8D5F3C", width=r * 0.02))
    doc.add("Basket", Shape(rect(x - r * 0.26, bt - r * 0.02, r * 0.52, r * 0.06), fill="#8D5F3C"))


def beach(rng, W, H, pal):
    sky = rng.choice(["#BDEBFF", "#FFE0B2", "#D1F2FF", "#FFD6C9"])
    doc = Doc(W, H, sky)
    from .kids import _cloud, _palm, _round_star
    sea, sand = rng.choice(["#29B6F6", "#26C6DA", "#4FC3F7"]), rng.choice(["#F7DFA6", "#F3D493", "#FBE5B6"])
    hz = H * 0.52
    sun = (W * rng.uniform(0.3, 0.7), H * 0.2)
    if not blocked(*sun, W, H):
        for k, t in enumerate((0.75, 0.55, 0.0)):
            doc.add("Sky", Shape(circle(*sun, H * (0.15 - 0.03 * k)), fill=mix("#FFD54F", sky, t)))
    for _ in range(rng.randint(2, 3)):
        cx, cy = rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.3) * H
        if not blocked(cx, cy, W, H) and abs(cx - sun[0]) > W * 0.12:
            _cloud(doc, cx, cy, H * rng.uniform(0.04, 0.06), "#FFFFFF")
    for k in range(3):   # sea bands, lighter toward the shore
        y0 = hz + (H * 0.2) * k / 3
        doc.add("Sea", Shape(rect(0, y0, W, H - y0), fill=mix(sea, "#FFFFFF", 0.12 * k)))
    for k in range(3):
        y = hz + H * (0.04 + 0.055 * k)
        for i in range(7):
            x = W * (i + 0.5 * (k % 2) + rng.uniform(-0.2, 0.2)) / 7
            doc.add("Sea", Shape(smooth_open([(x, y), (x + W * 0.018, y - H * 0.008), (x + W * 0.036, y)]), stroke=mix(sea, "#FFFFFF", 0.55),
                                 width=H * 0.004, cap="round"))
    bx = W * rng.choice([rng.uniform(0.22, 0.4), rng.uniform(0.6, 0.78)])   # sailboat on the horizon
    if not blocked(bx, hz, W, H):
        s = H * 0.06
        doc.add("Boat", Shape(polygon([(bx - s, hz - s * 0.05), (bx + s, hz - s * 0.05), (bx + s * 0.7, hz + s * 0.3), (bx - s * 0.7, hz + s * 0.3)]), fill="#5D4037"))
        doc.add("Boat", Shape(polygon([(bx, hz - s * 0.1), (bx, hz - s * 1.6), (bx + s * 0.9, hz - s * 0.1)]), fill="#FFFFFF"))
        doc.add("Boat", Shape(polygon([(bx - s * 0.08, hz - s * 0.1), (bx - s * 0.08, hz - s * 1.3), (bx - s * 0.7, hz - s * 0.1)]), fill="#FF7043"))
    sy = H * 0.72
    pts = [(x, sy + math.sin(x / W * math.pi * 2 + 1) * H * 0.025) for x in [W * i / 24 for i in range(25)]]
    doc.add("Foam", Shape(smooth_closed([(-W * 0.02, sy - H * 0.01)] + [(x, y - H * 0.012) for x, y in pts] + [(W * 1.02, H * 1.02), (-W * 0.02, H * 1.02)],
                                        tension=0.4), fill="#FFFFFF"))
    doc.add("Sand", Shape(smooth_closed([(-W * 0.02, sy + H * 0.01)] + [(x, y + H * 0.012) for x, y in pts] + [(W * 1.02, H * 1.02), (-W * 0.02, H * 1.02)],
                                        tension=0.4), fill=sand))
    for px in [W * rng.uniform(0.04, 0.16), W * rng.uniform(0.84, 0.96)][: rng.randint(1, 2)]:
        if not blocked(px, H * 0.5, W, H):
            _palm(doc, rng, px, H * 0.86, H * rng.uniform(0.5, 0.6), (W * 0.04) * (1 if px < W / 2 else -1))
    ux = W * rng.uniform(0.35, 0.65)
    if abs(ux - bx) < W * 0.16:      # keep the umbrella clear of the sailboat
        ux = bx + W * 0.2 if bx < W / 2 else bx - W * 0.2
    if not blocked(ux, H * 0.75, W, H):
        r = H * 0.17
        top = (ux, H * 0.6)
        doc.add("Umbrella", Shape(ellipse(ux + r * 0.15, H * 0.9, r * 0.9, r * 0.12), fill=shade(sand, -0.1)))
        doc.add("Umbrella", Shape(polygon([(ux, top[1]), (ux + H * 0.012, H * 0.9)], closed=False), stroke="#8D6E63", width=H * 0.01, cap="round"))
        c1, c2 = rng.choice([("#FF6B6B", "#FFFFFF"), ("#4D96FF", "#FFFFFF"), ("#FFB347", "#FFFFFF"), ("#2EC4B6", "#FFF3D6")])
        segs = 6
        for k in range(segs):
            a0, a1 = math.pi + k * math.pi / segs, math.pi + (k + 1) * math.pi / segs
            arcp = [(ux + r * math.cos(a0 + (a1 - a0) * t / 8), top[1] + r * 0.6 * math.sin(a0 + (a1 - a0) * t / 8)) for t in range(9)]
            doc.add("Umbrella", Shape(polygon([top] + arcp), fill=c1 if k % 2 else c2))
        edge = [(ux + r * math.cos(math.pi + math.pi * t / 24), top[1] + r * 0.6 * math.sin(math.pi + math.pi * t / 24)) for t in range(25)]
        doc.add("Umbrella", Shape(polygon(edge + [top]), stroke=shade(c1, -0.25), width=H * 0.004, join="round"))
        doc.add("Umbrella", Shape(polygon([(ux, top[1] - r * 0.6), (ux, top[1] - r * 0.7)], closed=False), stroke="#8D6E63", width=H * 0.01, cap="round"))
        tx, ty = ux - r * 1.3, H * 0.88   # striped towel lying on the sand
        tc = rng.choice(["#4DB6AC", "#F06292", "#FFB74D", "#7986CB"])
        for k in range(5):
            x0 = tx + k * r * 0.18
            doc.add("Towel", Shape(polygon([(x0, ty), (x0 + r * 0.18, ty), (x0 + r * 0.18 + r * 0.25, ty - r * 0.28), (x0 + r * 0.25, ty - r * 0.28)]),
                                   fill=tc if k % 2 == 0 else "#FFFFFF"))
        beachball(doc, ux + r * 1.3, H * 0.87, H * 0.11, rng.uniform(0, 1), None)
    for _ in range(count(5, 0, 40)):
        x, y = rng.uniform(0.05, 0.95) * W, rng.uniform(0.9, 0.97) * H
        if not blocked(x, y, W, H):
            doc.add("Sand", Shape(_round_star(x, y, H * 0.02, rng.uniform(0, 1)), fill=rng.choice(["#FF8A65", "#FFB74D", "#F48FB1"])))
    return doc, _info("beach", "Summer Beach Scene", ["beach", "sea", "palm trees", "beach umbrella", "summer vacation"],
                      ["seaside", "ocean", "tropical", "relax", "coast", "sunny day"], [sea, sand], sky)


def balloons(rng, W, H, pal):
    sky = rng.choice(["#D7F0FF", "#FFE9DD", "#EDE7F6", "#E0F7FA", "#FFF3E0"])
    doc = Doc(W, H, sky)
    from .kids import _cloud
    for _ in range(rng.randint(4, 6)):
        cx, cy = rng.uniform(0, 1) * W, rng.uniform(0.08, 0.6) * H
        _cloud(doc, cx, cy, H * rng.uniform(0.035, 0.065), mix("#FFFFFF", sky, 0.1), "Clouds")
    for k in range(3):
        gy = H * (0.8 + 0.07 * k)
        ph = rng.uniform(0, 6)
        pts = [(x, gy - H * 0.05 * math.sin(x / W * math.pi * (1.4 + k * 0.5) + ph)) for x in [W * i / 24 for i in range(25)]]
        doc.add(f"Hills {k}", Shape(smooth_closed([(-W * 0.02, H * 1.02)] + pts + [(W * 1.02, H * 1.02)], tension=0.5),
                                    fill=mix(["#A5D6A7", "#81C784", "#66BB6A"][k], sky, 0.25 - 0.1 * k)))
    spots = []
    for _ in range(600):
        x, y = rng.uniform(0.08, 0.92) * W, rng.uniform(0.18, 0.6) * H
        r = H * rng.uniform(0.08, 0.14)
        if blocked(x, y, W, H, r) or any(math.hypot(x - a, y - b) < (r + c) * 1.35 for a, b, c in spots):
            continue
        spots.append((x, y, r))
        if len(spots) >= count(rng.randint(4, 6), 1, 30):
            break
    spots.sort(key=lambda s: s[2])   # small (far) ones first
    outline = "#3E3A4A"
    for (x, y, r) in spots:
        cols = rng.sample(SUNNY, 2)
        _balloon(doc, x, y, r, cols, outline)
    for _ in range(rng.randint(2, 4)):   # birds
        bx, by = rng.uniform(0.1, 0.9) * W, rng.uniform(0.08, 0.3) * H
        if not blocked(bx, by, W, H) and all(math.hypot(bx - a, by - b) > c * 1.4 for a, b, c in spots):
            s = H * 0.015
            doc.add("Birds", Shape(smooth_open([(bx - s, by), (bx - s * 0.4, by - s * 0.5), (bx, by)]), stroke=outline, width=s * 0.18, cap="round"))
            doc.add("Birds", Shape(smooth_open([(bx, by), (bx + s * 0.4, by - s * 0.5), (bx + s, by)]), stroke=outline, width=s * 0.18, cap="round"))
    return doc, _info("balloons", "Hot Air Balloons in the Sky", ["hot air balloons", "sky", "clouds", "hills", "flight"],
                      ["adventure", "festival", "freedom", "kids room", "dream", "travel"], SUNNY[:3], sky)


GENERATORS = {"doodles": doodles, "beach": beach, "balloons": balloons}


from . import iso as _iso      # noqa: E402  (loads iso2 through iso, avoiding a circular import)
_i2 = _iso._i2
_flat_beach, _flat_balloons = beach, balloons      # the flat scenes most of the time, the isometric ones now and then
GENERATORS["beach"] = lambda rng, W, H, pal: (_flat_beach(rng, W, H, pal) if rng.random() < 0.65 else _i2.beach(rng, W, H, pal, "beach"))
GENERATORS["balloons"] = lambda rng, W, H, pal: (_flat_balloons(rng, W, H, pal) if rng.random() < 0.65
                                                 else _i2.balloons(rng, W, H, pal, "balloons"))


from . import iso as _iso3      # noqa: E402  isometric scenes for this category
STYLES["iso_camping"] = _iso3._i3.STYLES["iso_camping"]
GENERATORS["iso_camping"] = _iso3._i3.camping
