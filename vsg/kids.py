"""Cute kids' artwork: outer space, dinosaurs and under the sea.
Characters are built from soft rounded shapes with big eyes, blush and simple shading."""
import math

from .core import Doc, Shape, polygon, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, smooth_area
from .params import S, count, blocked, get

TOL = 2.0

STYLES = {
    "space": "Cute outer space",
    "dinos": "Cute dinosaurs",
    "ocean": "Under the sea",
}

INK = "#2B2D42"
KID_COLORS = ["#FF6B6B", "#FFB347", "#FFD93D", "#6BCB77", "#4D96FF", "#9B72CF", "#FF8FB1", "#4ECDC4", "#F78C6B", "#A0E7E5"]


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["kids", "children", "cute", "cartoon", "nursery", "baby"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 8, "ss_categories": ["Backgrounds/Textures", "Animals/Wildlife"]}


def _kid_palette(rng, pal, bg, n=5):
    """Cheerful colors: the palette's colorful entries, topped up with classic kids' colors."""
    import colorsys
    from .core import hex_to_rgb

    def sat(c):
        r, g, b = hex_to_rgb(c)
        return colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[1]
    cols = [c for c in pal.colors if sat(c) > 0.3 and contrast(c, bg) > 1.3]
    extra = [c for c in KID_COLORS if contrast(c, bg) > 1.3 and c not in cols]
    rng.shuffle(extra)
    return (cols + extra)[:max(n, len(cols))]


def _spread(rng, W, H, n, gap, box=(0.06, 0.06, 0.94, 0.94)):
    pts = []
    for _ in range(n * 80):
        x, y = rng.uniform(box[0], box[2]) * W, rng.uniform(box[1], box[3]) * H
        if blocked(x, y, W, H, gap * 0.4) or any(math.hypot(x - a, y - b) < gap for a, b in pts):
            continue
        pts.append((x, y))
        if len(pts) >= n:
            break
    return pts


def _sticker(doc, layer, draw, width, col=INK):
    """Draw a character, then put one clean outline around its whole silhouette (behind it)."""
    from .core import Doc as _Doc
    from .outline import _fill_polys, _stroke_polys, _union, _to_path, SC
    tmp = _Doc(doc.width, doc.height, None)
    draw(tmp)
    shapes = [s for _, ss in tmp.layers for s in ss]
    try:
        import pyclipper as pc
        polys = []
        for sh in shapes:
            if sh.fill:
                polys += _fill_polys(sh.path, TOL)
            if sh.stroke and sh.width > 0:
                polys += _stroke_polys(sh, TOL)
        u = _union(polys)
        co = pc.PyclipperOffset(arc_tolerance=TOL * SC * 0.25)
        co.AddPaths(u, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        ring = co.Execute(width * SC)
        if ring:
            doc.add(layer, Shape(_to_path(ring), fill=col, evenodd=True))
    except Exception:
        pass
    for sh in shapes:
        doc.add(layer, sh)


def _eye(doc, layer, x, y, r, look=(0.15, 0.1)):
    doc.add(layer, Shape(circle(x, y, r), fill="#FFFFFF"))
    doc.add(layer, Shape(circle(x + r * look[0], y + r * look[1], r * 0.62), fill=INK))
    doc.add(layer, Shape(circle(x + r * (look[0] + 0.2), y + r * (look[1] - 0.22), r * 0.22), fill="#FFFFFF"))


def _smile(doc, layer, x, y, w, lw):
    doc.add(layer, Shape(smooth_open([(x - w / 2, y), (x, y + w * 0.35), (x + w / 2, y)]), stroke=INK, width=lw, cap="round"))


def _blush(doc, layer, x, y, r, base):
    doc.add(layer, Shape(ellipse(x, y, r, r * 0.6), fill=mix(base, "#FF7A9C", 0.55)))


def _round_star(x, y, r, rot=0.0):
    pts = []
    for k in range(10):
        a = rot - math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.5
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return smooth_closed(pts, tension=0.35)


def _sparkle(x, y, r):
    pts = []
    for k in range(8):
        a = k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.22
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return smooth_closed(pts, tension=0.3)


def _cloud(doc, x, y, s, col, layer="Sky"):
    for dx, dy, r in ((-0.6, 0.1, 0.38), (0, -0.1, 0.55), (0.6, 0.1, 0.4), (0.25, 0.2, 0.35), (-0.25, 0.2, 0.35)):
        doc.add(layer, Shape(circle(x + dx * s, y + dy * s, r * s), fill=col))


# ------------------------------------------------------------------ space
def _rocket(doc, x, y, s, body, nose, win, flame, a):
    ca, sa = math.cos(a), math.sin(a)
    T = lambda pts: [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]
    L = "Rockets"
    doc.add(L, Shape(smooth_closed(T([(0, 0.95), (0.3, 1.15), (0.16, 1.6), (0, 2.0), (-0.16, 1.6), (-0.3, 1.15)])), fill=flame))
    doc.add(L, Shape(smooth_closed(T([(0, 1.0), (0.15, 1.15), (0.07, 1.45), (0, 1.62), (-0.07, 1.45), (-0.15, 1.15)])), fill="#FFE66D"))
    for sx in (-1, 1):
        doc.add(L, Shape(smooth_closed(T([(sx * 0.32, 0.25), (sx * 0.75, 0.75), (sx * 0.78, 1.1), (sx * 0.5, 1.0), (sx * 0.3, 0.9)]),
                                       tension=0.6), fill=nose))
    doc.add(L, Shape(smooth_closed(T([(0, -1.25), (0.32, -0.8), (0.45, 0.0), (0.38, 0.95), (-0.38, 0.95), (-0.45, 0.0), (-0.32, -0.8)])),
                     fill=body))
    doc.add(L, Shape(smooth_closed(T([(0.2, -0.75), (0.4, 0.0), (0.33, 0.9), (0.15, 0.92), (0.22, 0.0)])), fill=shade(body, -0.12)))
    doc.add(L, Shape(smooth_closed(T([(0, -1.25), (0.3, -0.82), (0, -0.72), (-0.3, -0.82)]), tension=0.7), fill=nose))
    doc.add(L, Shape(polygon(T([(-0.39, 0.55), (0.39, 0.55), (0.37, 0.72), (-0.37, 0.72)])), fill=nose))
    cx, cy = T([(0, -0.18)])[0]
    doc.add(L, Shape(circle(cx, cy, s * 0.24), fill=shade(body, -0.25)))
    doc.add(L, Shape(circle(cx, cy, s * 0.17), fill=win))
    doc.add(L, Shape(circle(cx - s * 0.05, cy - s * 0.05, s * 0.05), fill="#FFFFFF"))


def _planet(doc, rng, x, y, r, col, ring, face):
    L = "Planets"
    if ring:
        t = rng.uniform(-0.35, 0.35)
        pts = lambda a0, a1: [(x + r * 1.7 * math.cos(q) * math.cos(t) - r * 0.4 * math.sin(q) * math.sin(t),
                               y + r * 1.7 * math.cos(q) * math.sin(t) + r * 0.4 * math.sin(q) * math.cos(t))
                              for q in [a0 + (a1 - a0) * k / 20 for k in range(21)]]
        doc.add(L, Shape(smooth_open(pts(math.pi, math.tau)), stroke=shade(ring, -0.1), width=r * 0.16, cap="round"))
    doc.add(L, Shape(circle(x, y, r), fill=col))
    shadow = [(x + r * math.cos(a), y + r * math.sin(a)) for a in [math.pi * (-0.3 + 0.08 * k) for k in range(14)]]
    shadow += [(x + r * 0.62 * math.cos(a) + r * 0.12, y + r * 0.8 * math.sin(a)) for a in [math.pi * (0.74 - 0.08 * k) for k in range(14)]]
    doc.add(L, Shape(smooth_closed(shadow, tension=0.5), fill=shade(col, -0.13)))
    if rng.random() < 0.5:
        for k in (-0.4, 0.32):
            doc.add(L, Shape(ellipse(x - r * 0.12, y + r * k, r * 0.55, r * 0.08), fill=shade(col, 0.15)))
    else:
        for _ in range(3):
            a, d = rng.uniform(0, math.tau), r * rng.uniform(0.25, 0.55)
            doc.add(L, Shape(circle(x + d * math.cos(a), y + d * math.sin(a), r * rng.uniform(0.1, 0.17)), fill=shade(col, -0.08)))
    if ring:
        doc.add(L, Shape(smooth_open(pts(0, math.pi)), stroke=ring, width=r * 0.16, cap="round"))
    if face:
        _eye(doc, L, x - r * 0.3, y - r * 0.08, r * 0.15)
        _eye(doc, L, x + r * 0.3, y - r * 0.08, r * 0.15)
        _smile(doc, L, x, y + r * 0.2, r * 0.3, r * 0.06)
        _blush(doc, L, x - r * 0.5, y + r * 0.18, r * 0.12, col)
        _blush(doc, L, x + r * 0.5, y + r * 0.18, r * 0.12, col)


def space(rng, W, H, pal):
    bg = rng.choice(["#1B1F4B", "#14183A", "#221A4A", "#0F2747", "#1E1340"])
    doc = Doc(W, H, bg)
    cols = _kid_palette(rng, pal, bg, 6)
    unit = S(min(W, H) * 0.07)
    for _ in range(rng.randint(2, 4)):     # soft nebula clouds
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Nebula", Shape(circle(x, y, min(W, H) * rng.uniform(0.25, 0.45)), fill=mix(bg, rng.choice(cols), 0.05)))
    for _ in range(count(140, 10, 2000)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H):
            continue
        k = rng.random()
        if k < 0.1:
            doc.add("Stars", Shape(_round_star(x, y, unit * rng.uniform(0.18, 0.3), rng.uniform(-0.3, 0.3)), fill="#FFD93D"))
        elif k < 0.25:
            doc.add("Stars", Shape(_sparkle(x, y, unit * rng.uniform(0.12, 0.22)), fill="#FFFFFF"))
        else:
            doc.add("Stars", Shape(circle(x, y, unit * rng.uniform(0.02, 0.05)), fill=mix("#FFFFFF", bg, rng.uniform(0, 0.5))))
    pts = _spread(rng, W, H, count(rng.randint(6, 9), 2, 50), unit * 3.6, (0.08, 0.1, 0.92, 0.9))
    faces = rng.random() < 0.6
    border = rng.choice(["#FFFFFF", "#FFFFFF", mix(bg, "#000000", 0.35)])
    kinds = ["rocket", "planet", "planet", "moon", "ufo", "comet", "rocket", "planet"]
    rng.shuffle(kinds)
    for i, (x, y) in enumerate(pts):
        k = kinds[i % len(kinds)]
        col = cols[i % len(cols)]
        if k == "rocket":
            s, ang, nose = unit * rng.uniform(1.0, 1.3), rng.uniform(-0.7, 0.7), cols[(i + 1) % len(cols)]
            _sticker(doc, "Rockets", lambda d, x=x, y=y, s=s, ang=ang, nose=nose: _rocket(d, x, y, s, "#F4F4F8", nose, "#A0E7E5", "#FF8C42", ang),
                     unit * 0.06, border)
        elif k == "planet":
            r, ring, face = unit * rng.uniform(0.9, 1.5), cols[(i + 2) % len(cols)] if rng.random() < 0.6 else None, faces and rng.random() < 0.6
            st = rng.getstate()
            _sticker(doc, "Planets", lambda d, x=x, y=y, r=r, col=col, ring=ring, face=face: (rng.setstate(st), _planet(d, rng, x, y, r, col, ring, face)),
                     unit * 0.06, border)
        elif k == "moon":
            r = unit * rng.uniform(0.9, 1.2)
            doc.add("Moon", Shape(circle(x, y, r), fill="#FFE9A8"))
            for _ in range(3):
                a, d = rng.uniform(0, math.tau), r * rng.uniform(0.3, 0.6)
                doc.add("Moon", Shape(circle(x + d * math.cos(a), y + d * math.sin(a), r * 0.13), fill="#F2D57E"))
            if faces:
                for sx in (-1, 1):
                    doc.add("Moon", Shape(smooth_open([(x + sx * r * 0.32 - r * 0.12, y - r * 0.05), (x + sx * r * 0.32, y - r * 0.15),
                                                       (x + sx * r * 0.32 + r * 0.12, y - r * 0.05)]), stroke=INK, width=r * 0.07, cap="round"))
                _smile(doc, "Moon", x, y + r * 0.2, r * 0.32, r * 0.07)
                _blush(doc, "Moon", x - r * 0.55, y + r * 0.15, r * 0.13, "#FFE9A8")
                _blush(doc, "Moon", x + r * 0.55, y + r * 0.15, r * 0.13, "#FFE9A8")
        elif k == "ufo":
            s = unit * rng.uniform(1.0, 1.2)
            doc.add("UFO", Shape(polygon([(x - s * 0.25, y + s * 0.2), (x + s * 0.25, y + s * 0.2), (x + s * 0.7, y + s * 1.4),
                                          (x - s * 0.7, y + s * 1.4)]), fill=mix("#FFF6B0", bg, 0.7)))
            doc.add("UFO", Shape(ellipse(x, y - s * 0.12, s * 0.48, s * 0.45), fill="#A0E7E5"))
            doc.add("UFO", Shape(ellipse(x - s * 0.15, y - s * 0.3, s * 0.1, s * 0.07), fill="#FFFFFF"))
            doc.add("UFO", Shape(ellipse(x, y + s * 0.12, s * 1.0, s * 0.3), fill=col))
            doc.add("UFO", Shape(ellipse(x, y + s * 0.02, s * 0.8, s * 0.12), fill=shade(col, 0.2)))
            for k2 in (-0.6, -0.2, 0.2, 0.6):
                doc.add("UFO", Shape(circle(x + s * k2, y + s * 0.18, s * 0.07), fill="#FFD93D"))
        else:   # comet
            s = unit * 1.1
            a = rng.uniform(0.3, 0.8)
            for wdt, t in ((0.5, 0.55), (0.3, 0.25)):
                tip = (x - math.cos(a) * s * 2.4, y - math.sin(a) * s * 2.4)
                doc.add("Comet", Shape(polygon([(x + math.sin(a) * s * wdt, y - math.cos(a) * s * wdt), tip,
                                                (x - math.sin(a) * s * wdt, y + math.cos(a) * s * wdt)]), fill=mix("#FFFFFF", bg, t)))
            doc.add("Comet", Shape(_round_star(x, y, s * 0.55, a), fill="#FFD93D"))
    return doc, _info("space", "Cute Outer Space With Rockets and Planets", ["outer space", "rocket", "planets", "stars", "ufo"],
                      ["cosmos", "galaxy", "astronomy", "universe", "adventure", "kids room", "boys"], cols[:3], bg)


# ------------------------------------------------------------------ dinosaurs
def _tail(x, y, s, f, base_top, base_bot, tip):
    """Tapered tail from the body to the tip."""
    (bx, by1), (_, by2), (tx, ty) = base_top, base_bot, tip
    tx = bx + (tx - bx) * 0.82                     # a little shorter
    ty = ty - 0.12                                  # and curling up at the tip
    pts = [(bx, by1), ((bx + tx) / 2, (by1 + ty) / 2 - 0.02), (tx, ty), (tx + 0.04, ty + 0.05),
           ((bx + tx) / 2 + 0.05, (by2 + ty) / 2 + 0.1), (bx, by2)]
    return smooth_closed([(x + f * px * s, y + py * s) for px, py in pts], tension=0.7)


def _legs(doc, x, y, s, f, xs, top, w, col):
    for lx in xs:
        doc.add("Dinos", Shape(rounded_rect(x + f * lx * s - w * s / 2, y + top * s, w * s, -top * s, w * s * 0.45), fill=col))
        doc.add("Dinos", Shape(rounded_rect(x + f * lx * s - w * s / 2, y - w * s * 0.25, w * s, w * s * 0.25, w * s * 0.12),
                               fill=shade(col, 0.25)))


def _dino(doc, rng, kind, x, y, s, body, accent, flip):
    """x, y = feet on the ground; s = size. Faces right unless flipped."""
    f = -1 if flip else 1
    P = lambda px, py: (x + f * px * s, y + py * s)
    dark, belly = shade(body, -0.16), mix(body, "#FFFFFF", 0.5)
    L = "Dinos"
    if kind == "longneck":
        _legs(doc, x, y, s, f, (-0.32, 0.22), -0.42, 0.2, dark)
        doc.add(L, Shape(_tail(x, y, s, f, (-0.4, -0.62), (-0.35, -0.32), (-1.25, -0.28)), fill=body))
        doc.add(L, Shape(smooth_open([P(0.3, -0.55), P(0.5, -0.95), P(0.62, -1.3)]), stroke=body, width=0.24 * s, cap="round"))
        doc.add(L, Shape(ellipse(*P(0, -0.5), 0.58 * s, 0.34 * s), fill=body))
        doc.add(L, Shape(ellipse(*P(0.05, -0.33), 0.42 * s, 0.14 * s), fill=belly))
        _legs(doc, x, y, s, f, (-0.18, 0.36), -0.4, 0.2, body)
        doc.add(L, Shape(ellipse(*P(0.74, -1.36), 0.24 * s, 0.17 * s), fill=body))
        eye, er = P(0.76, -1.4), 0.075
    elif kind == "rex":
        doc.add(L, Shape(_tail(x, y, s, f, (-0.35, -0.95), (-0.3, -0.55), (-1.25, -0.42)), fill=body))
        for k in range(4):   # back spikes
            px, py = -0.5 + k * 0.15, -1.08 + k * 0.03
            doc.add(L, Shape(smooth_closed([P(px - 0.07, py + 0.08), P(px, py - 0.12), P(px + 0.07, py + 0.08)], tension=0.5), fill=accent))
        doc.add(L, Shape(rounded_rect(min(P(-0.28, 0)[0], P(-0.1, 0)[0]), y - 0.5 * s, 0.18 * s, 0.5 * s, 0.08 * s), fill=dark))
        doc.add(L, Shape(ellipse(*P(-0.02, -0.78), 0.45 * s, 0.4 * s, -0.35 * f), fill=body))
        doc.add(L, Shape(ellipse(*P(0.1, -0.68), 0.25 * s, 0.24 * s, -0.35 * f), fill=belly))
        doc.add(L, Shape(ellipse(*P(-0.06, -0.45), 0.2 * s, 0.25 * s), fill=dark))
        doc.add(L, Shape(rounded_rect(min(P(0.0, 0)[0], P(0.18, 0)[0]), y - 0.48 * s, 0.18 * s, 0.48 * s, 0.08 * s), fill=body))
        doc.add(L, Shape(smooth_open([P(0.3, -0.78), P(0.42, -0.72), P(0.45, -0.62)]), stroke=dark, width=0.07 * s, cap="round"))
        doc.add(L, Shape(smooth_closed([P(0.12, -1.18), P(0.35, -1.42), P(0.78, -1.38), P(0.86, -1.2), P(0.7, -1.02), P(0.3, -0.98)],
                                       tension=0.8), fill=body))
        _smile(doc, L, *P(0.64, -1.13), 0.2 * s, 0.025 * s)
        eye, er = P(0.5, -1.27), 0.085
    elif kind == "stego":
        _legs(doc, x, y, s, f, (-0.35, 0.2), -0.42, 0.21, dark)
        for k in range(5):
            a = math.pi * (1.15 + 0.17 * k)
            px, py = 0.59 * math.cos(a), -0.5 + 0.4 * math.sin(a)
            h = 0.24 + 0.05 * (2 - abs(k - 2))
            doc.add(L, Shape(smooth_closed([P(px - 0.1, py + 0.06), P(px + 0.02, py - h), P(px + 0.1, py + 0.06)], tension=0.6), fill=accent))
        doc.add(L, Shape(_tail(x, y, s, f, (-0.45, -0.58), (-0.4, -0.3), (-1.2, -0.38)), fill=body))
        for k in range(2):
            doc.add(L, Shape(polygon([P(-1.0 + k * 0.14, -0.42), P(-1.08 + k * 0.14, -0.62), P(-0.94 + k * 0.14, -0.43)]), fill=accent))
        doc.add(L, Shape(ellipse(*P(0, -0.5), 0.62 * s, 0.4 * s), fill=body))
        doc.add(L, Shape(ellipse(*P(0.05, -0.3), 0.45 * s, 0.13 * s), fill=belly))
        _legs(doc, x, y, s, f, (-0.2, 0.36), -0.4, 0.21, body)
        doc.add(L, Shape(ellipse(*P(0.72, -0.4), 0.22 * s, 0.16 * s), fill=body))
        eye, er = P(0.76, -0.45), 0.07
    else:   # triceratops
        _legs(doc, x, y, s, f, (-0.33, 0.2), -0.4, 0.21, dark)
        doc.add(L, Shape(_tail(x, y, s, f, (-0.42, -0.6), (-0.38, -0.32), (-1.15, -0.32)), fill=body))
        doc.add(L, Shape(ellipse(*P(-0.02, -0.48), 0.58 * s, 0.36 * s), fill=body))
        doc.add(L, Shape(ellipse(*P(0.02, -0.3), 0.42 * s, 0.12 * s), fill=belly))
        _legs(doc, x, y, s, f, (-0.18, 0.35), -0.38, 0.21, body)
        fx, fy = P(0.52, -0.66)
        doc.add(L, Shape(circle(fx, fy, 0.32 * s), fill=accent))
        for k in range(7):
            a = math.pi * (0.85 + 0.2 * k)
            doc.add(L, Shape(circle(fx + math.cos(a) * 0.3 * s * f, fy + math.sin(a) * 0.3 * s, 0.05 * s), fill=shade(accent, 0.25)))
        for hx, hy, L2 in ((0.62, -0.68, 0.32), (0.8, -0.66, 0.3)):
            doc.add(L, Shape(smooth_closed([P(hx - 0.05, hy), P(hx + 0.22, hy - L2), P(hx + 0.06, hy + 0.01)], tension=0.5), fill="#FFF3D6"))
        doc.add(L, Shape(ellipse(*P(0.72, -0.48), 0.27 * s, 0.2 * s), fill=body))
        doc.add(L, Shape(smooth_closed([P(0.92, -0.52), P(1.02, -0.66), P(0.98, -0.5)], tension=0.5), fill="#FFF3D6"))
        eye, er = P(0.72, -0.53), 0.07
    spots = []
    for _ in range(30):   # spots on the back, never overlapping
        if len(spots) >= 4:
            break
        if kind == "rex":
            px, py = rng.uniform(-0.25, 0.05), rng.uniform(-1.0, -0.85)
        else:
            px, py = rng.uniform(-0.38, 0.22), rng.uniform(-0.72, -0.58)
        r = rng.uniform(0.035, 0.055)
        if any(math.hypot(px - qx, py - qy) < r + qr + 0.03 for qx, qy, qr in spots):
            continue
        spots.append((px, py, r))
        doc.add(L, Shape(circle(*P(px, py), s * r), fill=shade(body, 0.18)))
    _eye(doc, L, eye[0], eye[1], er * s, (0.15 * f, 0.05))
    _blush(doc, L, eye[0] + f * er * s * 0.4, eye[1] + er * s * 1.6, er * s * 0.7, body)
    if kind != "rex":
        _smile(doc, L, eye[0] + f * er * s * 1.6, eye[1] + er * s * 1.4, er * s * 1.6, s * 0.022)


def _frond(tx, ty, L, a, droop):
    """A drooping palm frond: curved midline with a leaf blade that tapers to the tip."""
    mid = []
    for i in range(13):
        t = i / 12
        mid.append((tx + math.cos(a) * L * t, ty + math.sin(a) * L * t + droop * L * t * t))
    left, right = [], []
    for i, (px, py) in enumerate(mid):
        t = i / 12
        qx, qy = mid[min(12, i + 1)] if i < 12 else mid[11]
        dx, dy = (qx - px, qy - py) if i < 12 else (px - qx, py - qy)
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        w = L * 0.16 * math.sin(math.pi * min(1.0, t * 1.15 + 0.05)) * (1 - t * 0.35)
        left.append((px + nx * w, py + ny * w))
        right.append((px - nx * w * 0.8, py - ny * w * 0.8))
    return smooth_closed(left + right[::-1], tension=0.6), mid


def _palm(doc, rng, x, gy, h, lean):
    trunk = [(x, gy + 4), (x + lean * 0.4, gy - h * 0.5), (x + lean, gy - h)]
    doc.add("Scenery", Shape(smooth_open(trunk), stroke="#A0703D", width=h * 0.065, cap="round"))
    for k in range(5):   # trunk rings
        t = 0.15 + k * 0.17
        px, py = x + lean * (0.4 * t * 2 if t < 0.5 else 0.4 + (t - 0.5) * 1.2), gy - h * t
        doc.add("Scenery", Shape(smooth_open([(px - h * 0.03, py), (px, py + h * 0.012), (px + h * 0.03, py)]), stroke="#8A5D31",
                                 width=h * 0.01, cap="round"))
    tx, ty = x + lean, gy - h
    greens = ["#3E9E46", "#4CAF50", "#5DBB63", "#2E8B3A"]
    angles = [math.pi + 0.15, math.pi + 0.55, math.pi + 1.2, math.pi * 2 - 1.2, math.pi * 2 - 0.55, -0.15, math.pi * 1.5]
    for k, ang in enumerate(angles):
        L = h * rng.uniform(0.42, 0.55) * (0.75 if k == 6 else 1)
        shp, mid = _frond(tx, ty, L, ang + rng.uniform(-0.08, 0.08), rng.uniform(0.35, 0.6) if k != 6 else 0.15)
        col = greens[k % len(greens)]
        doc.add("Scenery", Shape(shp, fill=col))
        doc.add("Scenery", Shape(smooth_open(mid[:11]), stroke=shade(col, -0.2), width=h * 0.006, cap="round"))
    for k in range(3):
        doc.add("Scenery", Shape(circle(tx + (k - 1) * h * 0.035, ty + h * 0.03, h * 0.032), fill="#7B4A24"))



def dinos(rng, W, H, pal):
    sky = rng.choice(["#CFF1FF", "#FFF3D6", "#E8F7E4", "#FFE8EF", "#EAF4FF"])
    doc = Doc(W, H, sky)
    cols = _kid_palette(rng, pal, sky, 6)
    scene = rng.random() < 0.6 and get().copy_space not in ("bottom",)
    if scene:
        gy = H * 0.78
        sun = (W * rng.choice([0.12, 0.88]), H * 0.18)
        if not blocked(*sun, W, H):
            doc.add("Sky", Shape(circle(*sun, H * 0.09), fill="#FFD93D"))
        for _ in range(rng.randint(2, 4)):
            cx, cy = rng.uniform(0.1, 0.9) * W, rng.uniform(0.08, 0.3) * H
            if not blocked(cx, cy, W, H):
                _cloud(doc, cx, cy, H * rng.uniform(0.05, 0.08), "#FFFFFF")
        hill = rng.choice(["#9ED89F", "#B9E4A8", "#A8D5BA"])
        doc.add("Hills", Shape(smooth_closed([(-W * 0.1, gy), (W * 0.2, gy - H * 0.12), (W * 0.45, gy - H * 0.02), (W * 0.75, gy - H * 0.15),
                                              (W * 1.1, gy - H * 0.03), (W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], tension=0.5),
                               fill=mix(hill, sky, 0.35)))
        if rng.random() < 0.7:
            vx = W * rng.uniform(0.15, 0.85)
            if not blocked(vx, gy - H * 0.2, W, H):
                vh = H * 0.36
                doc.add("Scenery", Shape(smooth_closed([(vx - W * 0.17, gy + 5), (vx - W * 0.035, gy - vh), (vx + W * 0.035, gy - vh),
                                                        (vx + W * 0.17, gy + 5)], tension=0.2), fill="#B08A72"))
                doc.add("Scenery", Shape(smooth_closed([(vx - W * 0.036, gy - vh), (vx + W * 0.036, gy - vh), (vx + W * 0.022, gy - vh * 0.8),
                                                        (vx + W * 0.01, gy - vh * 0.88), (vx - W * 0.004, gy - vh * 0.7),
                                                        (vx - W * 0.018, gy - vh * 0.86)], tension=0.6), fill="#FF7043"))
                for k in range(3):
                    _cloud(doc, vx + W * 0.02 * k, gy - vh * (1.1 + 0.13 * k), H * (0.025 + 0.01 * k), mix(sky, "#9E9E9E", 0.3), "Scenery")
        for _ in range(rng.randint(1, 3)):
            px = W * rng.uniform(0.04, 0.96)
            if not blocked(px, gy - H * 0.2, W, H):
                _palm(doc, rng, px, gy + H * 0.02, H * rng.uniform(0.32, 0.42), W * rng.uniform(-0.03, 0.03))
        doc.add("Ground", Shape(smooth_closed([(-W * 0.1, gy), (W * 0.3, gy - H * 0.025), (W * 0.65, gy + H * 0.015), (W * 1.1, gy - H * 0.02),
                                               (W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], tension=0.4), fill=hill))
        for _ in range(count(25, 0, 200)):   # flowers and pebbles on the grass
            x, y = rng.uniform(0, W), rng.uniform(gy + H * 0.04, H * 0.98)
            doc.add("Ground", Shape(circle(x, y, H * rng.uniform(0.004, 0.009)), fill=rng.choice(["#FFFFFF", "#FFD93D", shade(hill, -0.12)])))
        n = rng.randint(2, 3)
        unit = min(W, H) * 0.24 * S(1)
        xs = [W * (k + 0.5) / n + rng.uniform(-0.04, 0.04) * W for k in range(n)]
        spots = [(x, gy + H * 0.06) for x in xs if not blocked(x, gy - unit * 0.5, W, H)]
        size = lambda: unit * rng.uniform(0.85, 1.05)
    else:
        unit = min(W, H) * 0.14 * S(1)
        spots = _spread(rng, W, H, count(rng.randint(5, 8), 2, 40), unit * 2.5, (0.1, 0.18, 0.9, 0.95))
        size = lambda: unit * rng.uniform(0.95, 1.2)
        for _ in range(count(45, 0, 400)):   # leaves, footprints and dots between the dinos
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if blocked(x, y, W, H) or any(math.hypot(x - a, y - (b - unit * 0.5)) < unit * 1.3 for a, b in spots):
                continue
            k = rng.random()
            col = mix(rng.choice(cols), sky, 0.3)
            if k < 0.35:
                doc.add("Fill", Shape(ellipse(x, y, unit * 0.12, unit * 0.05, rng.uniform(0, math.pi)), fill=mix("#6BCB77", sky, 0.2)))
            elif k < 0.55:
                doc.add("Fill", Shape(ellipse(x, y, unit * 0.06, unit * 0.075), fill=col))
                for t in (-1, 0, 1):
                    doc.add("Fill", Shape(circle(x + t * unit * 0.055, y - unit * 0.1, unit * 0.022), fill=col))
            else:
                doc.add("Fill", Shape(circle(x, y, unit * rng.uniform(0.02, 0.04)), fill=col))
    kinds = ["longneck", "rex", "stego", "trike"]
    rng.shuffle(kinds)
    for i, (x, y) in enumerate(spots):
        s, kind, flip = size(), kinds[i % len(kinds)], rng.random() < 0.4
        st = rng.getstate()
        _sticker(doc, "Dinos", lambda d, x=x, y=y, s=s, kind=kind, flip=flip, i=i: (rng.setstate(st), _dino(d, rng, kind, x, y, s, cols[i % len(cols)],
                                                                                                   cols[(i + 2) % len(cols)], flip)), s * 0.03)
    return doc, _info("dinos", "Cute Cartoon Dinosaurs", ["dinosaurs", "t rex", "stegosaurus", "triceratops", "brontosaurus"],
                      ["jurassic", "prehistoric", "dino party", "boys", "birthday", "kids room"], cols[:3], sky)


# ------------------------------------------------------------------ ocean
def _fish(doc, rng, x, y, s, col, fin, flip):
    f = -1 if flip else 1
    P = lambda px, py: (x + f * px * s, y + py * s)
    L = "Fish"
    doc.add(L, Shape(smooth_closed([P(-0.7, 0), P(-1.15, -0.45), P(-1.05, 0), P(-1.15, 0.45)], tension=0.5), fill=fin))
    doc.add(L, Shape(smooth_closed([P(-0.1, -0.45), P(0.15, -0.72), P(0.35, -0.42)], tension=0.6), fill=fin))
    doc.add(L, Shape(ellipse(x, y, s * 0.85, s * 0.55), fill=col))
    if rng.random() < 0.6:   # stripes
        stripe = "#FFFFFF" if rng.random() < 0.5 else shade(col, 0.3)
        for k in (-0.25, 0.12):
            doc.add(L, Shape(ellipse(*P(k, 0), s * 0.07, s * 0.5 * math.sqrt(max(0.0, 1 - (k / 0.85) ** 2)) * 0.95), fill=stripe))
    doc.add(L, Shape(ellipse(*P(0.1, 0.22), s * 0.45, s * 0.18), fill=shade(col, 0.15)))
    doc.add(L, Shape(smooth_closed([P(0.05, 0.12), P(-0.12, 0.3), P(0.08, 0.26)], tension=0.6), fill=shade(col, -0.12)))
    _eye(doc, L, *P(0.45, -0.12), s * 0.16, (0.15 * f, 0))
    _smile(doc, L, *P(0.68, 0.12), s * 0.14, s * 0.035)


def _whale(doc, x, y, s, col, flip):
    f = -1 if flip else 1
    P = lambda px, py: (x + f * px * s, y + py * s)
    doc.add("Whale", Shape(smooth_closed([P(-1.0, -0.35), P(-1.35, -0.7), P(-1.1, -0.28), P(-1.35, 0.05), P(-0.8, -0.1)], tension=0.5), fill=col))
    doc.add("Whale", Shape(smooth_closed([P(-0.9, -0.15), P(-0.4, -0.55), P(0.4, -0.6), P(0.95, -0.2), P(0.9, 0.3), P(0.2, 0.45), P(-0.6, 0.25)],
                                         tension=0.8), fill=col))
    doc.add("Whale", Shape(smooth_closed([P(0.95, 0.05), P(0.6, 0.38), P(-0.2, 0.42), P(0.2, 0.2)], tension=0.8), fill=mix(col, "#FFFFFF", 0.55)))
    _eye(doc, "Whale", *P(0.5, -0.12), s * 0.11, (0.1 * f, 0))
    _blush(doc, "Whale", *P(0.42, 0.08), s * 0.09, col)
    doc.add("Whale", Shape(smooth_open([P(0.3, -0.62), P(0.3, -0.85)]), stroke="#E3F6FF", width=s * 0.07, cap="round"))
    for k in (-0.25, 0, 0.25):    # water spout
        doc.add("Whale", Shape(circle(*P(0.3 + k, -0.95 - abs(k) * 0.4), s * 0.07), fill="#E3F6FF"))


def _octopus(doc, x, y, s, col):
    for k in range(6):
        bx = x + (k - 2.5) * s * 0.22
        pts = [(bx, y)] + [(bx + math.sin(t * 1.8 + k) * s * 0.14, y + t * s * 0.26) for t in (1, 2, 3)]
        doc.add("Octopus", Shape(smooth_open(pts), stroke=col, width=s * 0.16, cap="round"))
    doc.add("Octopus", Shape(ellipse(x, y - s * 0.3, s * 0.62, s * 0.58), fill=col))
    doc.add("Octopus", Shape(ellipse(x - s * 0.2, y - s * 0.6, s * 0.12, s * 0.08), fill=mix(col, "#FFFFFF", 0.4)))
    _eye(doc, "Octopus", x - s * 0.22, y - s * 0.3, s * 0.13)
    _eye(doc, "Octopus", x + s * 0.22, y - s * 0.3, s * 0.13)
    _smile(doc, "Octopus", x, y - s * 0.1, s * 0.2, s * 0.04)
    _blush(doc, "Octopus", x - s * 0.4, y - s * 0.12, s * 0.09, col)
    _blush(doc, "Octopus", x + s * 0.4, y - s * 0.12, s * 0.09, col)


def _crab(doc, x, y, s, col):
    for sx in (-1, 1):
        for k in range(3):
            doc.add("Crab", Shape(smooth_open([(x + sx * s * 0.3, y + s * 0.05 * k), (x + sx * s * 0.6, y - s * 0.05 + s * 0.12 * k),
                                               (x + sx * s * 0.7, y + s * 0.2 + s * 0.08 * k)]), stroke=col, width=s * 0.07, cap="round"))
        doc.add("Crab", Shape(smooth_open([(x + sx * s * 0.3, y - s * 0.1), (x + sx * s * 0.55, y - s * 0.4)]), stroke=col, width=s * 0.08, cap="round"))
        doc.add("Crab", Shape(circle(x + sx * s * 0.6, y - s * 0.5, s * 0.16), fill=col))
        doc.add("Crab", Shape(polygon([(x + sx * s * 0.6, y - s * 0.5), (x + sx * s * 0.72, y - s * 0.68), (x + sx * s * 0.5, y - s * 0.66)]),
                              fill=shade(col, 0.35)))
    doc.add("Crab", Shape(ellipse(x, y, s * 0.42, s * 0.28), fill=col))
    for sx in (-1, 1):
        doc.add("Crab", Shape(polygon([(x + sx * s * 0.12, y - s * 0.2), (x + sx * s * 0.14, y - s * 0.4)], closed=False),
                              stroke=col, width=s * 0.05, cap="round"))
        _eye(doc, "Crab", x + sx * s * 0.14, y - s * 0.42, s * 0.08)
    _smile(doc, "Crab", x, y + s * 0.02, s * 0.16, s * 0.035)


def ocean(rng, W, H, pal):
    top = rng.choice(["#9BE3F5", "#A7E8F2", "#8FD8EE", "#B4ECF7"])
    deep = rng.choice(["#2A7FB8", "#1F6FA3", "#2B8CBE"])
    doc = Doc(W, H, top)
    for k in range(1, 6):
        y = H * (k / 6)
        pts = [(x, y + math.sin(x / W * math.tau * 1.5 + k) * H * 0.012) for x in [W * i / 24 for i in range(25)]]
        doc.add("Water", Shape(smooth_area(pts, [(W, H), (0, H)]), fill=mix(top, deep, 0.13 * k)))
    for _ in range(rng.randint(3, 5)):     # light rays
        x = rng.uniform(0, W)
        w = W * rng.uniform(0.03, 0.06)
        doc.add("Rays", Shape(polygon([(x, 0), (x + w, 0), (x + w * 3 - W * 0.05, H * 0.95), (x - W * 0.05, H * 0.95)]),
                              fill=mix(mix(top, deep, 0.3), "#FFFFFF", 0.16)))
    cols = _kid_palette(rng, pal, deep, 7)
    unit = S(min(W, H) * 0.075)
    doc.add("Sand", Shape(smooth_closed([(-W * 0.1, H * 0.88), (W * 0.35, H * 0.84), (W * 0.7, H * 0.9), (W * 1.1, H * 0.86),
                                         (W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], tension=0.4), fill="#F6DFA8"))
    for _ in range(count(rng.randint(6, 10), 0, 60)):   # seaweed and coral
        x = rng.uniform(0, W)
        if blocked(x, H * 0.8, W, H):
            continue
        if rng.random() < 0.6:
            h = H * rng.uniform(0.15, 0.32)
            pts = [(x + math.sin(t * 2 + x) * unit * 0.3, H * 0.9 - h * t / 4) for t in range(5)]
            doc.add("Seaweed", Shape(smooth_open(pts), stroke=rng.choice(["#3DBE7A", "#2FA56A", "#57C785"]), width=unit * 0.3, cap="round"))
        else:
            col = rng.choice(["#FF7F7F", "#FF9F68", "#F78FB3", "#C77DFF"])
            h = H * rng.uniform(0.1, 0.18)
            for k in range(4):
                a = -math.pi / 2 + (k - 1.5) * 0.4
                tip = (x + math.cos(a) * h, H * 0.9 + math.sin(a) * h)
                mid = (x + math.cos(a) * h * 0.5 + unit * 0.1, H * 0.9 + math.sin(a) * h * 0.5)
                doc.add("Coral", Shape(smooth_open([(x, H * 0.9), mid, tip]), stroke=col, width=unit * 0.22, cap="round"))
    pts = _spread(rng, W, H, count(rng.randint(7, 11), 2, 80), unit * 2.8, (0.06, 0.08, 0.94, 0.78))
    big = rng.random() < 0.5
    for i, (x, y) in enumerate(pts):
        col = cols[i % len(cols)]
        if big and i == 0:
            wc, fl = rng.choice(["#6C8EBF", "#7FA7D9", "#8E7CC3"]), rng.random() < 0.5
            _sticker(doc, "Whale", lambda d, x=x, y=y: _whale(d, x, y, unit * 2.0, wc, fl), unit * 0.06)
        elif i % 5 == 3:
            _sticker(doc, "Octopus", lambda d, x=x, y=y, col=col: _octopus(d, x, y, unit * 1.3, col), unit * 0.06)
        else:
            s, fl, st = unit * rng.uniform(0.8, 1.2), rng.random() < 0.5, rng.getstate()
            _sticker(doc, "Fish", lambda d, x=x, y=y, s=s, col=col, fl=fl, i=i: (rng.setstate(st), _fish(d, rng, x, y, s, col, cols[(i + 3) % len(cols)], fl)),
                     unit * 0.06)
    crabs = []
    for _ in range(rng.randint(1, 2)):
        x = rng.uniform(0.1, 0.9) * W
        if not blocked(x, H * 0.92, W, H) and all(abs(x - c) > unit * 2.5 for c in crabs):
            crabs.append(x)
            _sticker(doc, "Crab", lambda d, x=x: _crab(d, x, H * 0.93, unit * 1.1, "#FF6B6B"), unit * 0.06)
    for _ in range(count(5, 0, 40)):
        x = rng.uniform(0.05, 0.95) * W
        if not blocked(x, H * 0.94, W, H) and all(abs(x - c) > unit * 1.3 for c in crabs):
            doc.add("Starfish", Shape(_round_star(x, H * rng.uniform(0.92, 0.97), unit * 0.4, rng.uniform(-0.4, 0.4)),
                                      fill=rng.choice(["#FFB347", "#FF8FB1", "#FFD93D"])))
    for _ in range(count(35, 0, 400)):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.8)
        if blocked(x, y, W, H) or any(math.hypot(x - a, y - b) < unit * 1.4 for a, b in pts):
            continue
        r = unit * rng.uniform(0.06, 0.16)
        doc.add("Bubbles", Shape(circle(x, y, r), fill=mix(top, "#FFFFFF", 0.35), stroke="#FFFFFF", width=r * 0.18))
        doc.add("Bubbles", Shape(circle(x - r * 0.35, y - r * 0.35, r * 0.25), fill="#FFFFFF"))
    return doc, _info("ocean", "Cute Under the Sea Animals", ["under the sea", "fish", "octopus", "whale", "crab"],
                      ["ocean", "marine life", "aquarium", "underwater", "sea animals", "summer"], cols[:3], top)


GENERATORS = {"space": space, "dinos": dinos, "ocean": ocean}


from . import iso as _iso      # noqa: E402  (loads iso2 through iso, avoiding a circular import)
_i2 = _iso._i2
_flat_ocean = GENERATORS["ocean"]


def _ocean(rng, W, H, pal):
    """Mostly the flat cartoon sea (it suits kids best); the isometric reef cutaway sometimes."""
    if rng.random() < 0.25:
        return _i2.reef(rng, W, H, pal, "ocean")
    return _flat_ocean(rng, W, H, pal)


GENERATORS["ocean"] = _ocean


from . import iso as _iso3      # noqa: E402  isometric scenes for this category
STYLES["iso_playground"] = _iso3._i3.STYLES["iso_playground"]
GENERATORS["iso_playground"] = _iso3._i3.playground

from . import trend26 as _t26      # noqa: E402  hand-drawn doodles
STYLES.update(_t26.KIDS_STYLES)
GENERATORS.update(_t26.KIDS)
