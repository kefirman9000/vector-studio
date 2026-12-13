"""Still more seamless patterns: lemons with leaves and slices, retro 70s mushrooms, one-line faces and a
celestial moons-and-stars print."""
import math

from .core import Doc, Shape, Path, circle, ellipse, polygon, smooth_open, smooth_closed, star, shade, mix, luminance, contrast
from .params import S, count, spacing
from .patterns import _setup, _place, _repeat, _info
from .patterns3 import _two, _rot


def _wrap_groups(groups, T):
    """Copy each motif group whole across the tile edges it crosses, so wrapped motifs keep all their parts."""
    out = []
    for group in groups:
        xs0, ys0, xs1, ys1 = zip(*[g.bbox() for g in group])
        x0, y0, x1, y1 = min(xs0), min(ys0), max(xs1), max(ys1)
        for dx in [0.0] + ([T] if x0 < 0 else []) + ([-T] if x1 > T else []):
            for dy in [0.0] + ([T] if y0 < 0 else []) + ([-T] if y1 > T else []):
                out += [g.moved(dx, dy) if (dx or dy) else g for g in group]
    return out


# ============================================================================== lemons
_CITRUS = [("#FFF8E1", "#F9D423", "#F2B705", "#4C9A2A", "#2F6B1F"),      # lemons
           ("#FDF0E6", "#F79533", "#E4572E", "#3E8E41", "#2B5F2D"),      # oranges
           ("#1F3B57", "#F9D423", "#F2B705", "#6FBF4B", "#3E8E41"),      # lemons on navy
           ("#F4F1E8", "#B7D84B", "#8DB33A", "#3E8E41", "#2B5F2D")]      # limes


def _lemon(x, y, r, a):
    pts = [(-1.15, 0), (-0.9, -0.42), (-0.3, -0.66), (0.3, -0.66), (0.9, -0.42), (1.15, 0), (0.9, 0.42), (0.3, 0.66),
           (-0.3, 0.66), (-0.9, 0.42)]
    pts = [(px * r, py * r) for px, py in pts]
    return smooth_closed(_rot(pts, x, y, a), 0.45)


def _leaf(x, y, L, a):
    pts = [(0, 0), (L * 0.4, -L * 0.22), (L, 0), (L * 0.4, L * 0.22)]
    return smooth_closed(_rot(pts, x, y, a), 0.45)


def lemons(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, fruit, dark, leaf, leafd = rng.choice(_CITRUS)
    size = S(T * rng.uniform(0.07, 0.1))
    pts = _place(rng, T, spacing(size * 2.6), count(140, 4, 600), "tossed")
    groups = []
    for (x, y, k, a, filler) in pts:
        g = []
        r = size * (rng.uniform(0.85, 1.1) if not filler else 0.5)
        ang = rng.uniform(0, math.tau)
        kind = "slice" if filler or rng.random() < 0.25 else "whole"
        if kind == "whole":
            for side in (-1, 1):                                 # two leaves at the stem end
                ex, ey = x + math.cos(ang) * r * 1.1, y + math.sin(ang) * r * 1.1
                g.append(Shape(_leaf(ex, ey, r * 1.1, ang + side * 0.6), fill=leaf if side > 0 else leafd))
            g.append(Shape(_lemon(x, y, r, ang), fill=fruit))
            g.append(Shape(ellipse(0, 0, r * 0.32, r * 0.12).rotate(ang, 0, 0).translate(
                x - math.sin(ang) * r * 0.28 - math.cos(ang) * r * 0.2, y + math.cos(ang) * r * -0.28 - math.sin(ang) * r * 0.2),
                fill=mix(fruit, "#FFFFFF", 0.55)))
            g.append(Shape(circle(x - math.cos(ang) * r * 1.14, y - math.sin(ang) * r * 1.14, r * 0.07), fill=dark))
        else:
            g.append(Shape(circle(x, y, r * 0.8), fill=dark))
            g.append(Shape(circle(x, y, r * 0.7), fill=mix(fruit, "#FFFFFF", 0.65)))
            for s_ in range(8):                                  # segments
                a0 = ang + math.tau * s_ / 8 + 0.07
                a1 = ang + math.tau * (s_ + 1) / 8 - 0.07
                seg = [(x + math.cos(a0) * r * 0.1, y + math.sin(a0) * r * 0.1)]
                seg += [(x + math.cos(a0 + (a1 - a0) * t / 4) * r * 0.6, y + math.sin(a0 + (a1 - a0) * t / 4) * r * 0.6) for t in range(5)]
                g.append(Shape(polygon(seg), fill=fruit))
        groups.append(g)
    for _ in range(int(len(pts) * 0.6)):                         # loose leaves between
        x, y = rng.uniform(0, T), rng.uniform(0, T)
        groups.append([Shape(_leaf(x, y, size * rng.uniform(0.6, 0.9), rng.uniform(0, math.tau)), fill=rng.choice([leaf, leafd]))])
    rng.shuffle(groups)
    doc = Doc(W, H, bg)
    _repeat(doc, "Lemons", _wrap_groups(groups, T), T, rx, ry)
    return doc, _info("lemons", "Lemons with Leaves and Slices", ["lemons", "citrus", "lemon slices", "leaves"],
                      ["summer", "fresh", "fruit", "citrus", "kitchen", "mediterranean", "bright", "tropical"],
                      [fruit, leaf, dark], bg, reps)


# ============================================================================== retro mushrooms
_SHROOM = [("#F6EBD9", ["#E2553F", "#F0A23B", "#B5532C", "#7E9F6B", "#D98A6C"], "#4A2E25", "#FFF5E6"),
           ("#2E2A3B", ["#F25C54", "#F7B267", "#F4845F", "#A2D2A0", "#F79D84"], "#1C1A24", "#FFF1DD"),
           ("#E9F1E5", ["#D1495B", "#EDAE49", "#00798C", "#30638E", "#F08A5D"], "#223843", "#FFFAF0")]


def _mushroom(x, y, r, cap, stem, ink, dots, rng, kind):
    g = []
    w = r * 0.05
    sw = r * rng.uniform(0.32, 0.42)
    sh = r * rng.uniform(0.75, 1.0)
    p = Path()                                                   # stem: slightly flared at the foot
    p.M(x - sw / 2, y)
    p.C(x - sw * 0.55, y + sh * 0.5, x - sw * 0.7, y + sh * 0.9, x - sw * 0.62, y + sh)
    p.L(x + sw * 0.62, y + sh)
    p.C(x + sw * 0.7, y + sh * 0.9, x + sw * 0.55, y + sh * 0.5, x + sw / 2, y)
    p.Z()
    g.append(Shape(p, fill=stem, stroke=ink, width=w))
    p = Path()                                                   # cap: a dome, or a flatter wide cap
    hh = r * (0.9 if kind == "dome" else 0.55)
    p.M(x - r, y + r * 0.05)
    p.C(x - r, y - hh * 1.3, x + r, y - hh * 1.3, x + r, y + r * 0.05)
    p.C(x + r * 0.5, y - r * 0.08, x - r * 0.5, y - r * 0.08, x - r, y + r * 0.05)
    p.Z()
    g.append(Shape(p, fill=cap, stroke=ink, width=w))
    for (dx, dy, rr) in rng.sample([(-0.55, -0.15, 0.13), (-0.15, -0.5, 0.16), (0.3, -0.32, 0.12), (0.62, -0.1, 0.09),
                                    (0.1, -0.12, 0.08), (-0.35, -0.42, 0.08)], 4):
        g.append(Shape(circle(x + dx * r, y + dy * hh / 0.9, rr * r), fill=dots))
    return g


def mushrooms(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, caps, ink, dots = rng.choice(_SHROOM)
    stem = mix(dots, caps[1], 0.15)
    size = S(T * rng.uniform(0.07, 0.1))
    pts = _place(rng, T, spacing(size * 2.5), count(140, 4, 600), "tossed")
    groups = []
    for (x, y, k, a, filler) in pts:
        if filler:                                               # tiny sparkles and dots between
            r = size * 0.18
            groups.append([Shape(star(x, y, r, r * 0.35, 4), fill=rng.choice(caps))])
            continue
        r = size * rng.uniform(0.75, 1.15)
        groups.append(_mushroom(x, y - r * 0.3, r, rng.choice(caps), stem, ink, dots, rng, rng.choice(["dome", "flat"])))
    doc = Doc(W, H, bg)
    _repeat(doc, "Mushrooms", _wrap_groups(groups, T), T, rx, ry)
    return doc, _info("mushrooms", "Retro 70s Mushrooms", ["mushrooms", "toadstools", "sparkles"],
                      ["retro", "70s", "groovy", "cottagecore", "forest", "whimsical", "boho", "autumn", "nature"],
                      caps[:3], bg, reps)


# ============================================================================== one-line faces
def _face(x, y, r, a, rng):
    """A minimal line-art face: the jaw and cheek as one curve, closed eyes, a long nose line and small lips."""
    paths = []
    tilt = rng.uniform(-0.25, 0.25)

    def P(pts):
        return smooth_open(_rot([(px * r, py * r) for px, py in pts], x, y, a + tilt))
    paths.append(P([(-0.55, -0.9), (-0.72, -0.2), (-0.6, 0.45), (-0.2, 0.9), (0.15, 0.95), (0.5, 0.6), (0.7, 0.0), (0.62, -0.7)]))
    for ex in (-0.3, 0.3):                                       # closed eyes with lashes
        paths.append(P([(ex - 0.17, -0.18), (ex, -0.1), (ex + 0.17, -0.18)]))
        for lx in (-0.1, 0.0, 0.1):
            paths.append(P([(ex + lx, -0.11), (ex + lx * 1.4, -0.02)]))
    paths.append(P([(-0.12, -0.55), (-0.06, -0.3), (0.0, 0.12), (0.1, 0.2), (0.02, 0.26)]))   # brow into nose
    paths.append(P([(-0.16, 0.48), (-0.05, 0.43), (0.0, 0.46), (0.05, 0.43), (0.16, 0.48)]))  # upper lip
    paths.append(P([(-0.13, 0.5), (0.0, 0.58), (0.13, 0.5)]))                                # lower lip
    if rng.random() < 0.6:                                       # a sweep of hair
        paths.append(P([(-0.55, -0.9), (-0.1, -1.15), (0.45, -1.05), (0.85, -0.6), (0.95, 0.1)]))
    return paths


def line_faces(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, ink = _two(rng, pal)
    if rng.random() < 0.5:
        bg, ink = rng.choice([("#F3EDE4", "#2B2523"), ("#E8DCCB", "#3B2F2A"), ("#F6E7E1", "#9C4A3C"), ("#1E1E1E", "#EDE6DA")])
    accent = rng.choice(["#D98C6A", "#C9A66B", "#8FA38A", "#D4A5A5"])
    size = S(T * rng.uniform(0.09, 0.12))
    pts = _place(rng, T, spacing(size * 2.4), count(120, 4, 500), "tossed")
    groups = []
    for (x, y, k, a, filler) in pts:
        if filler:
            if rng.random() < 0.5:                              # small leaves and blobs between faces
                groups.append([Shape(_leaf(x, y, size * 0.5, rng.uniform(0, math.tau)), fill=accent)])
            else:
                groups.append([Shape(circle(x, y, size * 0.2), fill=accent)])
            continue
        r = size * rng.uniform(0.85, 1.1)
        g = []
        if rng.random() < 0.4:                                   # a soft colour blob behind some faces
            g.append(Shape(ellipse(x + r * 0.25, y + r * 0.1, r * 0.6, r * 0.75), fill=mix(accent, bg, 0.35)))
        g += [Shape(p_, stroke=ink, width=size * 0.03, cap="round") for p_ in _face(x, y, r, rng.uniform(-0.4, 0.4), rng)]
        groups.append(g)
    doc = Doc(W, H, bg)
    _repeat(doc, "Faces", _wrap_groups(groups, T), T, rx, ry)
    return doc, _info("line_faces", "One Line Art Faces", ["line art faces", "abstract faces", "closed eyes", "leaves"],
                      ["line art", "minimal", "abstract", "feminine", "modern", "boho", "aesthetic", "contemporary", "beauty"],
                      [ink, accent], bg, reps)


# ============================================================================== celestial moons and stars
_CEL = [("#1B2341", "#E8C468", "#F4E3B2"), ("#0F1A2B", "#D9B26B", "#EAD9B0"), ("#F3E9DC", "#1B2341", "#C99A4B"),
        ("#3A2F5B", "#F2C46D", "#F7E7C4")]


def _crescent(x, y, r, a, bg):
    return [Shape(circle(x, y, r), fill=None), Shape(circle(x + math.cos(a) * r * 0.42, y + math.sin(a) * r * 0.42, r * 0.86), fill=bg)]


def celestial(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, gold, pale = rng.choice(_CEL)
    size = S(T * rng.uniform(0.06, 0.085))
    pts = _place(rng, T, spacing(size * 2.2), count(160, 4, 700), "tossed")
    groups = []
    for (x, y, k, a, filler) in pts:
        roll = rng.random()
        if filler:
            groups.append([Shape(circle(x, y, size * 0.06), fill=pale)])
        elif roll < 0.3:                                         # crescent moon, sometimes with a sleepy face
            r = size * rng.uniform(0.8, 1.1)
            ang = rng.uniform(0, math.tau)
            g = [Shape(circle(x, y, r), fill=gold), Shape(circle(x + math.cos(ang) * r * 0.45, y + math.sin(ang) * r * 0.45, r * 0.85), fill=bg)]
            groups.append(g)
        elif roll < 0.6:                                         # four-point sparkle
            r = size * rng.uniform(0.5, 0.8)
            p = Path()
            p.M(x, y - r)
            for (qx, qy) in ((x + r, y), (x, y + r), (x - r, y), (x, y - r)):
                p.C(x + (p.cmds[-1][-2] - x) * 0.15, y + (p.cmds[-1][-1] - y) * 0.15, x + (qx - x) * 0.15, y + (qy - y) * 0.15, qx, qy)
            p.Z()
            groups.append([Shape(p, fill=pale if rng.random() < 0.5 else gold)])
        elif roll < 0.8:                                         # five-point star
            r = size * rng.uniform(0.35, 0.55)
            groups.append([Shape(star(x, y, r, r * 0.45, 5).rotate(rng.uniform(-0.3, 0.3), x, y), fill=gold)])
        elif roll < 0.9:                                         # little sun with rays
            r = size * 0.4
            g = [Shape(circle(x, y, r), fill=gold)]
            for j in range(10):
                ang = math.tau * j / 10
                g.append(Shape(polygon([(x + math.cos(ang) * r * 1.25, y + math.sin(ang) * r * 1.25),
                                        (x + math.cos(ang) * r * 1.7, y + math.sin(ang) * r * 1.7)], closed=False),
                               stroke=gold, width=size * 0.05))
            groups.append(g)
        else:                                                    # a tiny constellation
            stars = [(x + rng.uniform(-1, 1) * size, y + rng.uniform(-1, 1) * size) for _ in range(4)]
            stars.sort()
            g = [Shape(polygon(stars, closed=False), stroke=mix(pale, bg, 0.4), width=size * 0.02)]
            g += [Shape(circle(sx, sy, size * 0.07), fill=pale) for sx, sy in stars]
            groups.append(g)
    doc = Doc(W, H, bg)
    _repeat(doc, "Celestial", _wrap_groups(groups, T), T, rx, ry)
    return doc, _info("celestial", "Celestial Moons and Stars", ["crescent moons", "stars", "sparkles", "constellations", "suns"],
                      ["celestial", "night sky", "mystical", "boho", "astrology", "magic", "dreamy", "witchy", "gold"],
                      [gold, pale], bg, reps)


STYLES = {"lemons": "Lemons and slices", "mushrooms": "Retro mushrooms", "line_faces": "One-line faces",
          "celestial": "Celestial moons and stars"}
GENERATORS = {"lemons": lemons, "mushrooms": mushrooms, "line_faces": line_faces, "celestial": celestial}
