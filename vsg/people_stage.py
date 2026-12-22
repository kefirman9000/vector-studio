"""Places for the people & concept scenes: a room, a town, hills, a beach, an airport hall or large plain shapes.
Every scene of people_scenes.py is drawn on an empty page first; stage() then enlarges the group so that it fills the
picture and puts a place behind it, in the colours and the line of that picture."""
import math

from .core import Path, Shape, blob, circle, ellipse, luminance, mix, polygon, rect, rounded_rect, smooth_closed

INDOOR = ("dashboard", "remote_work", "presentation", "teamwork", "coding", "learning", "calendar", "meeting", "finance", "search", "support")
FRONT = ("Background", "Decor", "Props", "People", "Front")


def _half(cx, cy, r, inner=0.0):
    """An arch standing on cy."""
    n = 40
    out = [(cx + r * math.cos(math.pi + math.pi * i / n), cy + r * math.sin(math.pi + math.pi * i / n)) for i in range(n + 1)]
    if inner:
        out += [(cx + inner * math.cos(math.tau - math.pi * i / n), cy + inner * math.sin(math.tau - math.pi * i / n)) for i in range(n + 1)]
    return polygon(out)


def stage(doc, k, rng, style, W, H):
    """Works on the finished document."""
    m = min(W, H)
    back = getattr(k, "back", set())
    for n, L in doc.layers:                                                   # chairs and windows drawn behind the people stay
        if n == "Background":
            L[:] = [s for s in L if id(s) not in back]
    kinds = {"travel": ["airport", "hills", "beach", "town"], "delivery": ["town", "town", "shapes"], "spot": ["shapes", "hills", "town"]}.get(
        style, ["room", "room", "room", "shapes", "town"] if style in INDOOR else ["shapes", "shapes", "town", "hills", "room"])
    kind = rng.choice(kinds)
    if style == "travel":
        doc.layer("Decor").clear()                                            # the place itself says where they go
    bbs = [s.bbox() for n, L in doc.layers if n in FRONT for s in L]
    if not bbs:
        return doc
    x0, y0, x1, y1 = min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs)
    floor = H * (0.85 if W >= H else 0.8)                                     # where the floor begins
    foot = H * 0.93 if W >= H else H * 0.88
    q = min(W * 0.9 / (x1 - x0), (foot - H * 0.05) / (y1 - y0), 1.55)
    tx, ty = W / 2 - (x0 + x1) / 2 * q, foot - y1 * q
    for n, L in doc.layers:
        if n in FRONT:
            L[:] = [Shape(s.path.map(lambda x, y: (x * q + tx, y * q + ty)), s.fill, s.stroke, s.width * q, s.cap, s.join, s.evenodd) for s in L]
        else:
            L.clear()
    behind = list(doc.layer("Background"))
    doc.layer("Background").clear()
    line = k.style == "line"
    # colours of the place: lighter than the people, two families
    pool = [c for c in k.cols if 0.06 < luminance(c) < 0.8] or [k.accent]
    a = rng.choice(pool)
    b = rng.choice([c for c in pool if c != a] or [mix(a, "#000000", 0.25)])
    if k.style == "mono":
        a = mix(a, "#000000", max(0.0, luminance(a) - 0.25))                  # pale people need a deeper ground
        b = mix(a, "#000000", 0.2)
    lift = 0.74 if line else 0.5 if k.style in ("color", "retro") else 0.62
    A = lambda t=0.0: mix(a, "#FFFFFF", min(0.95, lift + t))
    B = lambda t=0.0: mix(b, "#FFFFFF", min(0.95, lift + t))
    G = "Background"
    put = lambda path, c, edge=False: doc.add(G, Shape(path, fill=c, stroke=k.ink if edge and not k.flat else None, width=k.lw * 0.8 if edge and not k.flat else 0, join="round", cap="round"))
    wall = A(0.16)
    doc.background = k.bg = wall

    def cloud(x, y, r, c):
        for u, v, e in ((-0.9, 0.12, 0.5), (0, -0.12, 0.72), (0.85, 0.1, 0.55)):
            put(circle(x + u * r, y + v * r, e * r), c)
        put(rounded_rect(x - 1.4 * r, y + 0.05 * r, 2.8 * r, 0.57 * r, 0.28 * r), c)

    def frame(x, y, w, h):
        put(rounded_rect(x, y, w, h, m * 0.006), "#FFFFFF", True)
        i = w * 0.12
        put(rect(x + i, y + i, w - 2 * i, h - 2 * i), B(0.18))
        t = rng.choice(["sun", "arch", "leaf"])
        cx, by = x + w / 2, y + h - i
        r = (w - 2 * i) * 0.36
        if t == "sun":
            put(circle(cx, by - (h - 2 * i) * 0.55, r * 0.75), mix(a, "#FFFFFF", 0.12))
            put(polygon([(x + i, by), (x + i, by - h * 0.2), (cx, by - h * 0.32), (x + w - i, by - h * 0.14), (x + w - i, by)]), mix(b, "#FFFFFF", 0.1))
        elif t == "arch":
            for e, c in ((1.0, mix(a, "#FFFFFF", 0.1)), (0.7, "#FFFFFF"), (0.42, mix(b, "#FFFFFF", 0.1))):
                put(_half(cx, by - h * 0.08, r * e * 1.15), c)
        else:
            for z in range(-2, 3):
                g = -math.pi / 2 + z * 0.5
                p0, L_ = (cx, by - h * 0.05), (h - 2 * i) * (0.7 - 0.08 * abs(z))
                e = (p0[0] + L_ * math.cos(g), p0[1] + L_ * math.sin(g))
                nx, ny = -math.sin(g) * L_ * 0.13, math.cos(g) * L_ * 0.13
                put(smooth_closed([p0, ((p0[0] + e[0]) / 2 + nx, (p0[1] + e[1]) / 2 + ny), e, ((p0[0] + e[0]) / 2 - nx, (p0[1] + e[1]) / 2 - ny)], 0.8), mix(a, "#FFFFFF", 0.1))

    def ground(c, edge=True):
        put(rect(0, floor, W, H - floor), c)
        if edge:
            put(rect(0, floor, W, m * 0.006), mix(c, "#000000", 0.18))

    def tree(x, by, h, c):
        put(rect(x - h * 0.03, by - h * 0.5, h * 0.06, h * 0.5), mix(c, "#000000", 0.35))
        if rng.random() < 0.6:
            put(ellipse(x, by - h * 0.62, h * 0.24, h * 0.36), c)
        else:
            put(circle(x, by - h * 0.66, h * 0.28), c)
    if kind == "room":
        if rng.random() < 0.55:                                               # striped or panelled wall
            n = rng.choice([14, 18, 24])
            for i in range(0, n, 2):
                put(rect(W * i / n, 0, W / n, floor), A(0.21))
        else:
            put(rect(0, floor - H * 0.2, W, H * 0.2), A(0.05))
            put(rect(0, floor - H * 0.2, W, m * 0.01), A(-0.08))
        ground(B(-0.05))
        put(rect(0, floor - m * 0.02, W, m * 0.02), "#FFFFFF")
        put(ellipse(W / 2, (floor + H) / 2 + m * 0.005, W * 0.4, (H - floor) * 0.36), B(0.2))
        put(ellipse(W / 2, (floor + H) / 2 + m * 0.005, W * 0.36, (H - floor) * 0.29), B(0.08))
        now = [s.bbox() for n, L in doc.layers if n in ("Props", "People") for s in L]
        things = ["window", "frames", "shelf", "lamp"]
        rng.shuffle(things)
        for z, t in zip((0.12, 0.88), things):
            x = W * z
            u = m * 0.13 if W >= H else m * 0.11
            y = H * 0.12 if W >= H else H * 0.16
            if t == "lamp" and any(e[0] < x + u * 0.8 and e[2] > x - u * 0.8 and e[1] < y + u * 1.2 for e in now):
                t = "frames"
            if t == "window":
                w, h = u * 1.9, u * 2.7
                put(rounded_rect(x - w / 2 - m * 0.012, y - m * 0.012, w + m * 0.024, h + m * 0.024, m * 0.01), "#FFFFFF", True)
                put(rect(x - w / 2, y, w, h), mix(B(0.2), "#CDEBFA", 0.6) if k.style in ("color", "retro", "pastel") else B(0.2))
                put(circle(x + w * 0.22, y + h * 0.24, u * 0.24), "#FFFFFF")
                put(smooth_closed([(x - w / 2, y + h * 0.75), (x - w * 0.2, y + h * 0.6), (x + w * 0.15, y + h * 0.72), (x + w / 2, y + h * 0.58), (x + w / 2, y + h), (x - w / 2, y + h)], 0.25), A(-0.05))
                put(rect(x - w / 2, y + h, w, m * 0.06), wall)
                put(rect(x - m * 0.005, y, m * 0.01, h), "#FFFFFF")
                put(rect(x - w / 2, y + h * 0.42, w, m * 0.01), "#FFFFFF")
                put(rect(x - w / 2 - m * 0.025, y + h, w + m * 0.05, m * 0.016), "#FFFFFF", True)
            elif t == "frames":
                frame(x - u * 0.95, y, u * 1.05, u * 1.4)
                frame(x + u * 0.25, y + u * 0.35, u * 0.8, u * 1.05)
                frame(x - u * 0.7, y + u * 1.6, u * 0.8, u * 0.95)
            elif t == "shelf":
                for j in range(2):
                    yy = y + u * (1.1 + j * 1.25)
                    xx = x - u * 0.85
                    while xx < x + u * 0.65:
                        w = u * rng.uniform(0.11, 0.2)
                        h = u * rng.uniform(0.5, 0.85)
                        put(rect(xx, yy - h, w, h), rng.choice([mix(a, "#FFFFFF", 0.2), mix(b, "#FFFFFF", 0.2), "#FFFFFF", B(-0.1)]), True)
                        xx += w + u * 0.012
                        if rng.random() < 0.18:
                            xx += u * 0.2
                    put(rect(x - u, yy, 2 * u, u * 0.09), mix(b, "#000000", 0.15))
            else:
                put(rect(x - m * 0.002, 0, m * 0.004, y + u * 0.3), mix(b, "#000000", 0.3))
                put(polygon([(x - u * 0.2, y + u * 0.3), (x + u * 0.2, y + u * 0.3), (x + u * 0.75, y + u * 1.05), (x - u * 0.75, y + u * 1.05)]), mix(b, "#FFFFFF", 0.1), True)
                put(_half(x, y + u * 1.05, u * 0.2).map(lambda px, py: (px, 2 * (y + u * 1.05) - py)), "#FFFFFF")
    elif kind == "town":
        sun = rng.choice([0.18, 0.5, 0.8])
        put(circle(W * sun, H * 0.3, m * 0.17), B(0.22))
        for i in range(3):
            cloud(W * (0.14 + 0.36 * i + rng.uniform(-0.05, 0.05)), H * rng.uniform(0.08, 0.24), m * rng.uniform(0.045, 0.07), "#FFFFFF")
        for row, (c, hh) in enumerate(((A(0.05), 0.62), (A(-0.12), 0.42))):
            x = -W * 0.02
            while x < W:
                w = m * rng.uniform(0.13, 0.24)
                h = floor * hh * rng.uniform(0.62, 1.0)
                put(rect(x, floor - h, w, h), c)
                t = rng.choice(["flat", "gable", "step", "flat", "dome"])
                if t == "gable":
                    put(polygon([(x, floor - h + 1), (x + w / 2, floor - h - w * 0.35), (x + w, floor - h + 1)]), c)
                elif t == "step":
                    put(rect(x + w * 0.25, floor - h - w * 0.22, w * 0.5, w * 0.24), c)
                elif t == "dome":
                    put(_half(x + w / 2, floor - h + 1, w * 0.4), c)
                nx = max(2, round(w / (m * 0.05)))
                s = w / (nx * 2 + 1)
                y = floor - h + s * 1.3
                P = Path()
                while y < floor - s * 2.4:
                    for i in range(nx):
                        if rng.random() < 0.85:
                            P.extend(rect(x + s * (1 + 2 * i), y, s, s * 1.35))
                    y += s * 2.5
                if P.cmds:
                    put(P, A(0.24) if row == 0 else A(0.14))
                x += w + (m * rng.uniform(0.0, 0.05) if row else 0)
        ground(B(-0.02))
        for i in range(int(W / (m * 0.3)) + 1):
            x = m * 0.3 * i + rng.uniform(0, m * 0.1)
            tree(x, floor, m * rng.uniform(0.16, 0.26), B(-0.18))
        put(rect(0, floor, W, m * 0.02), B(0.22))
    elif kind in ("hills", "beach"):
        put(circle(W * rng.choice([0.2, 0.5, 0.78]), H * 0.32, m * 0.15), "#FFFFFF" if rng.random() < 0.4 else B(0.1))
        for i in range(3):
            cloud(W * (0.12 + 0.38 * i + rng.uniform(-0.05, 0.05)), H * rng.uniform(0.09, 0.26), m * rng.uniform(0.05, 0.075), "#FFFFFF")
        wave = lambda y, amp, f, ph: polygon([(0, H)] + [(W * i / 60, y + amp * math.sin(ph + f * i / 60)) for i in range(61)] + [(W, H)])
        if kind == "hills":
            x = -W * 0.1
            while x < W:
                w = m * rng.uniform(0.5, 0.8)
                h = m * rng.uniform(0.28, 0.44)
                by = floor - H * 0.08
                put(polygon([(x, by), (x + w / 2, by - h), (x + w, by)]), A(0.0))
                put(polygon([(x + w * 0.38, by - h * 0.76), (x + w / 2, by - h), (x + w * 0.62, by - h * 0.76), (x + w * 0.55, by - h * 0.68), (x + w * 0.5, by - h * 0.77), (x + w * 0.44, by - h * 0.67)]), "#FFFFFF")
                x += w * 0.62
            put(wave(floor - H * 0.13, H * 0.035, 7, rng.uniform(0, 6)), B(0.12))
            put(wave(floor - H * 0.05, H * 0.025, 5, rng.uniform(0, 6)), B(0.0))
            for i in range(int(W / (m * 0.22))):
                tree(W * rng.random(), floor + m * 0.01, m * rng.uniform(0.12, 0.22), B(-0.16))
            ground(B(-0.08), False)
        else:
            put(rect(0, floor - H * 0.24, W, H), mix(B(0.02), "#4FC3E8", 0.45) if k.style in ("color", "retro", "pastel") else B(-0.05))
            for i in range(4):
                x, y, w = W * (0.1 + 0.25 * i), floor - H * (0.19 - 0.035 * (i % 3)), m * 0.12
                put(rounded_rect(x, y, w, m * 0.007, m * 0.0035), "#FFFFFF")
            sx, sy = W * rng.choice([0.3, 0.64]), floor - H * 0.2
            put(polygon([(sx, sy - m * 0.2), (sx, sy - m * 0.02), (sx - m * 0.1, sy - m * 0.02)]), "#FFFFFF")
            put(polygon([(sx + m * 0.008, sy - m * 0.16), (sx + m * 0.008, sy - m * 0.02), (sx + m * 0.08, sy - m * 0.02)]), A(-0.2))
            put(polygon([(sx - m * 0.11, sy - m * 0.012), (sx + m * 0.1, sy - m * 0.012), (sx + m * 0.06, sy + m * 0.03), (sx - m * 0.07, sy + m * 0.03)]), mix(a, "#000000", 0.1))
            sand = "#F3DDB0" if k.style in ("color", "retro", "pastel") else B(0.2)
            put(wave(floor - H * 0.03, H * 0.012, 6, 1), "#FFFFFF")
            put(wave(floor - H * 0.02, H * 0.012, 6, 1.2), sand)
            leaf = "#3E9C73" if k.style in ("color", "retro", "pastel") else mix(a, "#FFFFFF", 0.2)
            for z in (0.06, 0.95):                                            # palms at both sides
                x, h = W * z, H * 0.62
                d = 1 if z < 0.5 else -1
                trunk = [(x + d * m * 0.09 * (i / 14) ** 2, floor + H * 0.02 - h * i / 14) for i in range(15)]
                w = m * 0.013
                put(polygon([(u - w * (1.4 - i / 24), v) for i, (u, v) in enumerate(trunk)] + [(u + w * (1.4 - i / 24), v) for i, (u, v) in reversed(list(enumerate(trunk)))]), mix(sand, "#6B3E26", 0.6))
                cx, cy = trunk[-1]
                for j in range(8):
                    g = -math.pi / 2 + (j - 3.5) * 0.62
                    L_ = m * 0.2
                    e = (cx + L_ * math.cos(g), cy + L_ * (0.75 * math.sin(g) + 0.35))
                    c = ((cx + e[0]) / 2, min(cy, e[1]) - L_ * 0.12)
                    put(smooth_closed([(cx, cy), (c[0], c[1] - L_ * 0.06), e, (c[0], c[1] + L_ * 0.1)], 0.7), leaf if j % 2 else mix(leaf, "#000000", 0.14))
    elif kind == "airport":
        sky = mix(B(0.2), "#CDEBFA", 0.6) if k.style in ("color", "retro", "pastel") else B(0.22)
        put(rect(0, 0, W, floor), sky)
        for i in range(3):
            cloud(W * (0.16 + 0.34 * i), H * rng.uniform(0.18, 0.3), m * 0.06, "#FFFFFF")
        base = floor - H * 0.13
        put(rect(0, base, W, floor - base), A(-0.02))
        d, s = rng.choice([1, -1]), m * 0.0085                                # a plane at the gate behind the glass
        cx, cy = W * 0.5, base - m * 0.085
        X = lambda pts: polygon([(cx + d * u * s, cy + v * s) for u, v in pts])
        put(X([(-34, -4), (-46, -24), (-38, -24), (-24, -6)]), mix(a, "#FFFFFF", 0.05))
        put(smooth_closed([(cx + d * u * s, cy + v * s) for u, v in ((-46, -3), (-20, -7), (25, -7), (40, -4), (46, 2), (40, 6), (20, 8), (-20, 7))], 0.7), "#FFFFFF", True)
        put(X([(-6, 1), (14, 1), (-10, 17), (-20, 17)]), mix(b, "#FFFFFF", 0.25), True)
        for i in range(11):
            put(circle(cx + d * (-24 + i * 5) * s, cy - 2.4 * s, 0.95 * s), mix(b, "#000000", 0.2))
        put(X([(36, -4.4), (41, -3), (42, -0.6), (35, -1.2)]), mix(b, "#000000", 0.2))
        for u in (-14, 28):
            put(circle(cx + d * u * s, cy + 10.4 * s, 2 * s), mix(b, "#000000", 0.45))
        n = max(3, round(W / (m * 0.42)))
        for i in range(n + 1):
            put(rect(W * i / n - m * 0.009, 0, m * 0.018, floor), "#FFFFFF")
        put(rect(0, H * 0.1, W, m * 0.014), "#FFFFFF")
        put(rect(0, 0, W, H * 0.05), mix(a, "#FFFFFF", 0.3))
        put(rect(0, floor - m * 0.03, W, m * 0.03), "#FFFFFF")
        ground(B(0.1))
        for i in range(n * 2):
            put(polygon([(W * (i + 0.2) / (2 * n), floor + m * 0.03), (W * (i + 0.55) / (2 * n), floor + m * 0.03), (W * (i + 0.35) / (2 * n), H), (W * i / (2 * n), H)]), B(0.18))
    else:                                                                     # large plain shapes
        t = rng.choice(["disc", "arches", "steps", "blob"])
        if t == "disc":
            r = min(W * 0.46, floor * 0.92)
            put(circle(W / 2, floor - r * 0.42, r), A(-0.08))
            put(circle(W / 2, floor - r * 0.42, r * 0.8), A(0.02))
        elif t == "arches":
            w = W / (3 if W >= H else 2)
            for i in range(3):
                for e, c in ((1.0, A(-0.06)), (0.76, A(0.12)), (0.52, B(0.05)), (0.28, B(0.22))):
                    put(_half(w * (i + 0.5), floor, w * 0.5 * e).map(lambda x, y: (x, floor - (floor - y) * min(2.1, floor * 0.86 / (w * 0.5)))), c)
        elif t == "steps":
            for i in range(5):
                h = floor * (0.32 + 0.14 * i)
                put(rect(W * i / 5, floor - h, W / 5 + 1, h), A(0.1 - 0.05 * i))
        else:
            put(blob(rng, W * 0.5, H * 0.45, m * 0.52, n=9, wobble=0.16).map(lambda x, y: (W / 2 + (x - W / 2) * max(1, W / H) * 0.92, y)), A(-0.06))
        for z in (0.08, 0.92):                                                # a field of dots on both sides
            for i in range(5):
                for j in range(6):
                    put(circle(W * z + (i - 2) * m * 0.026, H * 0.12 + j * m * 0.026, m * 0.0045), B(-0.15))
        ground(B(-0.03))
        for z, r in ((0.05, 0.1), (0.13, 0.06), (0.95, 0.09)):
            put(_half(W * z, floor, m * r), B(-0.16))
    doc.layer("Background").extend(behind)
    return doc
