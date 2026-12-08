"""Cute kids' artwork: outer space, dinosaurs and under the sea. Flat colors, friendly round shapes."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, star, smooth_closed, smooth_open, shade, mix, \
    luminance, contrast
from .params import S, cells, count, spacing, var, blocked, get

STYLES = {
    "space": "Cute outer space",
    "dinos": "Cute dinosaurs",
    "ocean": "Under the sea",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["kids", "children", "cute", "cartoon", "nursery", "baby"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 8, "ss_categories": ["Backgrounds/Textures", "Animals/Wildlife"]}


def _spread(rng, W, H, n, gap, margin=0.06):
    pts = []
    for _ in range(n * 60):
        x, y = rng.uniform(margin, 1 - margin) * W, rng.uniform(margin, 1 - margin) * H
        if blocked(x, y, W, H, gap * 0.4) or any(math.hypot(x - a, y - b) < gap for a, b in pts):
            continue
        pts.append((x, y))
        if len(pts) >= n:
            break
    return pts


def _cols(pal, bg, k=1.5):
    return [c for c in pal.colors if contrast(c, bg) > k] or [shade(bg, 0.5), shade(bg, -0.5)]


# ------------------------------------------------------------------ space
def _rocket_s(doc, x, y, s, body, fin, win, flame, a):
    ca, sa = math.cos(a), math.sin(a)
    T = lambda pts: [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]
    doc.add("Rockets", Shape(smooth_closed(T([(0, 1.0), (0.32, 1.1), (0.14, 1.8), (0, 2.05), (-0.14, 1.8), (-0.32, 1.1)])), fill=flame))
    for sx in (-1, 1):
        doc.add("Rockets", Shape(smooth_closed(T([(sx * 0.3, 0.15), (sx * 0.85, 0.85), (sx * 0.8, 1.1), (sx * 0.3, 0.9)]), tension=0.6), fill=fin))
    doc.add("Rockets", Shape(smooth_closed(T([(0, -1.3), (0.33, -0.85), (0.45, 0.1), (0.36, 1.0), (-0.36, 1.0), (-0.45, 0.1), (-0.33, -0.85)])), fill=body))
    doc.add("Rockets", Shape(smooth_closed(T([(0, -1.3), (0.3, -0.9), (-0.3, -0.9)]), tension=0.6), fill=fin))
    cx, cy = T([(0, -0.15)])[0]
    doc.add("Rockets", Shape(circle(cx, cy, s * 0.24), fill=fin))
    doc.add("Rockets", Shape(circle(cx, cy, s * 0.16), fill=win))


def _planet(doc, rng, x, y, r, col, ring, bg):
    doc.add("Planets", Shape(circle(x, y, r), fill=col))
    for _ in range(rng.randint(0, 3)):
        a, d = rng.uniform(0, math.tau), r * rng.uniform(0, 0.55)
        doc.add("Planets", Shape(circle(x + d * math.cos(a), y + d * math.sin(a), r * rng.uniform(0.1, 0.22)), fill=shade(col, -0.15)))
    if ring:
        t = rng.uniform(-0.4, 0.4)
        doc.add("Planets", Shape(ellipse(x, y, r * 1.65, r * 0.42, t), stroke=ring, width=r * 0.12))
        # front half of the ring over the planet
        pts = [(x + r * 1.65 * math.cos(q) * math.cos(t) - r * 0.42 * math.sin(q) * math.sin(t),
                y + r * 1.65 * math.cos(q) * math.sin(t) + r * 0.42 * math.sin(q) * math.cos(t)) for q in
               [math.pi * k / 16 for k in range(17)]]
        doc.add("Planets", Shape(smooth_open(pts), stroke=ring, width=r * 0.12, cap="round"))


def space(rng, W, H, pal):
    bg = shade(min(pal.colors + [pal.bg], key=luminance), -0.55) if rng.random() < 0.8 else pal.bg
    doc = Doc(W, H, bg)
    cols = _cols(pal, bg)
    light = mix("#FFFFFF", cols[0], 0.15)
    unit = S(min(W, H) * 0.06)
    for _ in range(count(160, 10, 2000)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H):
            continue
        s = unit * rng.uniform(0.04, 0.12)
        if rng.random() < 0.25:
            doc.add("Stars", Shape(star(x, y, s * 2.2, s * 0.8, 4, 0), fill=light))
        else:
            doc.add("Stars", Shape(circle(x, y, s * 0.6), fill=mix(light, bg, rng.uniform(0, 0.5))))
    pts = _spread(rng, W, H, count(rng.randint(7, 12), 2, 60), unit * 3.4)
    for i, (x, y) in enumerate(pts):
        k = rng.random()
        if k < 0.3:
            _rocket_s(doc, x, y, unit * rng.uniform(0.9, 1.3), light, rng.choice(cols), mix(cols[-1], "#FFFFFF", 0.4),
                      rng.choice(cols), rng.uniform(-0.6, 0.6))
        elif k < 0.7:
            _planet(doc, rng, x, y, unit * rng.uniform(0.7, 1.4), rng.choice(cols), rng.choice(cols + [None, None]), bg)
        elif k < 0.85:   # crescent moon
            r = unit * rng.uniform(0.7, 1.0)
            doc.add("Moon", Shape(circle(x, y, r), fill=light))
            doc.add("Moon", Shape(circle(x + r * 0.42, y - r * 0.25, r * 0.85), fill=bg))
        else:            # UFO
            s = unit * rng.uniform(0.8, 1.1)
            doc.add("UFO", Shape(polygon([(x - s * 0.3, y + s * 0.2), (x + s * 0.3, y + s * 0.2), (x + s * 0.7, y + s * 1.3),
                                          (x - s * 0.7, y + s * 1.3)]), fill=mix(light, bg, 0.75)))
            doc.add("UFO", Shape(ellipse(x, y - s * 0.15, s * 0.45, s * 0.42), fill=mix(cols[0], "#FFFFFF", 0.5)))
            doc.add("UFO", Shape(ellipse(x, y + s * 0.1, s * 1.0, s * 0.3), fill=rng.choice(cols)))
            for k2 in (-0.6, 0, 0.6):
                doc.add("UFO", Shape(circle(x + s * k2, y + s * 0.12, s * 0.07), fill=light))
    return doc, _info("space", "Cute Outer Space With Rockets and Planets", ["outer space", "rocket", "planets", "stars", "ufo"],
                      ["cosmos", "galaxy", "astronomy", "universe", "adventure", "kids room", "boys"], cols[:3], bg)


# ------------------------------------------------------------------ dinosaurs
DINO = {   # side views, facing right; ground at y = 0.5
    "longneck": [(-1.05, 0.08), (-0.6, -0.12), (-0.2, -0.3), (0.2, -0.28), (0.42, -0.45), (0.55, -0.85), (0.68, -0.98),
                 (0.88, -0.95), (0.9, -0.84), (0.7, -0.8), (0.6, -0.55), (0.5, -0.1), (0.3, 0.12), (-0.25, 0.14), (-0.55, 0.05)],
    "rex": [(-1.0, -0.15), (-0.55, -0.32), (-0.1, -0.45), (0.15, -0.55), (0.25, -0.82), (0.5, -0.9), (0.82, -0.84),
            (0.85, -0.66), (0.55, -0.6), (0.38, -0.48), (0.3, -0.18), (0.05, 0.05), (-0.3, 0.0), (-0.55, -0.12)],
    "stego": [(-1.0, 0.12), (-0.6, -0.1), (-0.2, -0.33), (0.25, -0.28), (0.55, -0.1), (0.75, -0.05), (0.82, 0.08),
              (0.6, 0.12), (0.4, 0.2), (-0.2, 0.22), (-0.55, 0.12)],
    "trike": [(-0.95, 0.1), (-0.55, -0.12), (-0.1, -0.3), (0.3, -0.25), (0.5, -0.15), (0.72, -0.08), (0.92, 0.06),
              (0.75, 0.2), (0.45, 0.22), (-0.15, 0.24), (-0.5, 0.15)],
}
LEGS = {"longneck": [(-0.4, 0.07), (-0.15, 0.07), (0.15, 0.05), (0.35, 0.03)], "rex": [(-0.15, -0.05), (0.05, -0.05)],
        "stego": [(-0.4, 0.15), (-0.15, 0.15), (0.2, 0.15), (0.4, 0.12)], "trike": [(-0.4, 0.17), (-0.15, 0.17), (0.2, 0.17), (0.4, 0.15)]}
EYE = {"longneck": (0.75, -0.89), "rex": (0.6, -0.76), "stego": (0.7, 0.0), "trike": (0.72, 0.02)}


def _dino(doc, rng, kind, x, y, s, body, belly, accent, ink, flip):
    f = -1 if flip else 1
    T = lambda pts: [(x + f * px * s, y + py * s) for px, py in pts]
    leg_w = s * (0.16 if kind != "rex" else 0.2)
    for lx, ly in LEGS[kind]:
        top = y + ly * s
        doc.add("Dinos", Shape(rounded_rect(x + f * lx * s - leg_w / 2, top, leg_w, y + 0.5 * s - top, leg_w * 0.45), fill=shade(body, -0.12)))
    if kind == "stego":
        for k, px in enumerate([-0.55, -0.32, -0.08, 0.15, 0.36]):
            py = -0.2 - 0.12 * math.sin((px + 0.6) * 2.4)
            h = 0.22 + 0.06 * math.sin(k)
            doc.add("Dinos", Shape(polygon(T([(px - 0.1, py + 0.08), (px, py - h), (px + 0.1, py + 0.08)])), fill=accent))
    if kind == "trike":
        doc.add("Dinos", Shape(circle(x + f * 0.55 * s, y - 0.12 * s, 0.3 * s), fill=accent))
    doc.add("Dinos", Shape(smooth_closed(T(DINO[kind]), tension=0.85), fill=body))
    if kind == "trike":
        for hx, hy, L in ((0.72, -0.08, 0.28), (0.9, 0.0, 0.16)):
            doc.add("Dinos", Shape(polygon(T([(hx - 0.04, hy), (hx + 0.12, hy - L), (hx + 0.06, hy + 0.02)])), fill=belly))
    if kind == "rex":   # tiny arm and a smile
        doc.add("Dinos", Shape(polygon(T([(0.32, -0.32), (0.45, -0.27)]), closed=False), stroke=shade(body, -0.12), width=s * 0.06, cap="round"))
        doc.add("Dinos", Shape(smooth_open(T([(0.62, -0.66), (0.72, -0.64), (0.8, -0.68)])), stroke=ink, width=s * 0.025, cap="round"))
    for _ in range(rng.randint(2, 5)):    # spots
        px, py = rng.uniform(-0.45, 0.2), rng.uniform(-0.15, 0.05)
        if kind == "rex":
            py -= 0.15
        doc.add("Dinos", Shape(circle(*T([(px, py)])[0], s * rng.uniform(0.04, 0.07)), fill=belly))
    ex, ey = T([EYE[kind]])[0]
    doc.add("Dinos", Shape(circle(ex, ey, s * 0.05), fill=ink))
    doc.add("Dinos", Shape(circle(ex + f * s * 0.015, ey - s * 0.018, s * 0.016), fill="#FFFFFF"))
    doc.add("Dinos", Shape(circle(ex - f * s * 0.05, ey + s * 0.07, s * 0.035), fill=mix(body, "#FF8FA3", 0.5)))


def dinos(rng, W, H, pal):
    bg = mix(pal.bg, "#FFFFFF", 0.3) if luminance(pal.bg) < 0.5 else pal.bg
    doc = Doc(W, H, bg)
    cols = _cols(pal, bg, 1.3)
    ink = "#2B2B2B"
    ground = rng.random() < 0.6 and get().copy_space not in ("bottom",)
    unit = S(min(W, H) * (0.24 if ground else 0.13))
    if ground:
        gy = H * 0.8
        doc.add("Ground", Shape(smooth_closed([(-W * 0.1, gy), (W * 0.3, gy - H * 0.04), (W * 0.7, gy + H * 0.02),
                                               (W * 1.1, gy - H * 0.03), (W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], tension=0.4),
                                 fill=mix(cols[0], bg, 0.6)))
        n = count(rng.randint(2, 3), 1, 8)
        xs = [W * (k + 0.5) / n + rng.uniform(-0.05, 0.05) * W for k in range(n)]
        spots = [(x, gy - unit * 0.45) for x in xs if not blocked(x, gy - unit, W, H)]
        size = lambda: unit * rng.uniform(0.85, 1.1)
        if rng.random() < 0.7:   # volcano and palm
            vx = W * rng.uniform(0.1, 0.9)
            if not blocked(vx, gy - unit, W, H):
                vh = H * 0.32
                doc.add("Scenery", Shape(polygon([(vx - W * 0.16, gy + 2), (vx - W * 0.03, gy - vh), (vx + W * 0.03, gy - vh),
                                                  (vx + W * 0.16, gy + 2)]), fill=mix(cols[-1], bg, 0.55)))
                lava = rng.choice(cols)
                doc.add("Scenery", Shape(smooth_closed([(vx - W * 0.032, gy - vh), (vx - W * 0.015, gy - vh * 1.04), (vx + W * 0.015, gy - vh * 1.04),
                                                        (vx + W * 0.032, gy - vh), (vx + W * 0.02, gy - vh * 0.82), (vx + W * 0.008, gy - vh * 0.9),
                                                        (vx - W * 0.006, gy - vh * 0.72), (vx - W * 0.018, gy - vh * 0.9)], tension=0.7), fill=lava))
                for k in range(3):   # smoke puffs
                    doc.add("Scenery", Shape(circle(vx + W * 0.02 * k, gy - vh * (1.12 + 0.12 * k), H * (0.03 + 0.012 * k)),
                                             fill=mix(bg, "#888888", 0.25)))
        for _ in range(rng.randint(1, 3)):   # palm trees
            px = W * rng.uniform(0.03, 0.97)
            if blocked(px, gy - unit, W, H):
                continue
            th = H * rng.uniform(0.3, 0.42)
            lean = W * rng.uniform(-0.03, 0.03)
            doc.add("Scenery", Shape(smooth_open([(px, gy + 4), (px + lean * 0.4, gy - th * 0.5), (px + lean, gy - th)]),
                                     stroke=mix("#8B5A2B", bg, 0.15), width=W * 0.012, cap="round"))
            leaf = mix("#3FA34D", bg, 0.15)
            for k in range(5):
                a = math.pi * (1.05 + 0.22 * k) + rng.uniform(-0.1, 0.1)
                L = H * 0.13
                tx, ty = px + lean, gy - th
                doc.add("Scenery", Shape(smooth_closed([(tx, ty), (tx + math.cos(a - 0.15) * L * 0.6, ty + math.sin(a - 0.15) * L * 0.6 - L * 0.12),
                                                        (tx + math.cos(a) * L, ty + math.sin(a) * L + L * 0.25),
                                                        (tx + math.cos(a + 0.15) * L * 0.6, ty + math.sin(a + 0.15) * L * 0.6)]), fill=leaf))
    else:
        spots = _spread(rng, W, H, count(rng.randint(5, 8), 2, 40), unit * 2.6, 0.12)
        size = lambda: unit * rng.uniform(0.95, 1.25)
        for _ in range(count(40, 0, 400)):   # leaves and dots in the gaps
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if blocked(x, y, W, H) or any(math.hypot(x - a, y - b) < unit * 1.1 for a, b in spots):
                continue
            doc.add("Fill", Shape(circle(x, y, unit * rng.uniform(0.04, 0.08)), fill=mix(rng.choice(cols), bg, 0.4)))
    kinds = list(DINO)
    for (x, y) in spots:
        body = rng.choice(cols)
        others = [c for c in cols if c != body] or [shade(body, 0.3)]
        _dino(doc, rng, rng.choice(kinds), x, y, size(), body, mix(body, "#FFFFFF", 0.45), rng.choice(others), ink, rng.random() < 0.4)
    return doc, _info("dinos", "Cute Cartoon Dinosaurs", ["dinosaurs", "t rex", "stegosaurus", "triceratops", "brontosaurus"],
                      ["jurassic", "prehistoric", "dino party", "boys", "birthday", "kids room"], cols[:3], bg)


# ------------------------------------------------------------------ ocean
def _fish(doc, x, y, s, col, fin, flip):
    f = -1 if flip else 1
    doc.add("Fish", Shape(polygon([(x - f * s * 0.75, y), (x - f * s * 1.2, y - s * 0.38), (x - f * s * 1.2, y + s * 0.38)]), fill=fin))
    doc.add("Fish", Shape(ellipse(x, y, s * 0.85, s * 0.5), fill=col))
    doc.add("Fish", Shape(polygon([(x - f * s * 0.1, y - s * 0.45), (x + f * s * 0.2, y - s * 0.75), (x + f * s * 0.35, y - s * 0.4)]), fill=fin))
    doc.add("Fish", Shape(ellipse(x - f * s * 0.05, y, s * 0.12, s * 0.38), fill=mix(col, "#FFFFFF", 0.35)))
    doc.add("Fish", Shape(circle(x + f * s * 0.48, y - s * 0.1, s * 0.11), fill="#2B2B2B"))
    doc.add("Fish", Shape(circle(x + f * s * 0.51, y - s * 0.13, s * 0.035), fill="#FFFFFF"))


def _octopus(doc, rng, x, y, s, col):
    for k in range(5):
        bx = x + (k - 2) * s * 0.28
        pts = [(bx, y)] + [(bx + math.sin(t * 1.6 + k) * s * 0.18, y + t * s * 0.32) for t in (1, 2, 3)]
        doc.add("Octopus", Shape(smooth_open(pts), stroke=col, width=s * 0.17, cap="round"))
    doc.add("Octopus", Shape(ellipse(x, y - s * 0.3, s * 0.65, s * 0.6), fill=col))
    for sx in (-1, 1):
        doc.add("Octopus", Shape(circle(x + sx * s * 0.22, y - s * 0.3, s * 0.08), fill="#2B2B2B"))
    doc.add("Octopus", Shape(smooth_open([(x - s * 0.12, y - s * 0.12), (x, y - s * 0.06), (x + s * 0.12, y - s * 0.12)]),
                             stroke="#2B2B2B", width=s * 0.04, cap="round"))


def ocean(rng, W, H, pal):
    blues = sorted(pal.colors + [pal.bg], key=luminance)
    top = mix("#9AD9F2", pal.bg, 0.3)
    doc = Doc(W, H, top)
    bands = 5
    for k in range(1, bands):                 # stepped depth bands
        y = H * k / bands
        pts = [(x, y + math.sin(x / W * math.tau * 2 + k) * H * 0.015) for x in [W * i / 20 for i in range(21)]]
        doc.add("Water", Shape(polygon(pts + [(W, H), (0, H)]), fill=mix(top, "#14507A", 0.16 * k)))
    cols = [c for c in pal.colors if contrast(c, top) > 1.2] or ["#FF8C42", "#FFD166"]
    unit = S(min(W, H) * 0.06)
    sand = mix("#F2D49B", pal.bg, 0.2)
    doc.add("Sand", Shape(smooth_closed([(-W * 0.1, H * 0.9), (W * 0.4, H * 0.86), (W * 0.8, H * 0.92), (W * 1.1, H * 0.88),
                                         (W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], tension=0.4), fill=sand))
    for _ in range(count(rng.randint(5, 9), 0, 40)):   # seaweed
        x = rng.uniform(0, W)
        if blocked(x, H * 0.8, W, H):
            continue
        h = H * rng.uniform(0.15, 0.32)
        pts = [(x + math.sin(t * 2.2 + x) * unit * 0.35, H * 0.92 - h * t / 4) for t in range(5)]
        doc.add("Seaweed", Shape(smooth_open(pts), stroke=mix("#2E9E6A", pal.bg, 0.2), width=unit * 0.28, cap="round"))
    pts = _spread(rng, W, H * 0.85, count(rng.randint(8, 14), 2, 80), unit * 2.6)
    for (x, y) in pts:
        k = rng.random()
        if k < 0.7:
            _fish(doc, x, y, unit * rng.uniform(0.8, 1.3), rng.choice(cols), rng.choice(cols), rng.random() < 0.5)
        elif k < 0.85:
            _octopus(doc, rng, x, y, unit * 1.3, rng.choice(cols))
        else:
            doc.add("Jelly", Shape(smooth_closed([(x - unit * 0.6, y), (x, y - unit * 0.7), (x + unit * 0.6, y)], tension=0.9),
                                   fill=mix(rng.choice(cols), "#FFFFFF", 0.4)))
            for j in range(4):
                bx = x + (j - 1.5) * unit * 0.3
                doc.add("Jelly", Shape(smooth_open([(bx, y), (bx + unit * 0.1, y + unit * 0.5), (bx, y + unit * 1.0)]),
                                       stroke=mix(rng.choice(cols), "#FFFFFF", 0.4), width=unit * 0.07, cap="round"))
    for _ in range(count(5, 0, 40)):    # starfish on the sand
        x = rng.uniform(0.05, 0.95) * W
        if not blocked(x, H * 0.93, W, H):
            doc.add("Starfish", Shape(star(x, H * 0.94, unit * 0.45, unit * 0.2, 5, rng.uniform(0, 1)), fill=rng.choice(cols)))
    for _ in range(count(40, 0, 400)):  # bubbles
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.85)
        if blocked(x, y, W, H) or any(math.hypot(x - a, y - b) < unit * 1.3 for a, b in pts):
            continue
        r = unit * rng.uniform(0.06, 0.18)
        doc.add("Bubbles", Shape(circle(x, y, r), stroke=mix("#FFFFFF", top, 0.2), width=r * 0.25))
    return doc, _info("ocean", "Cute Under the Sea Animals", ["under the sea", "fish", "octopus", "jellyfish", "seaweed"],
                      ["ocean", "marine life", "aquarium", "underwater", "sea animals", "summer"], cols[:3], top)


GENERATORS = {"space": space, "dinos": dinos, "ocean": ocean}
