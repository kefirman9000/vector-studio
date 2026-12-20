"""More sports vectors after popular stock looks, with no people, teams, leagues, logos or real venues:
- gear_flatlay: big flat sports gear laid out on a solid colour (baseball, tennis, soccer or basketball kit)
- stadium_city: a flat cartoon stadium bowl with red stands and a pitch, by a city skyline with clouds and trees
- stadium_collage: a stadium among colourful paint blobs, torn paper scraps, confetti and a blank ribbon banner
- bracket_pitch: a colourful tournament bracket of blank pills with a trophy and a ball over a striped pitch
- swiss_sport: a Swiss modernist poster: colour bands with a white line drawing of a ball's seams
- lowpoly_rays: low-poly shards bursting from a corner with a faceted ball flying through
- esports_stage: an empty esports arena stage: team desks with monitors and chairs, a VS screen, a trophy on a plinth"""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc, shade, mix
from .sports import _info, soccer, basketball, tennis, baseball, volleyball


def _rot(pts, x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]


def _poster_info(style, subject, title, short, motifs, tags, colors, bg, must):
    return {"kind": "calendar", "style": style, "subject": subject, "bg": bg, "colors": colors, "size_class": "design_elements",
            "motifs": motifs, "tags": tags, "title_parts": (title, short, subject + "."), "must": must, "generic_key": "poster"}


# ============================================================================== flat gear
def _bat(doc, x0, y0, x1, y1, w, col):
    a = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    pts = [(0, -w * 0.22), (L * 0.45, -w * 0.3), (L, -w * 0.55), (L, w * 0.55), (L * 0.45, w * 0.3), (0, w * 0.22)]
    doc.add("Gear", Shape(smooth_closed(_rot(pts, x0, y0, a), 0.15), fill=col))
    doc.add("Gear", Shape(polygon(_rot([(L * 0.3, -w * 0.05), (L * 0.98, -w * 0.45), (L * 0.98, -w * 0.1), (L * 0.3, w * 0.08)], x0, y0, a)), fill=mix(col, "#FFFFFF", 0.25)))
    doc.add("Gear", Shape(ellipse(0, 0, w * 0.18, w * 0.4).rotate(a, 0, 0).translate(*_rot([(-w * 0.05, 0)], x0, y0, a)[0]), fill=shade(col, -0.1)))


def _diamond_field(doc, x, y, r, grass, grass2, dirt):
    fan = [(x, y + r * 0.95)] + [(x + math.cos(t) * r * 1.4, y + r * 0.95 + math.sin(t) * r * 1.4) for t in [math.radians(225 + 90 * i / 24) for i in range(25)]]
    doc.add("Field", Shape(polygon(fan), fill=grass))
    for k in range(14):                                          # mowing stripes
        t0, t1 = math.radians(225 + 90 * k / 14), math.radians(225 + 90 * (k + 0.5) / 14)
        doc.add("Field", Shape(polygon([(x, y + r * 0.95), (x + math.cos(t0) * r * 1.4, y + r * 0.95 + math.sin(t0) * r * 1.4),
                                        (x + math.cos(t1) * r * 1.4, y + r * 0.95 + math.sin(t1) * r * 1.4)]), fill=grass2))
    doc.add("Field", Shape(polygon([(x, y + r * 0.95)] + [(x + math.cos(t) * r * 0.9, y + r * 0.95 + math.sin(t) * r * 0.9)
                                                          for t in [math.radians(225 + 90 * i / 20) for i in range(21)]]), fill=dirt))
    d = r * 0.42
    doc.add("Field", Shape(polygon([(x, y + r * 0.95 - d * 1.9), (x + d, y + r * 0.95 - d * 0.95), (x, y + r * 0.95), (x - d, y + r * 0.95 - d * 0.95)]), fill=grass))
    doc.add("Field", Shape(circle(x, y + r * 0.95 - d * 0.95, r * 0.08), fill=dirt))
    for (bx, by) in ((x, y + r * 0.95 - d * 1.9), (x + d, y + r * 0.95 - d * 0.95), (x - d, y + r * 0.95 - d * 0.95), (x, y + r * 0.95 - r * 0.04)):
        doc.add("Field", Shape(polygon([(bx, by - r * 0.04), (bx + r * 0.04, by), (bx, by + r * 0.04), (bx - r * 0.04, by)]), fill="#FFFFFF"))


def _plate(doc, x, y, r):
    doc.add("Gear", Shape(polygon([(x - r, y - r), (x + r, y - r), (x + r, y + r * 0.3), (x, y + r * 1.15), (x - r, y + r * 0.3)]), fill="#F2F2F2"))
    doc.add("Gear", Shape(polygon([(x, y - r), (x + r, y - r), (x + r, y + r * 0.3), (x, y + r * 1.15)]), fill="#DADDE0"))


def _helmet(doc, x, y, r, col):
    p = Path()
    p.M(x - r, y + r * 0.35)
    p.C(x - r, y - r * 1.1, x + r, y - r * 1.1, x + r * 1.0, y + r * 0.35)
    p.L(x + r * 0.35, y + r * 0.35)
    p.L(x + r * 0.35, y + r * 0.85)
    p.L(x - r * 0.6, y + r * 0.85)
    p.Z()
    doc.add("Gear", Shape(p, fill=col))
    doc.add("Gear", Shape(polygon([(x + r * 0.9, y + r * 0.2), (x + r * 1.6, y + r * 0.42), (x + r * 1.0, y + r * 0.45)]), fill=mix(col, "#FFFFFF", 0.25)))
    doc.add("Gear", Shape(circle(x - r * 0.1, y + r * 0.55, r * 0.12), fill=shade(col, -0.45)))


def _racket(doc, x, y, L, a, frame, grip):
    hx, hy = _rot([(0, -L * 0.38)], x, y, a)[0]
    rx, ry = L * 0.23, L * 0.3
    doc.add("Gear", Shape(ellipse(0, 0, rx, ry).rotate(a, 0, 0).translate(hx, hy), fill=mix(frame, "#FFFFFF", 0.82), stroke=frame, width=L * 0.025))
    for k in range(-4, 5):                                       # strings
        u = k * rx / 5
        v = ry * math.sqrt(max(0, 1 - (u / rx) ** 2))
        doc.add("Gear", Shape(polygon(_rot([(u, -L * 0.38 - v), (u, -L * 0.38 + v)], x, y, a), closed=False), stroke="#FFFFFF", width=L * 0.006))
        v2 = k * ry / 5
        uu = rx * math.sqrt(max(0, 1 - (v2 / ry) ** 2))
        doc.add("Gear", Shape(polygon(_rot([(-uu, -L * 0.38 + v2), (uu, -L * 0.38 + v2)], x, y, a), closed=False), stroke="#FFFFFF", width=L * 0.006))
    doc.add("Gear", Shape(polygon(_rot([(-L * 0.12, -L * 0.1), (0, L * 0.08), (L * 0.12, -L * 0.1)], x, y, a), closed=False), stroke=frame, width=L * 0.025))
    doc.add("Gear", Shape(polygon(_rot([(-L * 0.022, L * 0.08), (L * 0.022, L * 0.08), (L * 0.022, L * 0.5), (-L * 0.022, L * 0.5)], x, y, a)), fill=grip))


def _net(doc, x, y, w, h, col):
    for side in (-1, 1):
        doc.add("Gear", Shape(rect(x + side * w / 2 - w * 0.01, y - h / 2, w * 0.02, h * 1.15), fill=col))
    doc.add("Gear", Shape(rect(x - w / 2, y - h / 2, w, h * 0.08), fill=col))
    for i in range(1, 20):
        doc.add("Gear", Shape(rect(x - w / 2 + w * i / 20, y - h / 2, w * 0.004, h * 0.9), fill=col))
    for j in range(1, 5):
        doc.add("Gear", Shape(rect(x - w / 2, y - h / 2 + h * 0.9 * j / 5, w, w * 0.004), fill=col))


def _court(doc, x, y, w, h, fill, line):
    doc.add("Gear", Shape(rect(x - w / 2, y - h / 2, w, h), fill=fill, stroke=line, width=w * 0.008))
    for fx in (-0.37, 0.37):
        doc.add("Gear", Shape(rect(x + fx * w - w * 0.004, y - h / 2, w * 0.008, h), fill=line))
    doc.add("Gear", Shape(rect(x - w * 0.006, y - h / 2, w * 0.012, h), fill=line))
    doc.add("Gear", Shape(rect(x - w * 0.37, y - h * 0.004, w * 0.74, h * 0.008), fill=line))


def _tube(doc, x, y, h, cap, ball_fn):
    w = h * 0.3
    doc.add("Gear", Shape(rounded_rect(x - w / 2, y - h / 2, w, h, w * 0.3), fill="#EEF5EE", stroke="#FFFFFF", width=h * 0.01))
    for k in range(3):
        ball_fn(x, y - h / 2 + w * 0.55 + k * w * 0.95, w * 0.42)
    doc.add("Gear", Shape(rect(x - w * 0.6, y - h / 2 - h * 0.04, w * 1.2, h * 0.06), fill=cap))


def _goal(doc, x, y, w, h, col):
    doc.add("Gear", Shape(polygon([(x - w / 2, y + h / 2), (x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2)], closed=False),
                          stroke=col, width=w * 0.03))
    for i in range(1, 10):
        doc.add("Gear", Shape(rect(x - w / 2 + w * i / 10, y - h / 2, w * 0.006, h), fill=mix(col, "#000000", 0.15)))
    for j in range(1, 5):
        doc.add("Gear", Shape(rect(x - w / 2, y - h / 2 + h * j / 5, w, w * 0.006), fill=mix(col, "#000000", 0.15)))


def _whistle(doc, x, y, r, col):
    doc.add("Gear", Shape(circle(x, y, r), fill=col))
    doc.add("Gear", Shape(rounded_rect(x - r * 0.2, y - r, r * 1.9, r * 0.7, r * 0.15), fill=col))
    doc.add("Gear", Shape(circle(x - r * 0.1, y, r * 0.35), fill=shade(col, -0.35)))
    doc.add("Gear", Shape(circle(x - r * 1.1, y - r * 0.6, r * 0.3), stroke=shade(col, -0.2), width=r * 0.12))


def _cone(doc, x, y, h, col):
    doc.add("Gear", Shape(polygon([(x - h * 0.35, y + h / 2), (x - h * 0.08, y - h / 2), (x + h * 0.08, y - h / 2), (x + h * 0.35, y + h / 2)]), fill=col))
    doc.add("Gear", Shape(polygon([(x - h * 0.22, y + h * 0.05), (x - h * 0.17, y - h * 0.12), (x + h * 0.17, y - h * 0.12), (x + h * 0.22, y + h * 0.05)]), fill="#FFFFFF"))
    doc.add("Gear", Shape(rect(x - h * 0.45, y + h / 2, h * 0.9, h * 0.08), fill=shade(col, -0.2)))


def _trophy(doc, x, y, h, col):
    w = h * 0.55
    for side in (-1, 1):
        doc.add("Gear", Shape(arc(x + side * w * 0.48, y - h * 0.25, w * 0.25, -math.pi / 2 if side > 0 else math.pi / 2,
                                  math.pi / 2 if side > 0 else math.pi * 1.5), stroke=col, width=h * 0.04))
    p = Path()
    p.M(x - w / 2, y - h / 2)
    p.L(x + w / 2, y - h / 2)
    p.C(x + w / 2, y, x + w * 0.2, y + h * 0.1, x, y + h * 0.1)
    p.C(x - w * 0.2, y + h * 0.1, x - w / 2, y, x - w / 2, y - h / 2)
    p.Z()
    doc.add("Gear", Shape(p, fill=col))
    doc.add("Gear", Shape(polygon([(x, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2 - w * 0.02, y - h * 0.2), (x, y + h * 0.1)]), fill=shade(col, -0.12)))
    doc.add("Gear", Shape(rect(x - w * 0.06, y + h * 0.1, w * 0.12, h * 0.2), fill=col))
    doc.add("Gear", Shape(rect(x - w * 0.3, y + h * 0.3, w * 0.6, h * 0.08), fill=shade(col, -0.15)))
    doc.add("Gear", Shape(rect(x - w * 0.38, y + h * 0.38, w * 0.76, h * 0.12), fill=shade(col, -0.25)))


def _hoop(doc, x, y, w):
    doc.add("Gear", Shape(rect(x - w * 0.5, y - w * 0.35, w, w * 0.65), fill="#FFFFFF", stroke="#C62828", width=w * 0.025))
    doc.add("Gear", Shape(rect(x - w * 0.18, y - w * 0.05, w * 0.36, w * 0.26), stroke="#C62828", width=w * 0.02))
    doc.add("Gear", Shape(ellipse(x, y + w * 0.3, w * 0.25, w * 0.06), stroke="#F57C00", width=w * 0.03))
    for k in range(6):                                           # the net
        t = k / 5
        doc.add("Gear", Shape(polygon([(x - w * 0.25 + w * 0.5 * t, y + w * 0.32), (x - w * 0.15 + w * 0.3 * t, y + w * 0.62)], closed=False),
                              stroke="#FFFFFF", width=w * 0.012))
    for j in range(3):
        yy = y + w * (0.4 + 0.1 * j)
        hw = w * (0.23 - 0.03 * j)
        doc.add("Gear", Shape(polygon([(x - hw, yy), (x + hw, yy)], closed=False), stroke="#FFFFFF", width=w * 0.01))


def _shoe(doc, x, y, w, col, sole):
    pts = [(-0.5, 0.15), (-0.48, -0.12), (-0.2, -0.2), (0.0, -0.05), (0.35, 0.0), (0.5, 0.12), (0.5, 0.22), (-0.5, 0.22)]
    doc.add("Gear", Shape(smooth_closed([(x + px * w, y + py * w) for px, py in pts], 0.25), fill=col))
    doc.add("Gear", Shape(rounded_rect(x - w * 0.52, y + w * 0.16, w * 1.04, w * 0.1, w * 0.04), fill=sole))
    for k in range(3):
        doc.add("Gear", Shape(polygon([(x - w * 0.18 + k * w * 0.1, y - w * 0.12), (x - w * 0.12 + k * w * 0.1, y - w * 0.02)], closed=False),
                              stroke=sole, width=w * 0.025, cap="round"))


def gear_flatlay(rng, W, H, pal):
    s = min(W, H)
    sport = rng.choice(["baseball", "tennis", "soccer", "basketball"])
    bg0 = {"baseball": rng.choice(["#18135E", "#0E2A47", "#1B2B4D"]), "tennis": rng.choice(["#7DA78B", "#5C8F6E", "#2F4F3E"]),
           "soccer": rng.choice(["#1F4E9C", "#0E3B2E", "#2E2A5A"]), "basketball": rng.choice(["#1C1C2E", "#3B2A6B", "#0F3D4A"])}[sport]
    doc = Doc(W, H, bg0)
    u = s * 0.13
    cx, cy = W / 2, H / 2
    if sport == "baseball":
        _bat(doc, cx - W * 0.42, cy - H * 0.4, cx + W * 0.42, cy + H * 0.42, u * 0.9, "#F5A623")
        _diamond_field(doc, cx + W * 0.1, cy - H * 0.3, u * 2.2, "#3BB54A", "#16A34A", "#F5B041")
        _plate(doc, cx - W * 0.33, cy + H * 0.1, u * 0.9)
        baseball(doc, cx - W * 0.12, cy + H * 0.22, u * 0.8, rng.uniform(-0.3, 0.3))
        _helmet(doc, cx + W * 0.06, cy + H * 0.3, u * 1.2, rng.choice(["#1E6FD9", "#C62828", "#2E7D32"]))
        _trophy(doc, cx + W * 0.38, cy + H * 0.05, u * 2.2, "#D4D7DB")
        items = "bat, baseball diamond, home plate, baseball, batting helmet, trophy"
    elif sport == "tennis":
        line, dark, lime = "#FFFFFF", "#22703F", "#DFF21B"
        _net(doc, cx, cy - H * 0.3, W * 0.4, H * 0.2, line)
        _court(doc, cx, cy + H * 0.02, W * 0.42, H * 0.32, dark, line)
        _racket(doc, cx - W * 0.1, cy + H * 0.32, u * 3, -0.3, dark, lime)
        _racket(doc, cx + W * 0.06, cy + H * 0.32, u * 3, 0.3, dark, lime)
        tennis(doc, cx - W * 0.02, cy + H * 0.36, u * 0.35, 0.3)
        _tube(doc, cx - W * 0.33, cy + H * 0.28, u * 2.6, dark, lambda x, y, r: tennis(doc, x, y, r, 0.4))
        tennis(doc, cx - W * 0.02, cy - H * 0.44, u * 0.3, 1.0)
        _shoe(doc, cx + W * 0.36, cy + H * 0.2, u * 2, "#FFFFFF", lime)
        _shoe(doc, cx - W * 0.36, cy - H * 0.05, u * 1.8, "#FFFFFF", lime)
        _cone(doc, cx + W * 0.36, cy - H * 0.28, u * 1.4, lime)
        items = "tennis net, tennis court, two rackets, tennis balls, ball tube, sneakers"
    elif sport == "soccer":
        _goal(doc, cx, cy - H * 0.22, W * 0.38, H * 0.3, "#FFFFFF")
        soccer(doc, cx, cy + H * 0.2, u * 1.4, rng.uniform(0, 1))
        _trophy(doc, cx - W * 0.33, cy + H * 0.1, u * 3, "#F2C14E")
        _whistle(doc, cx + W * 0.3, cy + H * 0.27, u * 0.6, "#C9CED6")
        _cone(doc, cx + W * 0.36, cy - H * 0.05, u * 1.5, "#FF7A1A")
        _cone(doc, cx - W * 0.38, cy - H * 0.32, u * 1.2, "#FF7A1A")
        _shoe(doc, cx + W * 0.33, cy - H * 0.3, u * 2, "#111111", "#F2C14E")
        items = "goal net, soccer ball, trophy, whistle, training cones, boot"
    else:
        _hoop(doc, cx + W * 0.25, cy - H * 0.2, u * 3.2)
        basketball(doc, cx - W * 0.05, cy + H * 0.05, u * 1.6, 0.3)
        _shoe(doc, cx - W * 0.33, cy + H * 0.3, u * 2.4, "#C62828", "#FFFFFF")
        _whistle(doc, cx + W * 0.3, cy + H * 0.3, u * 0.6, "#F2C14E")
        _trophy(doc, cx - W * 0.33, cy - H * 0.18, u * 2.6, "#F2C14E")
        basketball(doc, cx + W * 0.08, cy + H * 0.36, u * 0.6, 1.1)
        items = "basketball hoop, basketballs, sneaker, whistle, trophy"
    return doc, _info("gear_flatlay", f"Flat {sport.title()} Equipment Set on Solid Background",
                      items.split(", "), [sport, "equipment", "flat design", "sport gear", "icon set", "vector set", "game day"],
                      [bg0], bg0)


# ============================================================================== cartoon stadium by a city
def _cloud(doc, x, y, r, col="#FFFFFF"):
    for dx, dy, rr in ((-1.1, 0.1, 0.55), (-0.45, -0.25, 0.7), (0.35, -0.35, 0.8), (1.05, 0.05, 0.6)):
        doc.add("Clouds", Shape(circle(x + dx * r, y + dy * r, rr * r), fill=col))
    doc.add("Clouds", Shape(rounded_rect(x - r * 1.6, y - r * 0.05, r * 3.2, r * 0.7, r * 0.35), fill=col))


def _tree(doc, x, y, h, leaf, trunk):
    doc.add("Trees", Shape(polygon([(x - h * 0.03, y), (x - h * 0.02, y - h * 0.55), (x + h * 0.02, y - h * 0.55), (x + h * 0.03, y)]), fill=trunk))
    for dx, dy, rr in ((-0.18, -0.62, 0.17), (0.0, -0.75, 0.2), (0.18, -0.62, 0.17), (-0.08, -0.52, 0.15), (0.1, -0.5, 0.15)):
        doc.add("Trees", Shape(circle(x + dx * h, y + dy * h, rr * h), fill=leaf))


def stadium_city(rng, W, H, pal):
    s = min(W, H)
    sky = rng.choice(["#D6E4EC", "#CFE3F3", "#F3E3D3"])
    city = rng.choice(["#93A6B1", "#8C9BB3", "#A49AAE"])
    seats = rng.choice(["#EE4459", "#2F7BD9", "#F2A33A", "#2DA66A"])
    rim = "#C9EBE0"
    ground = rng.choice(["#E5CDB3", "#D9C8A9", "#CFE0B6"])
    doc = Doc(W, H, sky)
    for _ in range(rng.randint(4, 6)):
        _cloud(doc, rng.uniform(0, W), rng.uniform(0.04, 0.3) * H, s * rng.uniform(0.04, 0.07))
    x = -W * 0.02                                                 # skyline blocks
    while x < W:
        w = W * rng.uniform(0.05, 0.1)
        h = H * rng.uniform(0.22, 0.55)
        doc.add("City", Shape(rect(x, H * 0.6 - h, w, h + H * 0.1), fill=city))
        x += w * rng.uniform(0.9, 1.05)
    doc.add("Ground", Shape(rect(0, H * 0.58, W, H * 0.42), fill=ground))
    for _ in range(rng.randint(5, 8)):
        _tree(doc, rng.uniform(0.02, 0.4) * W, H * rng.uniform(0.62, 0.95), s * rng.uniform(0.2, 0.3), "#7FA06A", "#8B5A3C")
    cx, cy, rx, ry = W * rng.uniform(0.58, 0.68), H * 0.7, W * 0.36, H * 0.26
    doc.add("Stadium", Shape(polygon([(cx - rx * 0.92, cy + ry * 0.2), (cx - rx * 0.75, cy + ry * 1.25), (cx + rx * 0.75, cy + ry * 1.25),
                                      (cx + rx * 0.92, cy + ry * 0.2)]), fill="#8AA69A"))
    doc.add("Stadium", Shape(ellipse(cx, cy + ry * 0.18, rx, ry * 0.95), fill="#A9C7BA"))
    doc.add("Stadium", Shape(ellipse(cx, cy, rx, ry), fill=rim))
    doc.add("Stadium", Shape(ellipse(cx, cy, rx * 0.95, ry * 0.9), fill=shade(seats, -0.05)))
    n = 8
    for k in range(n):                                            # seat sections with aisles between
        a0, a1 = math.tau * k / n + 0.05, math.tau * (k + 1) / n - 0.05
        outer = [(cx + math.cos(t) * rx * 0.93, cy + math.sin(t) * ry * 0.88) for t in [a0 + (a1 - a0) * i / 10 for i in range(11)]]
        inner = [(cx + math.cos(t) * rx * 0.58, cy + math.sin(t) * ry * 0.5) for t in [a1 - (a1 - a0) * i / 10 for i in range(11)]]
        doc.add("Seats", Shape(polygon(outer + inner), fill=seats))
        for j in range(3):                                        # row lines
            f = 0.66 + 0.09 * j
            doc.add("Seats", Shape(polygon([(cx + math.cos(t) * rx * f, cy + math.sin(t) * ry * (f - 0.05)) for t in [a0 + 0.1 + (a1 - a0 - 0.2) * i / 6 for i in range(7)]],
                                           closed=False), stroke=shade(seats, -0.25), width=s * 0.003))
    px, py, pw, ph = cx, cy + ry * 0.02, rx * 0.95, ry * 0.75
    pitch = [(px - pw * 0.55, py - ph * 0.3), (px + pw * 0.45, py - ph * 0.42), (px + pw * 0.58, py + ph * 0.3), (px - pw * 0.42, py + ph * 0.45)]
    doc.add("Pitch", Shape(polygon(pitch), fill="#5DBB46"))
    for k in range(6):
        t0, t1 = k / 6, (k + 0.5) / 6
        q = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        doc.add("Pitch", Shape(polygon([q(pitch[0], pitch[1], t0), q(pitch[0], pitch[1], t1), q(pitch[3], pitch[2], t1), q(pitch[3], pitch[2], t0)]), fill="#4FA83C"))
    mid = [((pitch[0][0] + pitch[1][0]) / 2, (pitch[0][1] + pitch[1][1]) / 2), ((pitch[3][0] + pitch[2][0]) / 2, (pitch[3][1] + pitch[2][1]) / 2)]
    doc.add("Lines", Shape(polygon(pitch), stroke="#E8F5E0", width=s * 0.003))
    doc.add("Lines", Shape(polygon(mid, closed=False), stroke="#E8F5E0", width=s * 0.003))
    doc.add("Lines", Shape(ellipse((mid[0][0] + mid[1][0]) / 2, (mid[0][1] + mid[1][1]) / 2, pw * 0.1, ph * 0.12), stroke="#E8F5E0", width=s * 0.003))
    for (sx, sy) in ((cx - rx * 1.1, cy + ry * 1.4), (cx + rx * 0.7, cy - ry * 1.1), (cx - rx * 1.05, cy - ry * 0.4)):   # signboards on poles
        doc.add("Signs", Shape(rect(sx - s * 0.004, sy - s * 0.25, s * 0.008, s * 0.25), fill="#22252B"))
        doc.add("Signs", Shape(polygon([(sx - s * 0.06, sy - s * 0.3), (sx + s * 0.06, sy - s * 0.32), (sx + s * 0.06, sy - s * 0.22), (sx - s * 0.06, sy - s * 0.2)]),
                               fill="#FBF0A3"))
    return doc, _info("stadium_city", "Flat Cartoon Football Stadium Beside a City Skyline with Trees and Clouds",
                      ["stadium", "stands", "football pitch", "city skyline", "trees", "clouds", "signboards"],
                      ["stadium", "football", "soccer", "arena", "city", "construction", "infrastructure", "cartoon", "flat design"],
                      [seats, city], sky)


# ============================================================================== collage stadium poster
def stadium_collage(rng, W, H, pal):
    s = min(W, H)
    bg0, paper = rng.choice([("#1E2547", "#F2E8D5"), ("#14213D", "#F5EBDD"), ("#2B1E3F", "#F1E6D2")])
    cols = rng.sample(["#E63946", "#E5389B", "#7B4FBF", "#2D6CDF", "#F2C230", "#2FA35E", "#FF8C42"], 6)
    doc = Doc(W, H, bg0)
    for _ in range(rng.randint(14, 22)):                         # torn paper scraps and confetti shards
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.02, 0.09)
        pts = [(x + math.cos(t) * r * rng.uniform(0.5, 1.2), y + math.sin(t) * r * rng.uniform(0.5, 1.2)) for t in sorted(rng.uniform(0, math.tau) for _ in range(rng.randint(4, 7)))]
        doc.add("Scraps", Shape(polygon(pts), fill=rng.choice([paper, paper] + cols)))
    cx, cy = W / 2, H * 0.58
    backdrop = _collage_backdrop(doc, rng, W, H, cx, cy, s, cols, paper, bg0)
    kind = rng.choice(["colonnade", "ballpark", "arena", "floodlit", "track", "tennis"])
    _COLLAGE_STADIUMS[kind](doc, rng, cx, cy, s, paper, bg0, cols)
    by = H * 0.88                                                 # one blank ribbon banner with folded tails
    bw, bh = W * 0.62, s * 0.1
    for side in (-1, 1):
        tx = W / 2 + side * bw / 2
        doc.add("Banner", Shape(polygon([(tx, by - bh * 0.3), (tx + side * bh * 1.2, by - bh * 0.3), (tx + side * bh * 0.8, by + bh * 0.2),
                                         (tx + side * bh * 1.2, by + bh * 0.7), (tx, by + bh * 0.7)]), fill=shade(paper, -0.18)))
        doc.add("Banner", Shape(polygon([(tx, by + bh * 0.5), (tx - side * bh * 0.4, by + bh * 0.5), (tx, by + bh * 0.7)]), fill=shade(paper, -0.4)))
    doc.add("Banner", Shape(rect(W / 2 - bw / 2, by - bh / 2, bw, bh), fill=paper))
    sport = {"colonnade": "Football", "ballpark": "Baseball", "arena": "Basketball", "floodlit": "Football", "track": "Athletics", "tennis": "Tennis"}[kind]
    info = _poster_info("stadium_collage", f"Collage Style {sport} Stadium Poster",
                        f"Collage Style {sport} Stadium Poster with Colorful Paint Blobs, Torn Paper and Blank Banner, Retro Match Day Art",
                        ["Stadium Collage Poster", "Match Day Poster", "Retro Football Art"],
                        ["stadium", "paint blobs", "torn paper", "confetti", "blank banner"],
                        [sport.lower(), "stadium", "match day", "poster", "collage", "retro", "colorful", "championship", "fans", "sports venue"],
                        cols[:4], bg0, ["stadium", "poster", "collage"])
    if W > H:
        info = _info("stadium_collage", f"Collage Style {sport} Stadium with Colorful Paint Blobs and Torn Paper",
                     info["motifs"], info["tags"], cols[:4], bg0)
    return doc, info


# ------------------------------------------------------------------------------ collage backdrops behind the stadium
def _wobbly(x, y, r, lobes, amt, ph, n=36):
    return smooth_closed([(x + math.cos(t) * r * (1 + amt * math.sin(t * lobes + ph)), y + math.sin(t) * r * (1 + amt * math.sin(t * lobes + ph)))
                          for t in [math.tau * i / n for i in range(n)]], 0.35)


def _fan_spots(rng, cx, cy, s, n, spread=1.0):
    out = []
    for k in range(n):
        a = math.pi + math.pi * (k + 0.5) / n + rng.uniform(-0.12, 0.12)
        d = s * rng.uniform(0.15, 0.34) * spread
        out.append((cx + math.cos(a) * d * 1.4, cy - s * 0.08 + math.sin(a) * d * 1.5))
    return out


def _collage_backdrop(doc, rng, W, H, cx, cy, s, cols, paper, bg0):
    """What bursts up behind the stadium: one of several looks, each with its own shapes and spread."""
    mode = rng.choice(["paint", "clouds", "burst", "rays", "shapes", "splatter", "polka", "pennants"])
    L = "Blobs"
    if mode == "paint":                                            # paint blobs, each with its own lobes and wobble
        for k, (x, y) in enumerate(_fan_spots(rng, cx, cy, s, rng.randint(8, 13))):
            doc.add(L, Shape(_wobbly(x, y, s * rng.uniform(0.1, 0.21), rng.randint(3, 8), rng.uniform(0.06, 0.2), rng.uniform(0, 6)), fill=cols[k % len(cols)]))
    elif mode == "clouds":                                         # stacked puffy clouds
        for k, (x, y) in enumerate(_fan_spots(rng, cx, cy, s, rng.randint(6, 9))):
            r = s * rng.uniform(0.07, 0.11)
            col = cols[k % len(cols)]
            for (dx, dy, rr) in ((-1.1, 0.2, 0.7), (-0.4, -0.3, 0.9), (0.4, -0.4, 1.0), (1.1, 0.1, 0.75), (0.0, 0.3, 0.9)):
                doc.add(L, Shape(circle(x + dx * r, y + dy * r, rr * r), fill=col))
    elif mode == "burst":                                          # comic starbursts, layered
        for k in range(3):
            R = s * (0.5 - 0.11 * k)
            n = rng.randint(12, 18)
            pts = []
            for i in range(n * 2):
                a = math.pi * i / n + k * 0.2
                rr = R * (1.0 if i % 2 == 0 else rng.uniform(0.62, 0.75))
                pts.append((cx + math.cos(a) * rr * 1.1, cy - s * 0.12 + math.sin(a) * rr * 0.95))
            doc.add(L, Shape(polygon(pts), fill=cols[k]))
    elif mode == "rays":                                           # sunburst wedges, alternating colours, inside a disc
        n = rng.choice([16, 20, 24])
        R = s * 0.52
        for i in range(n):
            a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
            doc.add(L, Shape(polygon([(cx, cy - s * 0.12)] + [(cx + math.cos(a) * R, cy - s * 0.12 + math.sin(a) * R) for a in (a0, (a0 + a1) / 2, a1)]),
                             fill=cols[i % 2] if i % 2 == 0 else cols[2]))
        doc.add(L, Shape(circle(cx, cy - s * 0.12, R), stroke=paper, width=s * 0.012))
    elif mode == "shapes":                                         # big flat geometric shapes, Memphis style
        for k, (x, y) in enumerate(_fan_spots(rng, cx, cy, s, rng.randint(8, 12), spread=1.15)):
            r = s * rng.uniform(0.08, 0.15)
            col = cols[k % len(cols)]
            kind = rng.choice(["circle", "triangle", "half", "star", "ring", "squiggle", "square"])
            a = rng.uniform(0, math.tau)
            if kind == "circle":
                doc.add(L, Shape(circle(x, y, r), fill=col))
            elif kind == "triangle":
                doc.add(L, Shape(polygon([(x + math.cos(a + i * math.tau / 3) * r * 1.2, y + math.sin(a + i * math.tau / 3) * r * 1.2) for i in range(3)]), fill=col))
            elif kind == "half":
                p = arc(x, y, r * 1.1, a, a + math.pi)
                p.Z()
                doc.add(L, Shape(p, fill=col))
            elif kind == "star":
                doc.add(L, Shape(polygon([(x + math.cos(a + math.pi * i / 5) * r * (1.2 if i % 2 == 0 else 0.55), y + math.sin(a + math.pi * i / 5) * r * (1.2 if i % 2 == 0 else 0.55))
                                          for i in range(10)]), fill=col))
            elif kind == "ring":
                doc.add(L, Shape(circle(x, y, r * 0.8), stroke=col, width=r * 0.4))
            elif kind == "square":
                doc.add(L, Shape(rounded_rect(-r, -r, 2 * r, 2 * r, r * 0.15).rotate(a, 0, 0).translate(x, y), fill=col))
            else:
                pts = [(x - r * 1.4 + r * 2.8 * i / 16, y + math.sin(i / 16 * math.tau * 1.5 + a) * r * 0.45) for i in range(17)]
                doc.add(L, Shape(smooth_open(pts), stroke=col, width=r * 0.35, cap="round"))
    elif mode == "splatter":                                       # paint splats with drips and droplets
        for k, (x, y) in enumerate(_fan_spots(rng, cx, cy, s, rng.randint(5, 7))):
            r = s * rng.uniform(0.11, 0.17)
            col = cols[k % len(cols)]
            n = rng.randint(9, 14)
            pts = []
            for i in range(n * 2):
                a = math.pi * i / n
                rr = r * (rng.uniform(1.15, 1.55) if i % 2 == 0 and rng.random() < 0.5 else rng.uniform(0.8, 1.0))
                pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
            doc.add(L, Shape(smooth_closed(pts, 0.3), fill=col))
            for _ in range(rng.randint(3, 6)):
                a = rng.uniform(0, math.tau)
                d = r * rng.uniform(1.5, 2.1)
                doc.add(L, Shape(circle(x + math.cos(a) * d, y + math.sin(a) * d, r * rng.uniform(0.08, 0.18)), fill=col))
    elif mode == "polka":                                          # a polka-dot burst: dots shrinking away from the stadium
        step = s * rng.uniform(0.06, 0.08)
        ox, oy = cx, cy - s * 0.1
        R = s * 0.62
        if rng.random() < 0.5:                                     # sometimes on a soft blob of colour
            doc.add(L, Shape(_wobbly(ox, oy, R * 0.85, 5, 0.08, rng.uniform(0, 6)), fill=mix(cols[5], bg0, 0.35)))
        row = 0
        y = oy - R
        while y < oy + R * 0.5:
            x = ox - R + (step / 2 if row % 2 else 0)
            while x < ox + R:
                d = math.hypot(x - ox, (y - oy) * 1.1) / R
                if d < 1:
                    r = step * 0.46 * (1 - d) ** 0.7
                    if r > step * 0.06:
                        doc.add(L, Shape(circle(x, y, r), fill=cols[(int((x - ox) / step) + row) % 5]))
                x += step
            y += step * 0.87
            row += 1
    else:                                                          # bunting strings of pennants over soft blobs
        for k, (x, y) in enumerate(_fan_spots(rng, cx, cy, s, rng.randint(5, 7))):
            doc.add(L, Shape(_wobbly(x, y, s * rng.uniform(0.1, 0.15), 4, 0.1, k), fill=mix(cols[k % len(cols)], bg0, 0.25)))
        for row in range(rng.randint(2, 3)):
            y0 = H * (0.12 + 0.11 * row)
            sag = s * rng.uniform(0.04, 0.08)
            n = 9
            pts = [(W * i / n, y0 + sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
            doc.add(L, Shape(smooth_open(pts), stroke=paper, width=s * 0.003))
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[i + 1]
                doc.add(L, Shape(polygon([(xa + (xb - xa) * 0.1, ya), (xa + (xb - xa) * 0.9, yb), ((xa + xb) / 2, (ya + yb) / 2 + s * 0.07)]),
                                 fill=cols[(i + row) % len(cols)]))
    puddles = rng.choice(["ovals", "ovals", "splats", "none"])
    for k in range(4 if puddles != "none" else 0):                 # colour at the stadium's foot
        x = cx + (k - 1.5) * s * 0.22 + rng.uniform(-0.04, 0.04) * s
        col = cols[(k + 2) % len(cols)]
        if puddles == "ovals":
            doc.add(L, Shape(ellipse(x, cy + s * 0.25, s * rng.uniform(0.13, 0.19), s * rng.uniform(0.05, 0.08)), fill=col))
        else:
            doc.add(L, Shape(_wobbly(x, cy + s * 0.25, s * 0.1, rng.randint(5, 9), 0.18, k), fill=col))
    return mode


# ------------------------------------------------------------------------------ collage stadium types: true isometric
C30, S30 = math.cos(math.radians(30)), 0.5


def _isoP(cx, cy):
    """Isometric projection centred on (cx, cy): ground u, v and height z, all in pixels."""
    return lambda u, v, z=0.0: (cx + (u - v) * C30, cy + (u + v) * S30 - z)


def _stand(cols, i):
    """A stand colour that isn't the pitch green."""
    pool = [c for c in cols if c != "#2FA35E"]
    return pool[i % len(pool)]


def _ring(P, a, b, z, t0=0.0, t1=math.tau, n=48):
    return [P(a * math.cos(t), b * math.sin(t), z) for t in [t0 + (t1 - t0) * i / n for i in range(n + 1)]]


FRONT = (-math.pi / 4, math.pi * 3 / 4)                            # the half of a ring that faces the viewer


def _iso_floodlight(doc, P, u, v, H, size, paper, lamp, layer="Lights"):
    """An upright mast at (u, v) with a lamp panel at the top, square to the line towards the stadium centre."""
    x0, y0 = P(u, v, 0)
    x1, y1 = P(u, v, H)
    w0, w1 = size * 0.07, size * 0.035
    doc.add(layer, Shape(polygon([(x0 - w0, y0), (x1 - w1, y1), (x1 + w1, y1), (x0 + w0, y0)]), fill=paper))
    for k in range(1, 7):                                          # lattice braces up the mast
        f0, f1 = (k - 1) / 7, k / 7
        ya, yb = y0 + (y1 - y0) * f0, y0 + (y1 - y0) * f1
        wa, wb = w0 + (w1 - w0) * f0, w0 + (w1 - w0) * f1
        doc.add(layer, Shape(polygon([(x0 - wa, ya), (x0 + wb, yb)], closed=False), stroke=shade(paper, -0.3), width=size * 0.012))
    L = math.hypot(u, v) or 1.0
    du, dv = -u / L, -v / L                                        # towards the centre
    tu, tv = -dv, du                                               # along the panel
    pw, ph = size * 0.55, size * 0.34

    def Q(a, b):                                                   # a point on the panel: a along, b up (the top leans outward)
        return P(u + tu * a - du * b * 0.35, v + tv * a - dv * b * 0.35, H + ph * 0.3 + b)
    panel = [Q(-pw / 2, -ph / 2), Q(pw / 2, -ph / 2), Q(pw / 2, ph / 2), Q(-pw / 2, ph / 2)]
    doc.add(layer, Shape(polygon(panel), fill=shade(paper, -0.35)))
    inset = [Q(-pw * 0.42, -ph * 0.38), Q(pw * 0.42, -ph * 0.38), Q(pw * 0.42, ph * 0.38), Q(-pw * 0.42, ph * 0.38)]
    doc.add(layer, Shape(polygon(inset), fill=paper))
    for i in range(4):
        for j in range(3):
            x, y = Q(-pw * 0.3 + i * pw * 0.2, -ph * 0.22 + j * ph * 0.22)
            doc.add(layer, Shape(circle(x, y, size * 0.045), fill=lamp))


LIGHTS = False                                                     # floodlight masts are off: the stadiums read cleaner without them


def _iso_lights(doc, P, spots, H, size, paper, lamp, back):
    """Masts at the given (u, v) spots: back ones (further away) now, front ones later. Off while LIGHTS is False."""
    if not LIGHTS:
        return
    for (u, v) in spots:
        if (u + v < 0) == back:
            _iso_floodlight(doc, P, u, v, H, size, paper, lamp)


def _iso_bowl(doc, P, R, h, paper, bg0, stands, field, n_arch=16, inner=0.58, sink=0.45):
    """A round stadium: an arched outer wall, stands sloping down to a sunken field."""
    wall = _ring(P, R, R, h, *FRONT) + _ring(P, R, R, 0, *FRONT)[::-1]
    doc.add("Stadium", Shape(polygon(wall), fill=shade(paper, -0.12)))
    for k in range(n_arch):                                        # arches along the visible wall
        t = FRONT[0] + (FRONT[1] - FRONT[0]) * (k + 0.5) / n_arch
        dt = (FRONT[1] - FRONT[0]) / n_arch * 0.32
        quad = [P(R * math.cos(t - dt), R * math.sin(t - dt), h * 0.72), P(R * math.cos(t + dt), R * math.sin(t + dt), h * 0.72),
                P(R * math.cos(t + dt), R * math.sin(t + dt), h * 0.12), P(R * math.cos(t - dt), R * math.sin(t - dt), h * 0.12)]
        doc.add("Stadium", Shape(polygon(quad), fill=bg0))
    doc.add("Stadium", Shape(polygon(_ring(P, R, R, h)), fill=paper))                 # rim
    doc.add("Stadium", Shape(polygon(_ring(P, R * 0.93, R * 0.93, h)), fill=stands))
    zf = h * sink
    for k in range(24):                                            # dividers down the stands (back half shows above the field)
        t = math.tau * k / 24
        doc.add("Stadium", Shape(polygon([P(R * 0.93 * math.cos(t), R * 0.93 * math.sin(t), h), P(R * inner * math.cos(t), R * inner * math.sin(t), zf)],
                                         closed=False), stroke=paper, width=R * 0.012))
    doc.add("Field", Shape(polygon(_ring(P, R * inner, R * inner, zf)), fill=field))
    band = _ring(P, R * 0.93, R * 0.93, h, *FRONT) + _ring(P, R * inner, R * inner, zf, *FRONT)[::-1]
    doc.add("Stadium", Shape(polygon(band), fill=shade(stands, -0.08)))                # the front stands hide the near edge of the field
    for k in range(25):
        t = FRONT[0] + (FRONT[1] - FRONT[0]) * k / 24
        doc.add("Stadium", Shape(polygon([P(R * 0.93 * math.cos(t), R * 0.93 * math.sin(t), h), P(R * inner * math.cos(t), R * inner * math.sin(t), zf)],
                                         closed=False), stroke=paper, width=R * 0.012))
    doc.add("Stadium", Shape(polygon(_ring(P, R, R, h, *FRONT), closed=False), stroke=paper, width=R * 0.03))
    return zf


def _pitch_lines(doc, P, a, b, z, col, w, kind="soccer"):
    rectp = [P(-a, -b, z), P(a, -b, z), P(a, b, z), P(-a, b, z)]
    doc.add("Field", Shape(polygon(rectp), stroke=col, width=w))
    if kind == "soccer":
        doc.add("Field", Shape(polygon([P(0, -b, z), P(0, b, z)], closed=False), stroke=col, width=w))
        doc.add("Field", Shape(polygon(_ring(P, b * 0.3, b * 0.3, z)), stroke=col, width=w))
        for sx in (-1, 1):
            doc.add("Field", Shape(polygon([P(sx * a, -b * 0.45, z), P(sx * a * 0.78, -b * 0.45, z), P(sx * a * 0.78, b * 0.45, z), P(sx * a, b * 0.45, z)],
                                           closed=False), stroke=col, width=w))


def _col_colonnade(doc, rng, cx, cy, s, paper, bg0, cols):
    P = _isoP(cx, cy + s * 0.05)
    R, h = s * 0.34, s * 0.12
    spots = [(R * 1.1 * math.cos(t), R * 1.1 * math.sin(t)) for t in (0.0, math.pi / 2, math.pi, math.pi * 1.5)]
    _iso_lights(doc, P, spots, s * 0.24, s * 0.2, paper, cols[4], back=True)
    zf = _iso_bowl(doc, P, R, h, paper, bg0, _stand(cols, 0), "#2FA35E")
    _pitch_lines(doc, P, R * 0.4, R * 0.26, zf, paper, s * 0.003)
    _iso_lights(doc, P, spots, s * 0.24, s * 0.2, paper, cols[4], back=False)


def _col_track(doc, rng, cx, cy, s, paper, bg0, cols):
    P = _isoP(cx, cy + s * 0.05)
    R, h = s * 0.36, s * 0.1
    spots = [(R * 1.1 * math.cos(t), R * 1.1 * math.sin(t)) for t in (0.0, math.pi / 2)]
    _iso_lights(doc, P, spots, s * 0.22, s * 0.2, paper, cols[4], back=True)
    zf = _iso_bowl(doc, P, R, h, paper, bg0, _stand(cols, 1), "#C8553D", inner=0.62)
    for k in range(1, 5):                                          # running lanes
        f = 0.62 - 0.03 * k
        doc.add("Field", Shape(polygon(_ring(P, R * f, R * f, zf)), stroke=paper, width=s * 0.002))
    doc.add("Field", Shape(polygon(_ring(P, R * 0.46, R * 0.46, zf)), fill="#2FA35E"))
    _iso_lights(doc, P, spots, s * 0.22, s * 0.2, paper, cols[4], back=False)


def _col_tennis(doc, rng, cx, cy, s, paper, bg0, cols):
    P = _isoP(cx, cy + s * 0.05)
    R, h = s * 0.3, s * 0.15
    zf = _iso_bowl(doc, P, R, h, paper, bg0, _stand(cols, 2), "#2E8B57", n_arch=12, inner=0.55, sink=0.35)
    a, b = R * 0.34, R * 0.18
    doc.add("Field", Shape(polygon([P(-a, -b, zf), P(a, -b, zf), P(a, b, zf), P(-a, b, zf)]), fill=rng.choice(["#3A7BD5", "#C8553D"]), stroke=paper, width=s * 0.003))
    doc.add("Field", Shape(polygon([P(0, -b * 1.15, zf), P(0, -b * 1.15, zf + s * 0.015), P(0, b * 1.15, zf + s * 0.015), P(0, b * 1.15, zf)]), fill=paper))


def _col_arena(doc, rng, cx, cy, s, paper, bg0, cols):
    """A domed indoor arena: an iso drum with windows and a ribbed dome."""
    P = _isoP(cx, cy + s * 0.1)
    R, h = s * 0.33, s * 0.13
    dome_c = _stand(cols, 3)
    wall = _ring(P, R, R, h, *FRONT) + _ring(P, R, R, 0, *FRONT)[::-1]
    doc.add("Stadium", Shape(polygon(wall), fill=shade(paper, -0.12)))
    for k in range(16):
        t = FRONT[0] + (FRONT[1] - FRONT[0]) * (k + 0.5) / 16
        dt = (FRONT[1] - FRONT[0]) / 16 * 0.25
        quad = [P(R * math.cos(t - dt), R * math.sin(t - dt), h * 0.78), P(R * math.cos(t + dt), R * math.sin(t + dt), h * 0.78),
                P(R * math.cos(t + dt), R * math.sin(t + dt), h * 0.25), P(R * math.cos(t - dt), R * math.sin(t - dt), h * 0.25)]
        doc.add("Stadium", Shape(polygon(quad), fill=bg0))
    rise = R * 0.62
    pts = []                                                       # the dome's outline: every ring of it projected, then the hull
    for i in range(13):
        phi = math.pi / 2 * i / 12
        pts += _ring(P, R * math.cos(phi), R * math.cos(phi), h + rise * math.sin(phi), n=36)
    hull = _hull(pts)
    doc.add("Stadium", Shape(polygon(hull), fill=dome_c))
    doc.add("Stadium", Shape(polygon(_ring(P, R, R, h, *FRONT), closed=False), stroke=paper, width=s * 0.006))
    def pt(t, phi):
        return P(R * math.cos(phi) * math.cos(t), R * math.cos(phi) * math.sin(t), h + rise * math.sin(phi))

    def seen(t, phi):                                              # faces the viewer (who looks along -(1, 1, 1))
        nx, ny, nz = math.cos(phi) * math.cos(t), math.cos(phi) * math.sin(t), math.sin(phi) * R / rise
        return nx + ny + nz > 0.02

    def draw(samples):                                             # draw the visible runs of a curve on the dome
        run = []
        for (t, phi) in samples + [(None, None)]:
            if t is not None and seen(t, phi):
                run.append(pt(t, phi))
                continue
            if len(run) > 1:
                doc.add("Stadium", Shape(smooth_open(run), stroke=paper, width=s * 0.004))
            run = []
    for k in range(20):                                            # ribs all the way round
        t = math.tau * k / 20
        draw([(t, math.pi / 2 * 0.96 * i / 24) for i in range(25)])
    for k in (0.3, 0.58, 0.82):                                    # rings round the dome
        phi = math.asin(k)
        draw([(math.tau * i / 72, phi) for i in range(73)])
    doc.add("Stadium", Shape(polygon(_ring(P, R * 0.12, R * 0.12, h + rise)), fill=paper))


def _hull(pts):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _col_ballpark(doc, rng, cx, cy, s, paper, bg0, cols):
    """A ballpark: a round bowl around a diamond, with grass, an infield and bases."""
    P = _isoP(cx, cy + s * 0.05)
    R, h = s * 0.35, s * 0.11
    spots = [(R * 1.1 * math.cos(t), R * 1.1 * math.sin(t)) for t in (0.0, math.pi / 2, math.pi, math.pi * 1.5)]
    _iso_lights(doc, P, spots, s * 0.24, s * 0.2, paper, cols[4], back=True)
    zf = _iso_bowl(doc, P, R, h, paper, bg0, _stand(cols, 0), "#2FA35E")
    hp = (R * 0.38, R * 0.38)                                      # home plate towards the viewer, the field opening away
    d = R * 0.2
    dia = [(hp[0], hp[1]), (hp[0] - d, hp[1]), (hp[0] - d, hp[1] - d), (hp[0], hp[1] - d)]
    doc.add("Field", Shape(polygon([P(u, v, zf) for u, v in _ring(lambda a, b, z=0: (hp[0] - d * 0.5 + a, hp[1] - d * 0.5 + b), d * 1.05, d * 1.05, 0)]),
                           fill="#E0A458"))
    doc.add("Field", Shape(polygon([P(u, v, zf) for u, v in dia]), fill="#2FA35E", stroke=paper, width=s * 0.003))
    for (u, v) in dia:
        x, y = P(u, v, zf)
        doc.add("Field", Shape(polygon([(x, y - s * 0.006), (x + s * 0.01, y), (x, y + s * 0.006), (x - s * 0.01, y)]), fill=paper))
    _iso_lights(doc, P, spots, s * 0.24, s * 0.2, paper, cols[4], back=False)


def _col_floodlit(doc, rng, cx, cy, s, paper, bg0, cols):
    """A rectangular football ground in isometric: four stands round a sunken pitch, a floodlight at each corner."""
    P = _isoP(cx, cy + s * 0.05)
    A, B, h = s * 0.3, s * 0.2, s * 0.1
    zf = h * 0.4
    spots = [(A * 1.15, -B * 1.2), (-A * 1.15, B * 1.2), (-A * 1.15, -B * 1.2)]   # not the near corner: it would stand in front
    _iso_lights(doc, P, spots, s * 0.24, s * 0.2, paper, cols[4], back=True)
    stands = _stand(cols, 1)
    doc.add("Stadium", Shape(polygon([P(A, -B, 0), P(A, B, 0), P(A, B, h), P(A, -B, h)]), fill=shade(paper, -0.18)))   # the two near walls
    doc.add("Stadium", Shape(polygon([P(-A, B, 0), P(A, B, 0), P(A, B, h), P(-A, B, h)]), fill=shade(paper, -0.08)))
    for k in range(14):                                            # window slots
        t = (k + 0.3) / 14
        u0, u1 = -A + 2 * A * t, -A + 2 * A * (t + 0.4 / 14)
        doc.add("Stadium", Shape(polygon([P(u0, B, h * 0.25), P(u1, B, h * 0.25), P(u1, B, h * 0.75), P(u0, B, h * 0.75)]), fill=bg0))
        v0, v1 = -B + 2 * B * t, -B + 2 * B * (t + 0.4 / 14)
        doc.add("Stadium", Shape(polygon([P(A, v0, h * 0.25), P(A, v1, h * 0.25), P(A, v1, h * 0.75), P(A, v0, h * 0.75)]), fill=bg0))
    doc.add("Stadium", Shape(polygon([P(-A, -B, h), P(A, -B, h), P(A, B, h), P(-A, B, h)]), fill=paper))
    a2, b2 = A * 0.93, B * 0.9
    a3, b3 = A * 0.66, B * 0.6
    doc.add("Stadium", Shape(polygon([P(-a2, -b2, h), P(a2, -b2, h), P(a2, b2, h), P(-a2, b2, h)]), fill=stands))
    doc.add("Field", Shape(polygon([P(-a3, -b3, zf), P(a3, -b3, zf), P(a3, b3, zf), P(-a3, b3, zf)]), fill="#2FA35E"))
    for k in range(5):                                             # mowing stripes
        u0 = -a3 + 2 * a3 * k / 5
        doc.add("Field", Shape(polygon([P(u0, -b3, zf), P(u0 + a3 * 0.2, -b3, zf), P(u0 + a3 * 0.2, b3, zf), P(u0, b3, zf)]), fill="#279A52"))
    _pitch_lines(doc, P, a3 * 0.92, b3 * 0.88, zf, paper, s * 0.003)
    doc.add("Stadium", Shape(polygon([P(a2, -b2, h), P(a2, b2, h), P(a3, b3, zf), P(a3, -b3, zf)]), fill=shade(stands, -0.12)))   # near stands
    doc.add("Stadium", Shape(polygon([P(-a2, b2, h), P(a2, b2, h), P(a3, b3, zf), P(-a3, b3, zf)]), fill=shade(stands, -0.05)))
    for k in range(1, 8):                                          # dividers on the near stands
        t = k / 8
        doc.add("Stadium", Shape(polygon([P(-a2 + 2 * a2 * t, b2, h), P(-a3 + 2 * a3 * t, b3, zf)], closed=False), stroke=paper, width=s * 0.003))
        doc.add("Stadium", Shape(polygon([P(a2, -b2 + 2 * b2 * t, h), P(a3, -b3 + 2 * b3 * t, zf)], closed=False), stroke=paper, width=s * 0.003))
    _iso_lights(doc, P, spots, s * 0.24, s * 0.2, paper, cols[4], back=False)


_COLLAGE_STADIUMS = {"colonnade": _col_colonnade, "ballpark": _col_ballpark, "arena": _col_arena, "floodlit": _col_floodlit,
                     "track": _col_track, "tennis": _col_tennis}


# ============================================================================== tournament bracket over a pitch
def bracket_pitch(rng, W, H, pal):
    s = min(W, H)
    sky = rng.choice(["#3559A8", "#2A4D9B", "#4A3A9B", "#1F6F8B", "#7A2E5A", "#14213D"])
    doc = Doc(W, H, sky)
    for k in range(9):                                            # light rays from the centre top
        a0 = math.pi * (0.05 + 0.9 * k / 9)
        a1 = a0 + math.pi * 0.05
        R = max(W, H) * 1.5
        doc.add("Rays", Shape(polygon([(W / 2, H * 0.1), (W / 2 + math.cos(a0) * R, H * 0.1 + math.sin(a0) * R), (W / 2 + math.cos(a1) * R, H * 0.1 + math.sin(a1) * R)]),
                              fill=mix(sky, "#FFFFFF", 0.08)))
    gy = H * 0.62                                                 # the pitch in perspective
    doc.add("Pitch", Shape(rect(0, gy, W, H - gy), fill="#2BB24C"))
    for k in range(-8, 9, 2):
        x0, x1 = W / 2 + k * W * 0.06, W / 2 + k * W * 0.14
        doc.add("Pitch", Shape(polygon([(x0, gy), (x0 + W * 0.06, gy), (x1 + W * 0.14, H), (x1, H)]), fill="#119345"))
    line = "#E0E6E0"
    lw = s * 0.006
    doc.add("Lines", Shape(polygon([(0, gy + H * 0.04), (W, gy + H * 0.04)], closed=False), stroke=line, width=lw))
    doc.add("Lines", Shape(polygon([(W / 2, gy + H * 0.04), (W / 2, H)], closed=False), stroke=line, width=lw))
    doc.add("Lines", Shape(ellipse(W / 2, H * 0.86, W * 0.16, H * 0.08), stroke=line, width=lw))
    for side in (-1, 1):
        doc.add("Lines", Shape(polygon([(W / 2 + side * W * 0.38, gy + H * 0.04), (W / 2 + side * W * 0.42, H)], closed=False), stroke=line, width=lw))
    rounds = [("#F7E733", 8), ("#FFB02E", 4), ("#F7882F", 2), ("#EE3B24", 1)]
    ph = H * 0.06
    pw = W * 0.105
    for side in (-1, 1):                                          # the bracket on both sides
        prev = None
        for r_i, (col, n) in enumerate(rounds):
            x = W / 2 + side * (W * 0.44 - r_i * W * 0.1)
            if r_i == 0:
                ys = [H * 0.07 + i * (H * 0.62 / 7) for i in range(8)]
            else:
                ys = [(prev[2 * i] + prev[2 * i + 1]) / 2 for i in range(n)]
            if r_i == 3:
                ys = [H * 0.45]
            for i, y in enumerate(ys):
                if prev is not None:
                    for py_ in (prev[2 * i], prev[2 * i + 1]) if r_i < 3 else (prev[0], prev[1]):
                        xp = W / 2 + side * (W * 0.44 - (r_i - 1) * W * 0.1)
                        mx = (x + xp) / 2
                        doc.add("Links", Shape(polygon([(xp - side * pw / 2, py_), (mx, py_), (mx, y), (x + side * pw / 2, y)], closed=False), stroke="#FFFFFF", width=s * 0.004))
                doc.add("Pills", Shape(rounded_rect(x - pw / 2, y - ph / 2, pw, ph, ph / 2), fill=col, stroke="#FFFFFF", width=s * 0.004))
            prev = ys
    tw = W * 0.09                                                 # trophy and ball in the middle
    _trophy(doc, W / 2, H * 0.72, H * 0.42, "#DADDE2")
    soccer(doc, W / 2, H * 0.17, s * 0.11, rng.uniform(0, 1))
    return doc, _info("bracket_pitch", "Football Tournament Bracket with Trophy and Ball over a Pitch",
                      ["tournament bracket", "blank slots", "trophy", "soccer ball", "football pitch", "light rays"],
                      ["tournament", "bracket", "playoffs", "knockout stage", "football", "soccer", "championship", "schedule", "template"],
                      ["#F7E733", "#EE3B24"], sky)


# ============================================================================== Swiss modernist sport poster
def swiss_sport(rng, W, H, pal):
    s = min(W, H)
    paper = rng.choice(["#F7F6F2", "#FFFFFF", "#F2EFE6"])
    doc = Doc(W, H, paper)
    sets = [["#111111", "#3A1F5D", "#2E5DB8", "#E2231A", "#1E9C46"], ["#1B1B1B", "#F2A900", "#E2231A", "#0067B1", "#E9E3D5"],
            ["#0B3D2E", "#1E9C46", "#F2C230", "#E86A1A", "#C0222B"], ["#14213D", "#2E5DB8", "#7FB3E8", "#F2C230", "#E2231A"]]
    bands = rng.choice(sets)
    m = W * 0.08
    x0, x1 = m, W - m
    y0, y1 = H * 0.2, H * 0.2 + (x1 - x0)
    n = len(bands)
    for i, c in enumerate(bands):
        doc.add("Bands", Shape(rect(x0 + (x1 - x0) * i / n, y0, (x1 - x0) / n + 1, y1 - y0), fill=c))
    cx, cy, R = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.45
    lw = s * 0.006
    ball = rng.choice(["basket", "tennis", "volley", "globe"])
    doc.add("Lines", Shape(circle(cx, cy, R), stroke="#FFFFFF", width=lw))
    if ball == "basket":
        doc.add("Lines", Shape(polygon([(cx - R, cy), (cx + R, cy)], closed=False), stroke="#FFFFFF", width=lw))
        doc.add("Lines", Shape(polygon([(cx, cy - R), (cx, cy + R)], closed=False), stroke="#FFFFFF", width=lw))
        for side in (-1, 1):
            doc.add("Lines", Shape(arc(cx + side * R * 1.25, cy, R * 0.95, math.pi * (0.78 if side > 0 else -0.22), math.pi * (1.22 if side > 0 else 0.22)), stroke="#FFFFFF", width=lw))
    elif ball == "tennis":
        for side in (-1, 1):
            doc.add("Lines", Shape(arc(cx + side * R * 1.15, cy, R * 0.75, math.pi * (0.68 if side > 0 else -0.32), math.pi * (1.32 if side > 0 else 0.32)), stroke="#FFFFFF", width=lw))
    elif ball == "volley":
        for k in range(3):
            a = math.tau * k / 3 - math.pi / 2
            doc.add("Lines", Shape(arc(cx + math.cos(a) * R * 0.95, cy + math.sin(a) * R * 0.95, R * 0.95, a + math.pi * 0.65, a + math.pi * 1.35), stroke="#FFFFFF", width=lw))
    else:                                                          # like the reference: a top ring, an arc and a T of lines
        doc.add("Lines", Shape(circle(cx, cy - R * 0.88, R * 0.12), stroke="#FFFFFF", width=lw))
        doc.add("Lines", Shape(arc(cx, cy - R * 1.4, R * 1.1, math.pi * 0.27, math.pi * 0.73), stroke="#FFFFFF", width=lw))
        doc.add("Lines", Shape(polygon([(cx, cy - R * 0.76), (cx, cy + R)], closed=False), stroke="#FFFFFF", width=lw))
        doc.add("Lines", Shape(polygon([(cx, cy + R * 0.15), (cx + R, cy + R * 0.15)], closed=False), stroke="#FFFFFF", width=lw))
    for (yy, ww) in ((H * 0.12, 0.42), (H * 0.15, 0.25)):         # placeholder text bars (no words)
        doc.add("Type", Shape(rect(x0, yy, (x1 - x0) * ww, H * 0.012), fill="#111111"))
        doc.add("Type", Shape(rect(x1 - (x1 - x0) * 0.18, yy, (x1 - x0) * 0.18, H * 0.012), fill="#111111"))
    for yy in (y1 + H * 0.04, y1 + H * 0.07):
        doc.add("Type", Shape(rect(x0, yy, (x1 - x0) * 0.22, H * 0.012), fill="#111111"))
        doc.add("Type", Shape(rect(x1 - (x1 - x0) * 0.12, yy, (x1 - x0) * 0.12, H * 0.012), fill="#111111"))
    return doc, _poster_info("swiss_sport", "Swiss Style Sport Poster", "Swiss Style Modernist Sport Poster with Color Bands and White Line Ball, Minimal Mid Century Design",
                             ["Swiss Sport Poster", "Modernist Sport Poster", "Minimal Sport Poster"],
                             ["color bands", "line drawing", "ball seams", "grid"],
                             ["swiss style", "modernist", "sport", "poster", "minimal", "mid century", "typography", "bauhaus", "athletics", "geometric"],
                             bands[:4], paper, ["poster", "swiss", "sport"])


# ============================================================================== low-poly rays with a faceted ball
def lowpoly_rays(rng, W, H, pal):
    s = min(W, H)
    cols = rng.choice([["#2EC4B6", "#E71D36", "#FF9F1C", "#3D5A80", "#C1121F", "#8AC926", "#6A4C93", "#F2CC8F"],
                       ["#118AB2", "#EF476F", "#FFD166", "#06D6A0", "#073B4C", "#F78C6B", "#8338EC", "#3A86FF"],
                       ["#264653", "#2A9D8F", "#E9C46A", "#F4A261", "#E76F51", "#9B2226", "#BB3E03", "#94D2BD"]])
    bg0 = mix(cols[0], "#FFFFFF", 0.3)
    doc = Doc(W, H, bg0)
    ox, oy = (W * 1.05, H * 0.1) if rng.random() < 0.5 else (W * -0.05, H * 0.1)
    n = 26
    for k in range(n):                                            # shards fanning from the corner, each split into two tones
        a0 = math.atan2(H * 1.2 - oy, (W * 0.5 - ox)) + (k - n / 2) * 0.07 + rng.uniform(-0.02, 0.02)
        a1 = a0 + rng.uniform(0.05, 0.09)
        R = max(W, H) * 2
        far0 = (ox + math.cos(a0) * R, oy + math.sin(a0) * R)
        far1 = (ox + math.cos(a1) * R, oy + math.sin(a1) * R)
        c = rng.choice(cols)
        doc.add("Shards", Shape(polygon([(ox, oy), far0, far1]), fill=c))
        mid = (ox + math.cos((a0 + a1) / 2) * R * rng.uniform(0.2, 0.5), oy + math.sin((a0 + a1) / 2) * R * rng.uniform(0.2, 0.5))
        doc.add("Shards", Shape(polygon([(ox, oy), far0, mid]), fill=shade(c, rng.choice([-0.12, 0.1]))))
    bx, by, br = W * rng.uniform(0.42, 0.58), H * rng.uniform(0.42, 0.55), s * 0.3   # a faceted ball
    kind = rng.choice(["basket", "basket", "volley"])
    base = {"basket": "#F07A1A", "soccer": "#F4F4F4", "volley": "#F6E7B0"}[kind]
    ring = [(bx + math.cos(t) * br, by + math.sin(t) * br) for t in [math.tau * i / 12 for i in range(12)]]
    inner = [(bx + math.cos(t + 0.26) * br * 0.55, by + math.sin(t + 0.26) * br * 0.55) for t in [math.tau * i / 6 for i in range(6)]]
    for i in range(12):                                           # facets from the rim to an inner ring, shaded by direction
        a, b = ring[i], ring[(i + 1) % 12]
        c_ = inner[(i // 2) % 6]
        light = 0.5 + 0.5 * math.cos(math.tau * i / 12 + 2.3)
        doc.add("Ball", Shape(polygon([a, b, c_]), fill=mix(shade(base, -0.3), mix(base, "#FFFFFF", 0.35), light)))
        d_ = inner[((i + 1) // 2) % 6]
        if c_ != d_:
            doc.add("Ball", Shape(polygon([b, c_, d_]), fill=mix(shade(base, -0.2), base, light)))
    for i in range(6):
        light = 0.5 + 0.5 * math.cos(math.tau * i / 6 + 2.3)
        doc.add("Ball", Shape(polygon([(bx, by), inner[i], inner[(i + 1) % 6]]), fill=mix(base, mix(base, "#FFFFFF", 0.4), light)))
    seam = "#3A1A0A" if kind == "basket" else "#222222" if kind == "soccer" else "#2E5DB8"
    if kind == "basket":                                          # the real seams: a cross and two curved side seams
        lw = s * 0.009
        for p_ in ([(bx - br, by), (bx + br, by)], [(bx, by - br), (bx, by + br)]):
            doc.add("Ball", Shape(polygon(p_, closed=False), stroke=seam, width=lw))
        for sx in (-1, 1):
            doc.add("Ball", Shape(smooth_open([(bx + sx * br * 0.62, by - br * 0.78), (bx + sx * br * 0.38, by), (bx + sx * br * 0.62, by + br * 0.78)]),
                                  stroke=seam, width=lw))
        doc.add("Ball", Shape(circle(bx, by, br), stroke=seam, width=lw))
    elif kind == "soccer":
        doc.add("Ball", Shape(polygon([inner[i] for i in range(0, 6, 1)][:5]), fill=seam))
    else:
        for k in range(3):
            a = math.tau * k / 3
            doc.add("Ball", Shape(polygon([(bx, by), (bx + math.cos(a) * br, by + math.sin(a) * br)], closed=False), stroke=seam, width=s * 0.006))
    for k in range(5):                                            # speed shards trailing the ball
        a = math.atan2(oy - by, ox - bx) + (k - 2) * 0.12
        L = s * rng.uniform(0.25, 0.45)
        x0_, y0_ = bx + math.cos(a) * br * 1.1, by + math.sin(a) * br * 1.1
        doc.add("Trail", Shape(polygon([(x0_, y0_), (x0_ + math.cos(a + 0.03) * L, y0_ + math.sin(a + 0.03) * L), (x0_ + math.cos(a - 0.03) * L, y0_ + math.sin(a - 0.03) * L)]),
                               fill=mix("#FFFFFF", rng.choice(cols), 0.3)))
    return doc, _info("lowpoly_rays", "Low Poly Sport Background with Colorful Geometric Rays and a Faceted Ball",
                      ["low poly rays", "geometric shards", "faceted ball", "speed trail"],
                      ["low poly", "geometric", "dynamic", "basketball" if kind == "basket" else "soccer" if kind == "soccer" else "volleyball",
                       "abstract", "energy", "colorful", "speed", "poster background"], cols[:4], bg0)


# ============================================================================== empty esports stage
def esports_stage(rng, W, H, pal):
    s = min(W, H)
    bg0 = "#FFFFFF" if rng.random() < 0.5 else "#0E1A33"
    navy, mid, light = rng.choice([("#1F3157", "#3B5A9A", "#6FA0D6"), ("#2B1645", "#5B2A86", "#A77BD9"), ("#123A2E", "#1F6F54", "#5FC29A"),
                                   ("#3A1212", "#7A2424", "#D96A6A"), ("#1A1A1A", "#3D3D3D", "#8A8A8A")])
    team = rng.sample([("#A3002E", "#E04A3A"), ("#E8A32A", "#F2C14E"), ("#1E9C8A", "#3FD1B8"), ("#7B3FBF", "#B88CF2"),
                       ("#0077B6", "#48CAE4"), ("#D81159", "#FF7AA2"), ("#2B9348", "#80ED99"), ("#F3722C", "#F9C74F")], 2)
    doc = Doc(W, H, bg0)
    doc.add("Base", Shape(ellipse(W / 2, H * 0.62, W * 0.47, H * 0.36), fill=mix(light, bg0, 0.2)))
    doc.add("Wall", Shape(rect(W * 0.1, H * 0.18, W * 0.8, H * 0.55), fill=mid))
    for k in range(4):                                            # stage light beams instead of a crowd
        x = W * (0.15 + 0.7 * k / 3)
        doc.add("Beams", Shape(polygon([(x - W * 0.01, H * 0.18), (x + W * 0.01, H * 0.18), (x + W * 0.08, H * 0.73), (x - W * 0.08, H * 0.73)]), fill=mix(mid, "#FFFFFF", 0.12)))
        doc.add("Beams", Shape(rect(x - W * 0.02, H * 0.17, W * 0.04, H * 0.025), fill=navy))
    sx, sy, sw, sh = W * 0.33, H * 0.08, W * 0.34, H * 0.3        # the big screen: VS with two emblem discs
    doc.add("Screen", Shape(rect(sx, sy, sw, sh), fill=light, stroke=mid, width=s * 0.006))
    from . import fonts
    sh_, w_, _, _ = fonts.text("montserrat_bold", "VS", W / 2, sy + sh * 0.2, sh * 0.16, None, navy, keep_case=True)
    for g in sh_:
        doc.add("Screen", g)
    for side, (c1, c2) in zip((-1, 1), team):
        doc.add("Screen", Shape(rect(W / 2 + side * sw * 0.32 - sw * 0.13, sy + sh * 0.12, sw * 0.26, sh * 0.08), fill=c1))
        for j in range(5):
            doc.add("Screen", Shape(rect(W / 2 + side * sw * 0.32 - sw * 0.13, sy + sh * (0.3 + 0.1 * j), sw * 0.26, sh * 0.03), fill="#FFFFFF"))
        doc.add("Screen", Shape(circle(W / 2 + side * sw * 0.1, sy + sh * 0.55, sh * 0.14), fill=mix(light, "#FFFFFF", 0.6)))
    doc.add("Screen", Shape(rect(W / 2 - sw * 0.1, sy + sh * 0.85, sw * 0.2, sh * 0.05), fill=mid))
    for side, (c1, c2) in zip((-1, 1), team):                      # team desks, monitors, empty chairs
        dx0 = W / 2 + side * W * 0.3 - W * 0.17
        for j in range(2):
            mx = dx0 + W * (0.05 + 0.17 * j)
            doc.add("Chairs", Shape(rounded_rect(mx + W * 0.045 - W * 0.032, H * 0.38, W * 0.064, H * 0.26, W * 0.025), fill=c2))
            doc.add("Chairs", Shape(rounded_rect(mx + W * 0.045 - W * 0.02, H * 0.4, W * 0.04, H * 0.06, W * 0.015), fill=shade(c2, -0.2)))
            doc.add("Monitors", Shape(rect(mx, H * 0.46, W * 0.09, H * 0.12), fill=navy))
            doc.add("Monitors", Shape(rect(mx + W * 0.04, H * 0.58, W * 0.01, H * 0.04), fill=navy))
            doc.add("Monitors", Shape(rect(mx + W * 0.02, H * 0.49, W * 0.05, H * 0.05), fill=mix(navy, "#FFFFFF", 0.15)))
        doc.add("Desk", Shape(rect(dx0, H * 0.62, W * 0.34, H * 0.02), fill="#E8EEF8"))
        doc.add("Desk", Shape(rect(dx0, H * 0.64, W * 0.34, H * 0.24), fill=navy))
        for j in range(2):
            x = dx0 + W * (0.04 + 0.17 * j)
            doc.add("Desk", Shape(polygon([(x, H * 0.86), (x + W * 0.02, H * 0.68), (x + W * 0.1, H * 0.68), (x + W * 0.12, H * 0.86)], closed=False),
                                  stroke="#E8EEF8", width=s * 0.004))
        doc.add("Desk", Shape(rect(dx0 + (W * 0.3 if side < 0 else 0), H * 0.62, W * 0.04, H * 0.26), fill=c1))
    doc.add("Plinth", Shape(rect(W * 0.45, H * 0.64, W * 0.1, H * 0.24), fill=navy))
    for k in range(3):
        doc.add("Plinth", Shape(polygon([(W * 0.465, H * (0.69 + 0.06 * k)), (W * 0.535, H * (0.69 + 0.06 * k))], closed=False), stroke="#E8A32A", width=s * 0.004))
    _trophy(doc, W / 2, H * 0.53, H * 0.2, "#E8A32A")
    for (x, y) in ((W * 0.42, H * 0.45), (W * 0.58, H * 0.45), (W * 0.41, H * 0.58), (W * 0.59, H * 0.58)):
        doc.add("Sparkles", Shape(polygon([(x, y - s * 0.03), (x + s * 0.008, y - s * 0.008), (x + s * 0.03, y), (x + s * 0.008, y + s * 0.008),
                                           (x, y + s * 0.03), (x - s * 0.008, y + s * 0.008), (x - s * 0.03, y), (x - s * 0.008, y - s * 0.008)]), fill="#FFFFFF"))
    return doc, _info("esports_stage", "Esports Tournament Arena Stage with Team Desks, VS Screen and Trophy",
                      ["esports stage", "gaming desks", "monitors", "gaming chairs", "vs screen", "trophy", "stage lights"],
                      ["esports", "gaming tournament", "video games", "championship", "arena", "competition", "streaming", "gamers", "team vs team"],
                      [team[0][0], team[1][0], mid], bg0)


STYLES = {"gear_flatlay": "Flat sports gear set", "stadium_city": "Cartoon stadium by the city", "stadium_collage": "Collage stadium poster",
          "bracket_pitch": "Bracket over a pitch", "lowpoly_rays": "Low-poly rays and ball", "esports_stage": "Esports arena stage"}
POSTERS = {"stadium_collage": ("Collage stadium poster", stadium_collage), "swiss_sport": ("Swiss sport poster", swiss_sport)}
GENERATORS = {k: globals()[k] for k in STYLES}
