"""Retro-futuristic design element sets: sparkles, starbursts, orbits, wire spheres, arches, blobs, spirals, checker
circles, squiggles and more, drawn in solid black (the "Y2K / brutalist" look) or in retro colours, laid out in a
grid with a clear margin. Ideas from GraphicRiver's best-selling "Big Set of Retro Futuristic Design Elements"."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, arc

SCHEMES = {
    "black": dict(bg="#FFFFFF", cols=["#111111"], knock="#FFFFFF"),
    "black_cream": dict(bg="#F3EEE3", cols=["#111111"], knock="#F3EEE3"),
    "acid": dict(bg="#111111", cols=["#C6FF3D"], knock="#111111"),
    "retro": dict(bg="#F6EBDD", cols=["#E4572E", "#F3A712", "#29335C", "#669BBC", "#A8C686"], knock="#F6EBDD"),
    "y2k": dict(bg="#F1F1F1", cols=["#6C63FF", "#FF5DA2", "#00C2A8", "#111111"], knock="#F1F1F1"),
    "chrome_blue": dict(bg="#E9EEF5", cols=["#1E3A8A", "#3B82F6", "#111827"], knock="#E9EEF5"),
}


def _P(cx, cy, s, pts):
    return [(cx + x * s, cy + y * s) for x, y in pts]


def sparkle4(cx, cy, s, c, k, rng, thin=0.18):
    pts = []
    for i in range(32):
        a = math.tau * i / 32
        r = (abs(math.cos(a)) ** 6 + abs(math.sin(a)) ** 6)
        pts.append((math.cos(a) * (thin + (1 - thin) * r), math.sin(a) * (thin + (1 - thin) * r)))
    return [Shape(smooth_closed(_P(cx, cy, s, pts), 0.5), fill=c)]


def sparkle_curved(cx, cy, s, c, k, rng):
    pts = []
    for i in range(4):
        a = math.pi / 2 * i - math.pi / 2
        pts.append((math.cos(a), math.sin(a)))
        b = a + math.pi / 4
        pts.append((math.cos(b) * 0.12, math.sin(b) * 0.12))
    return [Shape(smooth_closed(_P(cx, cy, s, pts), 0.25), fill=c)]


def starburst(cx, cy, s, c, k, rng):
    n = rng.choice([12, 16, 20, 24])
    return [Shape(star(cx, cy, s, s * rng.uniform(0.62, 0.78), n), fill=c)]


def wavy_burst(cx, cy, s, c, k, rng):
    n = rng.choice([10, 12, 14])
    pts = [(math.cos(math.tau * i / (n * 8)) * (0.82 + 0.18 * math.cos(math.tau * i / 8)),
            math.sin(math.tau * i / (n * 8)) * (0.82 + 0.18 * math.cos(math.tau * i / 8))) for i in range(n * 8)]
    return [Shape(polygon(_P(cx, cy, s, pts)), fill=c)]


def orbit(cx, cy, s, c, k, rng):
    out = [Shape(circle(cx, cy, s * 0.22), fill=c)]
    for i in range(3):
        out.append(Shape(ellipse(cx, cy, s * 0.95, s * 0.32).rotate(math.pi / 3 * i, cx, cy), stroke=c, width=s * 0.05))
    return out


def planet(cx, cy, s, c, k, rng):
    out = [Shape(circle(cx, cy, s * 0.55), fill=c)]
    ring = Path()
    out.append(Shape(ellipse(cx, cy, s * 0.98, s * 0.26).rotate(-0.35, cx, cy), stroke=c, width=s * 0.08))
    out.append(Shape(ellipse(cx, cy, s * 0.98, s * 0.26).rotate(-0.35, cx, cy), stroke=k, width=s * 0.03))
    return out


def wire_sphere(cx, cy, s, c, k, rng):
    w = s * 0.035
    out = [Shape(circle(cx, cy, s * 0.92), stroke=c, width=w)]
    for f in (0.3, 0.62, 0.86):
        out.append(Shape(ellipse(cx, cy, s * 0.92 * f, s * 0.92), stroke=c, width=w))
        out.append(Shape(ellipse(cx, cy, s * 0.92, s * 0.92 * f), stroke=c, width=w))
    out.append(Shape(polygon([(cx - s * 0.92, cy), (cx + s * 0.92, cy)], closed=False), stroke=c, width=w))
    out.append(Shape(polygon([(cx, cy - s * 0.92), (cx, cy + s * 0.92)], closed=False), stroke=c, width=w))
    return out


def arch_stripes(cx, cy, s, c, k, rng):
    out = []
    n = rng.choice([3, 4, 5])
    for i in range(n):
        r0 = s * (1 - i / n)
        out.append(Shape(arc(cx, cy + s * 0.5, r0 - s * 0.5 / n * 0.0 - s * 0.09, math.pi, math.tau), stroke=c, width=s / n * 0.6, cap="butt"))
    return out


def blob(cx, cy, s, c, k, rng):
    n = 9
    pts = [(math.cos(math.tau * i / n) * rng.uniform(0.62, 1.0), math.sin(math.tau * i / n) * rng.uniform(0.62, 1.0)) for i in range(n)]
    return [Shape(smooth_closed(_P(cx, cy, s, pts), 0.5), fill=c)]


def spiral(cx, cy, s, c, k, rng):
    pts = [(cx + math.cos(t) * s * t / 19, cy + math.sin(t) * s * t / 19) for t in [i * 0.2 for i in range(1, 92)]]
    return [Shape(smooth_open(pts), stroke=c, width=s * 0.09, cap="round")]


def checker_circle(cx, cy, s, c, k, rng):
    from .clipshape import clip
    n = 6
    cells = []
    for i in range(n):
        for j in range(n):
            if (i + j) % 2 == 0:
                cells.append(Shape(rect(cx - s + 2 * s * i / n, cy - s + 2 * s * j / n, 2 * s / n, 2 * s / n), fill=c))
    return clip(cells, circle(cx, cy, s * 0.95)) + [Shape(circle(cx, cy, s * 0.95), stroke=c, width=s * 0.04)]


def squiggle(cx, cy, s, c, k, rng):
    pts = [(cx - s * 0.9 + s * 1.8 * i / 40, cy + math.sin(i / 40 * math.tau * 2.5) * s * 0.35) for i in range(41)]
    return [Shape(smooth_open(pts), stroke=c, width=s * 0.16, cap="round")]


def flower(cx, cy, s, c, k, rng):
    n = rng.choice([5, 6, 8])
    pts = []
    for i in range(n * 12):
        a = math.tau * i / (n * 12)
        r = 0.62 + 0.38 * abs(math.cos(a * n / 2))
        pts.append((math.cos(a) * r, math.sin(a) * r))
    return [Shape(smooth_closed(_P(cx, cy, s, pts), 0.3), fill=c), Shape(circle(cx, cy, s * 0.2), fill=k)]


def cross_plus(cx, cy, s, c, k, rng):
    t = s * 0.3
    return [Shape(rounded_rect(cx - t / 2, cy - s, t, 2 * s, t / 2), fill=c), Shape(rounded_rect(cx - s, cy - t / 2, 2 * s, t, t / 2), fill=c)]


def half_circles(cx, cy, s, c, k, rng):
    out = []
    for j in range(2):
        for i in range(2):
            x = cx - s * 0.5 + i * s
            y = cy - s * 0.5 + j * s
            a0 = math.pi * ((i + j) % 2)
            p = arc(x, y, s * 0.48, a0, a0 + math.pi)
            p.Z()
            out.append(Shape(p, fill=c))
    return out


def rings(cx, cy, s, c, k, rng):
    return [Shape(circle(cx, cy, s * f), stroke=c, width=s * 0.06) for f in (0.95, 0.7, 0.45, 0.2)]


def dots_grid(cx, cy, s, c, k, rng):
    out = []
    for i in range(5):
        for j in range(5):
            out.append(Shape(circle(cx - s * 0.8 + s * 0.4 * i, cy - s * 0.8 + s * 0.4 * j, s * 0.09), fill=c))
    return out


def arrow_retro(cx, cy, s, c, k, rng):
    pts = [(-0.9, -0.18), (0.25, -0.18), (0.25, -0.55), (0.95, 0), (0.25, 0.55), (0.25, 0.18), (-0.9, 0.18)]
    return [Shape(polygon(_P(cx, cy, s, pts)), fill=c)]


def eye(cx, cy, s, c, k, rng):
    return [Shape(smooth_closed(_P(cx, cy, s, [(-1, 0), (0, -0.55), (1, 0), (0, 0.55)]), 0.35), fill=c),
            Shape(circle(cx, cy, s * 0.32), fill=k), Shape(circle(cx, cy, s * 0.16), fill=c)]


def sun_rays(cx, cy, s, c, k, rng):
    out = [Shape(circle(cx, cy, s * 0.42), fill=c)]
    n = rng.choice([8, 12])
    for i in range(n):
        a = math.tau * i / n
        out.append(Shape(polygon([(cx + math.cos(a) * s * 0.55, cy + math.sin(a) * s * 0.55), (cx + math.cos(a) * s, cy + math.sin(a) * s)],
                                 closed=False), stroke=c, width=s * 0.08, cap="round"))
    return out


def star_rounded(cx, cy, s, c, k, rng):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + math.pi / 5 * i
        r = 1.0 if i % 2 == 0 else 0.5
        pts.append((math.cos(a) * r, math.sin(a) * r))
    return [Shape(smooth_closed(_P(cx, cy, s, pts), 0.15), fill=c)]


def heart_y2k(cx, cy, s, c, k, rng):
    pts = [(0, 0.85), (-0.9, -0.05), (-0.75, -0.7), (-0.25, -0.8), (0, -0.45), (0.25, -0.8), (0.75, -0.7), (0.9, -0.05)]
    return [Shape(smooth_closed(_P(cx, cy, s, pts), 0.45), fill=c)]


SHAPES = [sparkle4, sparkle_curved, starburst, wavy_burst, orbit, planet, wire_sphere, arch_stripes, blob, spiral, checker_circle,
          squiggle, flower, cross_plus, half_circles, rings, dots_grid, arrow_retro, eye, sun_rays, star_rounded, heart_y2k]


def retro_elements(rng, W, H, pal):
    key = rng.choice(list(SCHEMES))
    S = SCHEMES[key]
    doc = Doc(W, H, S["bg"])
    n = rng.choice([12, 16, 20, 24])
    shapes = rng.sample(SHAPES, min(n, len(SHAPES)))
    while len(shapes) < n:
        shapes.append(rng.choice(SHAPES))
    m = min(W, H) * 0.07
    IW, IH = W - 2 * m, H - 2 * m
    best = None
    for cols in range(2, n + 1):
        rows = math.ceil(n / cols)
        cw, ch = IW / cols, IH / rows
        t = min(cw, ch)
        if best is None or t > best[0]:
            best = (t, cols, rows, cw, ch)
    t, cols, rows, cw, ch = best
    for i, fn in enumerate(shapes):
        r, c = divmod(i, cols)
        in_row = min(cols, n - r * cols)
        x0 = m + (IW - in_row * cw) / 2
        cx, cy = x0 + (c + 0.5) * cw, m + (r + 0.5) * ch
        col = S["cols"][i % len(S["cols"])]
        s = t * 0.36 * rng.uniform(0.85, 1.0)
        for sh in fn(cx, cy, s, col, S["knock"], rng):
            doc.add("Elements", sh)
    look = {"black": "Black", "black_cream": "Black", "acid": "Acid Green on Black", "retro": "Retro Colored", "y2k": "Y2K Colored",
            "chrome_blue": "Blue"}[key]
    title = (f"Big Set of {n} {look} Retro Futuristic Design Elements: Sparkles, Starbursts, Orbits, Wireframe Spheres and Abstract Shapes, "
             "Y2K Vector Collection")
    return doc, {"kind": "ornament", "style": "retro_elements", "subject": "Retro Futuristic Design Elements", "count": n,
                 "motifs": ["retro futuristic elements", "sparkles", "starbursts", "abstract shapes"],
                 "tags": ["retro futuristic", "y2k", "design elements", "abstract shapes", "geometric", "sparkle", "starburst", "star",
                          "orbit", "planet", "wireframe", "brutalism", "trendy", "aesthetic", "set", "collection", "minimal", "icons",
                          "stickers", "graphic"], "colors": S["cols"][:3], "bg": S["bg"], "size_class": "design_elements",
                 "title_parts": (title, [f"Set of {n} Retro Futuristic Elements", "Retro Futuristic Design Elements"],
                                 f"A set of {n} retro futuristic Y2K design elements."),
                 "must": ["retro futuristic", "y2k"], "generic_key": "object"}


STYLES = {"retro_elements": "Retro futuristic design elements (Y2K shapes)"}
GENERATORS = {"retro_elements": retro_elements}
