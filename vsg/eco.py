"""Eco and green energy: wind and solar landscapes, an eco planet with leaves, green icon doodles
and a leafy eco frame. Flat colors only."""
import math

from . import anim as _A

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, luminance, smooth_area
from .params import S, count, spacing, blocked, get
from .worldmask import land

STYLES = {
    "energy": "Wind and solar landscape",
    "planet": "Eco planet with leaves",
    "doodles": "Green icon doodles",
    "leafframe": "Eco leaf frame",
}

GREENS = ["#2E7D32", "#43A047", "#66BB6A", "#9CCC65", "#1B5E20", "#81C784"]


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["ecology", "environment", "sustainability", "green energy", "nature"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 5, "ss_categories": ["Nature", "Backgrounds/Textures"]}


def _greens(rng, pal):
    cols = [c for c in pal.colors if c.upper() not in ("#FFFFFF",)]
    import colorsys
    from .core import hex_to_rgb
    g = []
    for c in cols:
        r, gg, b = [v / 255 for v in hex_to_rgb(c)]
        h, s, v = colorsys.rgb_to_hsv(r, gg, b)
        if 0.18 < h < 0.5 and s > 0.25:
            g.append(c)
    return g + [c for c in GREENS if c not in g]


def leaf(x, y, L, a, w=0.38):
    """A pointed leaf from (x, y) at angle a, length L."""
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + (u * ca - v * sa) * L, y + (u * sa + v * ca) * L)
    return smooth_closed([T(0, 0), T(0.3, -w * 0.9), T(0.7, -w * 0.7), T(1, 0), T(0.7, w * 0.7), T(0.3, w * 0.9)], tension=0.8)


def _leaf_vein(x, y, L, a):
    return smooth_open([(x, y), (x + math.cos(a) * L * 0.5, y + math.sin(a) * L * 0.5), (x + math.cos(a) * L * 0.9, y + math.sin(a) * L * 0.9)])


def _turbine(doc, x, gy, h, col, rot, layer="Turbines"):
    """A wind turbine: tapered tower, nacelle, hub and three long slender blades."""
    sh = shade(col, -0.12)
    doc.add(layer, Shape(polygon([(x - h * 0.028, gy), (x - h * 0.011, gy - h), (x + h * 0.011, gy - h), (x + h * 0.028, gy)]), fill=col))
    doc.add(layer, Shape(polygon([(x + h * 0.004, gy), (x + h * 0.004, gy - h), (x + h * 0.011, gy - h), (x + h * 0.028, gy)]), fill=sh))
    hx, hy = x, gy - h
    doc.add(layer, Shape(rounded_rect(hx - h * 0.03, hy - h * 0.022, h * 0.085, h * 0.044, h * 0.02), fill=col))
    for k in range(3):
        a = rot + k * math.tau / 3
        ca, sa = math.cos(a), math.sin(a)
        T = lambda u, v: (hx + (u * ca - v * sa) * h, hy + (u * sa + v * ca) * h)       # noqa: E731
        blade = Path().M(*T(0.02, -0.012)).C(*T(0.12, -0.04), *T(0.35, -0.026), *T(0.62, -0.004))
        blade.C(*T(0.63, 0.0), *T(0.63, 0.004), *T(0.62, 0.006)).C(*T(0.35, 0.012), *T(0.12, 0.016), *T(0.02, 0.012)).Z()
        doc.add(layer, Shape(blade, fill=col))
        doc.add(layer, Shape(Path().M(*T(0.03, 0.004)).C(*T(0.2, 0.012), *T(0.4, 0.008), *T(0.6, 0.004)).L(*T(0.6, 0.006))
                             .C(*T(0.4, 0.012), *T(0.2, 0.016), *T(0.03, 0.012)).Z(), fill=sh))
    doc.add(layer, Shape(circle(hx, hy, h * 0.03), fill=col))
    doc.add(layer, Shape(circle(hx, hy, h * 0.014), fill=sh))


def _solar(doc, x, gy, w, frame, cell, layer="Solar"):
    """A tilted solar panel on two legs, cells in a grid with a light glint."""
    h = w * 0.42
    tl, tr = (x - w / 2 + w * 0.14, gy - h * 1.45), (x + w / 2 + w * 0.14, gy - h * 1.45)
    bl, br = (x - w / 2, gy - h * 0.6), (x + w / 2, gy - h * 0.6)
    for lx in (x - w * 0.3, x + w * 0.3):
        doc.add(layer, Shape(rect(lx - w * 0.012, gy - h * 1.05, w * 0.024, h * 1.05), fill=shade(frame, -0.25)))
    doc.add(layer, Shape(polygon([(bl[0], bl[1] + h * 0.06), (br[0], br[1] + h * 0.06), br, bl]), fill=shade(frame, -0.2)))
    doc.add(layer, Shape(polygon([bl, br, tr, tl]), fill=frame))
    P = lambda u, v: (bl[0] + (br[0] - bl[0]) * u + (tl[0] - bl[0]) * v, bl[1] + (tl[1] - bl[1]) * v)     # noqa: E731
    nu, nv = 6, 3
    m = 0.06
    for i in range(nu):
        for j in range(nv):
            u0, u1 = (i + m) / nu, (i + 1 - m) / nu
            v0, v1 = (j + m) / nv, (j + 1 - m) / nv
            c = mix(cell, "#FFFFFF", 0.18) if (i + (nv - 1 - j)) in (1, 2) else cell
            doc.add(layer, Shape(polygon([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]), fill=c))


def _pylon(doc, x, gy, h, col, layer="Pylons"):
    w = h * 0.22
    for a, b in (((x - w / 2, gy), (x - w * 0.08, gy - h)), ((x + w / 2, gy), (x + w * 0.08, gy - h))):
        doc.add(layer, Shape(Path().M(*a).L(*b), stroke=col, width=h * 0.02))
    for k in range(5):
        t0, t1 = k / 5, (k + 1) / 5
        xa, xb = x - w / 2 + (w / 2 - w * 0.08) * t0, x - w / 2 + (w / 2 - w * 0.08) * t1
        ya, yb = gy - h * t0, gy - h * t1
        doc.add(layer, Shape(Path().M(xa, ya).L(2 * x - xb, yb).M(2 * x - xa, ya).L(xb, yb), stroke=col, width=h * 0.01))
    for f, arm in ((0.85, 0.35), (0.65, 0.28)):
        doc.add(layer, Shape(Path().M(x - h * arm, gy - h * f).L(x + h * arm, gy - h * f), stroke=col, width=h * 0.018))
    return [(x - h * 0.35, gy - h * 0.85), (x + h * 0.35, gy - h * 0.85), (x - h * 0.28, gy - h * 0.65), (x + h * 0.28, gy - h * 0.65)]


def energy(rng, W, H, pal):
    tod = rng.choice(["day", "day", "golden", "dawn"])
    sky0, sky1 = {"day": ("#BDE3F7", "#EFF8FD"), "golden": ("#F9C98A", "#FDF0D8"), "dawn": ("#C9B8E8", "#FCE3D6")}[tod]
    doc = Doc(W, H, sky1)
    for k in range(24):                                          # sky gradient
        y0 = H * 0.7 * k / 24
        doc.add("Sky", Shape(rect(0, y0, W, H * 0.7 / 24 + 2), fill=mix(sky0, sky1, k / 23)))
    greens = _greens(rng, pal)
    cs = get().copy_space
    s = min(W, H)
    sun = (W * (rng.uniform(0.1, 0.25) if cs != "left" else rng.uniform(0.75, 0.9)), H * rng.uniform(0.14, 0.26))
    if not blocked(*sun, W, H):
        sc = "#FFE082" if tod == "day" else "#FFD08A"
        local = mix(sky0, sky1, min(1.0, sun[1] / (H * 0.7)))
        for k in range(10, 0, -1):
            doc.add("Sky", Shape(circle(*sun, s * (0.06 + 0.012 * k)), fill=mix(local, sc, 0.45 * (1 - k / 10) ** 2)))
        doc.add("Sky", Shape(circle(*sun, s * 0.07), fill=sc))
    for _ in range(rng.randint(2, 4)):                           # clouds
        cx, cy = rng.uniform(0.1, 0.9) * W, rng.uniform(0.08, 0.3) * H
        r = s * rng.uniform(0.03, 0.05)
        for dx, dy, k in ((-1.2, 0.2, 0.75), (1.2, 0.2, 0.7), (0, -0.15, 1.0), (0.6, 0.3, 0.7), (-0.6, 0.3, 0.7)):
            doc.add("Clouds", Shape(circle(cx + dx * r, cy + dy * r, r * k), fill="#FFFFFF"))
        doc.add("Clouds", Shape(rect(cx - r * 1.9, cy + r * 0.2, r * 3.8, r * 0.5), fill="#FFFFFF"))
    layers = 4
    hills = []
    for k in range(layers):
        gy = H * (0.52 + 0.11 * k)
        amp = H * (0.05 - 0.008 * k)
        ph = rng.uniform(0, 6)
        fr = 1.0 + k * 0.45
        hills.append((gy, amp, ph, fr))
    turb_white = "#FFFFFF"
    for k, (gy, amp, ph, fr) in enumerate(hills):
        yf = lambda x, gy=gy, amp=amp, ph=ph, fr=fr: gy - amp * math.sin(x / W * math.pi * fr + ph)      # noqa: E731
        if k in (0, 1):                                          # turbines stand on the far hills, smaller further back
            n = count(rng.randint(3, 5) if k == 0 else rng.randint(2, 3), 0, 20)
            xs = []
            for _ in range(n * 8):
                if len(xs) >= n:
                    break
                x = rng.uniform(0.04, 0.96) * W
                if blocked(x, yf(x) - H * 0.2, W, H) or abs(x - sun[0]) < W * 0.08 or any(abs(x - q) < W * 0.13 for q in xs):
                    continue
                xs.append(x)
            for x in xs:
                hh = H * (rng.uniform(0.15, 0.2) if k == 0 else rng.uniform(0.23, 0.3))
                rot = rng.uniform(0, math.tau)
                if _A.t() is not None:                   # videos: the rotors turn (a third of a turn looks the same, so it loops)
                    rot += math.tau / 3 * _A.per_loop(1.4 + (x / W) * 0.8 + k * 0.5) * _A.t()
                _turbine(doc, x, yf(x) + H * 0.01, hh, mix(turb_white, sky0, 0.25 if k == 0 else 0.0), rot,
                         layer=f"Turbines {k}")
        pts = [(x, yf(x)) for x in [W * i / 30 for i in range(31)]]
        col = mix(greens[k % len(greens)], sky0, 0.5 - 0.15 * k)
        doc.add(f"Hills {k}", Shape(smooth_area([(-5, pts[0][1])] + pts + [(W + 5, pts[-1][1])], [(W + 5, H + 5), (-5, H + 5)]), fill=col))
        if k == 1 and rng.random() < 0.6:                        # power line across the middle hill
            px = [W * 0.15, W * 0.5, W * 0.85]
            tops = [_pylon(doc, x, yf(x) + H * 0.01, H * 0.16, mix("#78909C", sky0, 0.3), layer="Pylons") for x in px]
            for a, b in zip(tops, tops[1:]):
                for i in range(2):
                    (x0, y0), (x1, y1) = a[1 + i * 2] if False else a[i * 2 + 1], b[i * 2]
                    doc.add("Pylons", Shape(Path().M(x0, y0).C(x0 + (x1 - x0) * 0.3, y0 + H * 0.03, x0 + (x1 - x0) * 0.7, y1 + H * 0.03, x1, y1),
                                            stroke=mix("#546E7A", sky0, 0.3), width=s * 0.0012))
        if k == 2:                                               # solar field in rows
            rows = rng.randint(2, 3)
            x0 = rng.uniform(0.05, 0.35) * W
            ncol = rng.randint(4, 7)
            for r in range(rows):
                w = W * (0.055 + 0.01 * r)
                for i in range(ncol):
                    x = x0 + i * w * 1.2 + r * w * 0.3
                    if x > W * 0.97 or blocked(x, yf(x), W, H):
                        continue
                    _solar(doc, x, yf(x) + H * (0.03 + 0.07 * r), w, "#CFD8DC", rng.choice(["#1E5AA8", "#1F4E99", "#2563EB"]), layer=f"Solar {r}")
    for _ in range(rng.randint(3, 6)):                           # birds
        bx, by, bs = rng.uniform(0.2, 0.8) * W, rng.uniform(0.1, 0.3) * H, s * rng.uniform(0.008, 0.014)
        doc.add("Birds", Shape(Path().M(bx - bs, by).C(bx - bs * 0.5, by - bs * 0.6, bx - bs * 0.2, by - bs * 0.4, bx, by)
                               .C(bx + bs * 0.2, by - bs * 0.4, bx + bs * 0.5, by - bs * 0.6, bx + bs, by), stroke="#455A64", width=bs * 0.18))
    return doc, _info("energy", "Renewable Energy Landscape", ["wind turbines", "solar panels", "renewable energy", "green hills", "clean power"],
                      ["electricity", "alternative energy", "eco friendly", "climate", "landscape", "power plant"], greens[:2], sky0)


def planet(rng, W, H, pal):
    bg = rng.choice(["#F1F8E9", "#E8F5E9", "#FFFDE7", "#E0F2F1", "#10261A"])
    doc = Doc(W, H, bg)
    greens = _greens(rng, pal)
    cs = get().copy_space
    cx, cy = {"left": (0.7, 0.5), "right": (0.3, 0.5), "center": (0.75, 0.5), "top": (0.5, 0.64), "bottom": (0.5, 0.36)}.get(cs, (0.5, 0.5))
    cx, cy = cx * W, cy * H
    look = rng.choice(["branches", "world", "icons", "world"])
    R = S(min(W, H) * {"branches": 0.31, "world": 0.3, "icons": 0.25}[look])
    if look == "world":
        cy += R * 0.3
    ocean, landc = rng.choice(["#4FC3F7", "#29B6F6", "#4DD0E1"]), min(greens[:3], key=luminance)
    doc.add("Halo", Shape(circle(cx, cy, R * 1.42), fill=mix(bg, ocean, 0.12)))
    doc.add("Planet", Shape(circle(cx, cy, R), fill=ocean))
    lon0, lat0 = rng.choice([-95, -60, 15, 30, 80, 110]) + rng.uniform(-15, 15), rng.uniform(5, 30)   # a side with land on it
    n = 150                                                    # land as rounded horizontal runs: smooth coasts, no square pixels
    sl, cl = math.sin(math.radians(lat0)), math.cos(math.radians(lat0))
    cell = 2 * R / n
    for j in range(n):
        run = None
        for i in range(n + 1):
            on = False
            if i < n:
                x, y = (i + 0.5) / n * 2 - 1, (j + 0.5) / n * 2 - 1
                rho = math.hypot(x, y)
                if 0 < rho < 0.985:
                    c = math.asin(rho)
                    lat = math.degrees(math.asin(math.cos(c) * sl - y * math.sin(c) * cl / rho))
                    lon = (lon0 + math.degrees(math.atan2(x * math.sin(c), rho * math.cos(c) * cl + y * math.sin(c) * sl)) + 180) % 360 - 180
                    on = land(lon, lat)
            if on and run is None:
                run = i
            elif not on and run is not None:
                x0 = cx - R + run * cell
                doc.add("Land", Shape(rounded_rect(x0 - cell * 0.1, cy - R + j * cell - cell * 0.25, (i - run) * cell + cell * 0.2, cell * 1.5, cell * 0.6),
                                      fill=landc))
                run = None
    if look == "world":                                         # a little world: trees, turbines and solar on top of the globe
        ground = shade(landc, -0.1)
        for k in range(19):
            a = -math.pi / 2 + (k - 9) * 0.105 + rng.uniform(-0.02, 0.02)
            px, py = cx + math.cos(a) * R * 0.99, cy + math.sin(a) * R * 0.99
            ux, uy = math.cos(a), math.sin(a)
            kind = "turbine" if k in (3, 9, 15) else ("solar" if k in (6, 12) else "tree")
            if kind == "tree":
                h = R * rng.uniform(0.16, 0.26)
                doc.add("World", Shape(Path().M(px, py).L(px + ux * h * 0.6, py + uy * h * 0.6), stroke="#6D4C41", width=R * 0.02, cap="round"))
                doc.add("World", Shape(ellipse(px + ux * h * 0.85, py + uy * h * 0.85, h * 0.32, h * 0.45, rot=a + math.pi / 2),
                                       fill=greens[k % 3]))
            elif kind == "turbine":
                h = R * 0.6
                tx, ty = px + ux * h, py + uy * h
                doc.add("World", Shape(polygon([(px - uy * R * 0.02, py + ux * R * 0.02), (px + uy * R * 0.02, py - ux * R * 0.02),
                                                (tx + uy * R * 0.008, ty - ux * R * 0.008), (tx - uy * R * 0.008, ty + ux * R * 0.008)]),
                                       fill="#FFFFFF" if luminance(bg) < 0.5 else "#ECEFF1"))
                rot = rng.uniform(0, math.tau)
                for b in range(3):
                    ba = rot + b * math.tau / 3
                    doc.add("World", Shape(leaf(tx, ty, R * 0.3, ba, 0.2), fill="#FFFFFF" if luminance(bg) < 0.5 else "#CFD8DC"))
                doc.add("World", Shape(circle(tx, ty, R * 0.03), fill="#90A4AE"))
            else:
                w_, h_ = R * 0.22, R * 0.11
                c0 = (px + ux * R * 0.05, py + uy * R * 0.05)
                pts = [(c0[0] - uy * w_ / 2, c0[1] + ux * w_ / 2), (c0[0] + uy * w_ / 2, c0[1] - ux * w_ / 2),
                       (c0[0] + uy * w_ / 2 + ux * h_, c0[1] - ux * w_ / 2 + uy * h_), (c0[0] - uy * w_ / 2 + ux * h_, c0[1] + ux * w_ / 2 + uy * h_)]
                doc.add("World", Shape(Path().M(px, py).L(*c0), stroke="#78909C", width=R * 0.012))
                doc.add("World", Shape(polygon(pts), fill="#1E5AA8", stroke="#90CAF9", width=R * 0.006))
        doc.add("World", Shape(circle(cx, cy, R), stroke=ground, width=R * 0.02))
    elif look == "icons":                                       # a ring of eco icons on round badges
        kinds = ["recycle", "leaf", "bulb", "drop", "plug", "battery", "sun", "sprout"]
        rng.shuffle(kinds)
        n = 8
        for k in range(n):
            a = -math.pi / 2 + k * math.tau / n
            x, y = cx + math.cos(a) * R * 1.42, cy + math.sin(a) * R * 1.42
            col = greens[k % 3]
            doc.add("Icons", Shape(circle(x, y, R * 0.2), fill=col))
            _eco_icon(doc, kinds[k], x, y, R * 0.24, "#FFFFFF", col)
        doc.add("Ring", Shape(circle(cx, cy, R * 1.42), stroke=mix(greens[0], bg, 0.6), width=R * 0.012))
    # two leafy branches sweeping up round the lower half of the planet
    for side in (-1, 1) if look == "branches" else ():
        a0 = math.pi * 0.5 + side * 0.08
        stem = [(cx + math.cos(a0 + side * t * 1.45) * R * 1.17, cy + math.sin(a0 + side * t * 1.45) * R * 1.17) for t in [k / 16 for k in range(17)]]
        doc.add("Branches", Shape(smooth_open(stem), stroke=greens[0], width=R * 0.028, cap="round"))
        for k, (px, py) in enumerate(stem[1:]):
            out = math.atan2(py - cy, px - cx)
            size = R * 0.3 * (1 - k * 0.035)
            for sgn in (-1, 1):
                a = out + sgn * 0.75 + side * 0.55
                doc.add("Leaves", Shape(leaf(px, py, size * (0.85 if sgn < 0 else 1.0), a), fill=greens[(k + (sgn > 0)) % 3]))
        tx, ty = stem[-1]
        doc.add("Leaves", Shape(leaf(tx, ty, R * 0.16, math.atan2(ty - stem[-2][1], tx - stem[-2][0])), fill=greens[0]))
    if rng.random() < 0.6:
        for _ in range(count(20, 0, 200)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if blocked(x, y, W, H) or math.hypot(x - cx, y - cy) < R * 1.75:
                continue
            doc.add("Petals", Shape(leaf(x, y, R * rng.uniform(0.08, 0.14), rng.uniform(0, math.tau)), fill=mix(rng.choice(greens[:4]), bg, 0.3)))
    return doc, _info("planet", "Eco Planet Earth With Green Leaves", ["planet earth", "globe", "green leaves", "earth day", "save the planet"],
                      ["environment protection", "climate change", "ecology", "world environment day", "green"], [landc, ocean], bg)


def _eco_icon(doc, kind, x, y, s, col, bg):
    lw = s * 0.08
    L = "Icons"
    if kind == "recycle":
        for k in range(3):
            a = -math.pi / 2 + k * math.tau / 3
            pts = [(x + math.cos(a + t) * s * 0.42, y + math.sin(a + t) * s * 0.42) for t in [0.25 + 1.3 * q / 8 for q in range(9)]]
            doc.add(L, Shape(smooth_open(pts), stroke=col, width=lw, cap="round"))
            ex, ey = pts[-1]
            b = a + 1.55 + math.pi / 2
            doc.add(L, Shape(polygon([(ex + math.cos(b) * s * 0.14, ey + math.sin(b) * s * 0.14),
                                      (ex + math.cos(b + 2.3) * s * 0.11, ey + math.sin(b + 2.3) * s * 0.11),
                                      (ex + math.cos(b - 2.3) * s * 0.11, ey + math.sin(b - 2.3) * s * 0.11)]), fill=col))
    elif kind == "leaf":
        doc.add(L, Shape(leaf(x - s * 0.4, y + s * 0.4, s * 1.0, -math.pi / 4, 0.45), fill=col))
        doc.add(L, Shape(_leaf_vein(x - s * 0.4, y + s * 0.4, s * 1.0, -math.pi / 4), stroke=bg, width=lw * 0.6, cap="round"))
    elif kind == "bulb":
        doc.add(L, Shape(smooth_closed([(x, y - s * 0.5), (x + s * 0.35, y - s * 0.2), (x + s * 0.18, y + s * 0.18), (x - s * 0.18, y + s * 0.18),
                                        (x - s * 0.35, y - s * 0.2)], tension=0.8), stroke=col, width=lw))
        doc.add(L, Shape(rounded_rect(x - s * 0.15, y + s * 0.22, s * 0.3, s * 0.16, s * 0.04), fill=col))
        doc.add(L, Shape(leaf(x, y + s * 0.05, s * 0.35, -math.pi / 2 - 0.5, 0.45), fill=col))
    elif kind == "drop":
        doc.add(L, Shape(smooth_closed([(x, y - s * 0.5), (x + s * 0.32, y + s * 0.05), (x, y + s * 0.42), (x - s * 0.32, y + s * 0.05)],
                                       tension=0.9), fill=col))
        doc.add(L, Shape(smooth_open([(x + s * 0.15, y + s * 0.05), (x + s * 0.1, y + s * 0.22)]), stroke=bg, width=lw * 0.7, cap="round"))
    elif kind == "plug":
        doc.add(L, Shape(rounded_rect(x - s * 0.25, y - s * 0.2, s * 0.5, s * 0.35, s * 0.08), fill=col))
        for sx in (-1, 1):
            doc.add(L, Shape(polygon([(x + sx * s * 0.12, y - s * 0.2), (x + sx * s * 0.12, y - s * 0.45)], closed=False), stroke=col, width=lw, cap="round"))
        doc.add(L, Shape(smooth_open([(x, y + s * 0.15), (x, y + s * 0.3), (x + s * 0.25, y + s * 0.45)]), stroke=col, width=lw, cap="round"))
    elif kind == "battery":
        doc.add(L, Shape(rounded_rect(x - s * 0.4, y - s * 0.22, s * 0.75, s * 0.44, s * 0.08), stroke=col, width=lw))
        doc.add(L, Shape(rect(x + s * 0.36, y - s * 0.09, s * 0.08, s * 0.18), fill=col))
        doc.add(L, Shape(leaf(x - s * 0.22, y + s * 0.1, s * 0.4, -0.5, 0.45), fill=col))
    elif kind == "sun":
        doc.add(L, Shape(circle(x, y, s * 0.2), fill=col))
        for k in range(8):
            a = k * math.pi / 4
            doc.add(L, Shape(polygon([(x + math.cos(a) * s * 0.3, y + math.sin(a) * s * 0.3), (x + math.cos(a) * s * 0.42, y + math.sin(a) * s * 0.42)],
                                     closed=False), stroke=col, width=lw, cap="round"))
    else:   # sprout
        doc.add(L, Shape(smooth_open([(x, y + s * 0.4), (x, y - s * 0.05)]), stroke=col, width=lw, cap="round"))
        doc.add(L, Shape(leaf(x, y - s * 0.02, s * 0.42, -math.pi / 2 + 0.9, 0.45), fill=col))
        doc.add(L, Shape(leaf(x, y - s * 0.02, s * 0.42, -math.pi / 2 - 0.9, 0.45), fill=col))
        doc.add(L, Shape(ellipse(x, y + s * 0.42, s * 0.3, s * 0.07), fill=col))


def doodles(rng, W, H, pal):
    bg = rng.choice(["#F1F8E9", "#FFFFFF", "#E8F5E9", "#1B3A2B", "#FAF7EE"])
    doc = Doc(W, H, bg)
    greens = [g for g in _greens(rng, pal) if contrast(g, bg) > 1.8] or (["#A5D6A7", "#C5E1A5"] if luminance(bg) < 0.3 else GREENS)
    cell = S(min(W, H) * rng.uniform(0.11, 0.15))
    from .layout import points
    pts, tilt, _ = points(rng, W, H, cell, 400)
    kinds = ["recycle", "leaf", "bulb", "drop", "plug", "battery", "sun", "sprout"]
    for (x, y) in pts:
        _eco_icon(doc, rng.choice(kinds), x, y, cell * rng.uniform(0.55, 0.7), rng.choice(greens[:4]), bg)
    return doc, _info("doodles", "Eco Friendly Icons Pattern", ["eco icons", "recycle", "green energy", "leaf", "light bulb"],
                      ["zero waste", "renewable", "environment", "save energy", "organic", "go green"], greens[:2], bg)


def leafframe(rng, W, H, pal):
    from . import botan as B
    bg = rng.choice(["#FFFFFF", "#F6FBF2", "#FFFDF5", "#F0F7F4", "#F7F3EC"])
    doc = Doc(W, H, bg)
    greens = _greens(rng, pal)
    M = min(W, H)
    pen = lambda p_, fill=None, stroke=None, width=0, **kw: doc.add("Leaves", Shape(p_, fill=fill, stroke=stroke, width=width))   # noqa: E731
    corners = [(0, 0, math.pi / 4), (W, 0, 3 * math.pi / 4), (W, H, -3 * math.pi / 4), (0, H, -math.pi / 4)]
    pick = rng.choice([[0, 2], [1, 3], [0, 1, 2, 3], [0, 1, 2, 3]])
    for i in pick:
        cx, cy, a = corners[i]
        for k in range(rng.randint(7, 10)):                    # big leaves first, then sprigs and ferns on top
            aa = a + rng.uniform(-0.75, 0.75)
            L = M * rng.uniform(0.26, 0.42)
            d = M * rng.uniform(0.0, 0.1)
            col = rng.choice(greens[:5])
            B.leaf(pen, cx + math.cos(aa) * d, cy + math.sin(aa) * d, L, L * rng.uniform(0.35, 0.5), aa, col, bend=rng.uniform(-0.4, 0.4))
        for k in range(rng.randint(3, 5)):
            aa = a + rng.uniform(-0.6, 0.6)
            kind = rng.choice(["sprig", "sprig", "fern", "euc"])
            L = M * rng.uniform(0.42, 0.6)
            if kind == "sprig":
                B.sprig(pen, cx, cy, L, aa, greens[:4], rng, leaves=8, size=0.25)
            elif kind == "fern":
                B.fern(pen, cx, cy, L, aa, rng.choice(greens[:4]), rng)
            else:
                B.eucalyptus(pen, cx, cy, L * 0.8, aa, [mix(g, "#B9CBC6", 0.35) for g in greens[:3]], rng, n=8)
    if rng.random() < 0.5:                                     # a thin frame line
        m = M * 0.07
        doc.add("Frame", Shape(rect(m, m, W - 2 * m, H - 2 * m), stroke=mix(greens[0], bg, 0.4), width=M * 0.003))
    return doc, _info("leafframe", "Green Leaves Frame With Copy Space", ["leaves frame", "green leaves", "border", "copy space", "foliage"],
                      ["eco", "organic", "natural", "spring", "fresh", "banner"], greens[:2], bg)


GENERATORS = {"energy": energy, "planet": planet, "doodles": doodles, "leafframe": leafframe}
