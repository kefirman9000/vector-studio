"""More isometric scenes with lighting, for other categories: a snowy Christmas village corner, a camp site,
a concert stage, a kids' playground and a video game level made of blocks."""
import math

from .core import Shape, Path, polygon, circle, ellipse, star, smooth_open, shade, mix, luminance, rect
from .iso import Scene, P, _frame, _colors, GRASS, WALL
from .iso2 import LIGHTS, LIGHT_NAMES, _pick_light, _sky, _tint, _lamp, _flat_stroke, _people, _iinfo, GlowShape, _greens, _flowers

SNOW = "#F4F8FC"


def _glowify(it):
    """Mark the item's last shape as a light source, so the night tint leaves it bright."""
    layer, sh = it.shapes[-1]
    g = GlowShape(sh.path, sh.fill, sh.stroke, sh.width, sh.cap, sh.join, sh.evenodd)
    g._glow = True
    it.shapes[-1] = (layer, g)


def _snow_flakes(doc, rng, W, H, n=140, col="#FFFFFF"):
    s = min(W, H)
    for _ in range(n):
        sh = GlowShape(circle(rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.0015, 0.004)), fill=col)
        sh._glow = True
        doc.add("Snow", sh)


def _xmas_tree(sc, rng, u, v, h, lights=True, deco=True):
    it = sc.item(u - h * 0.35, v - h * 0.35, 0, u + h * 0.35, v + h * 0.35, h * 1.1)
    sc.box(u - h * 0.05, v - h * 0.05, 0, h * 0.1, h * 0.1, h * 0.15, "#6D4C41", "Trees", it=it)
    green = rng.choice(["#1B5E20", "#2E7D32", "#2F6B3A", "#245C3A"])
    tiers = 4
    for k in range(tiers):
        z0 = h * (0.12 + k * 0.2)
        w = h * (0.42 - k * 0.08)
        bx, by = P(u, v, z0)
        ax, ay = P(u, v, z0 + h * 0.38)
        it.add("Trees", Shape(polygon([(ax, ay), (bx - w, by), (bx, by + w * 0.3)]), fill=shade(green, 0.08)))
        it.add("Trees", Shape(polygon([(ax, ay), (bx + w, by), (bx, by + w * 0.3)]), fill=shade(green, -0.18)))
        it.add("Trees", Shape(polygon([(bx - w, by), (bx, by + w * 0.3), (bx + w, by), (bx + w * 0.6, by + w * 0.1), (bx, by + w * 0.22),
                                       (bx - w * 0.6, by + w * 0.1)]), fill=SNOW))
        if deco:
            for j in range(4):
                t = (j + 0.5) / 4
                x = bx - w * 0.85 + w * 1.7 * t
                y = by - h * 0.04 + abs(t - 0.5) * w * 0.2
                c = rng.choice(["#E53935", "#FDD835", "#42A5F5", "#FFFFFF", "#AB47BC"])
                sh = GlowShape(circle(x, y, h * 0.022), fill=c)
                sh._glow = lights
                it.add("Trees", sh)
    sx, sy = P(u, v, h * 1.02)
    sh = GlowShape(star(sx, sy, h * 0.07, h * 0.03, 5), fill="#FFD54F")
    sh._glow = True
    it.add("Trees", sh)
    return it


def _snowman(sc, u, v, s, scarf):
    it = sc.item(u - s * 0.4, v - s * 0.4, 0, u + s * 0.4, v + s * 0.4, s * 1.3)
    for z, r in ((s * 0.3, s * 0.36), (s * 0.78, s * 0.26), (s * 1.12, s * 0.18)):
        x, y = P(u, v, z)
        it.add("Snowman", Shape(circle(x, y, r), fill="#DCE6EF"))
        it.add("Snowman", Shape(circle(x - r * 0.12, y - r * 0.1, r * 0.88), fill="#FFFFFF"))
    x, y = P(u, v, s * 1.12)
    for dx in (-0.06, 0.06):
        it.add("Snowman", Shape(circle(x + dx * s, y - s * 0.03, s * 0.025), fill="#263238"))
    it.add("Snowman", Shape(polygon([(x, y + s * 0.01), (x + s * 0.18, y + s * 0.04), (x, y + s * 0.05)]), fill="#FB8C00"))
    sx, sy = P(u, v, s * 0.98)
    it.add("Snowman", Shape(ellipse(sx, sy, s * 0.2, s * 0.06), fill=scarf))
    it.add("Snowman", Shape(rect(sx + s * 0.05, sy, s * 0.07, s * 0.2), fill=scarf))
    hx, hy = P(u, v, s * 1.28)
    it.add("Snowman", Shape(rect(hx - s * 0.12, hy - s * 0.18, s * 0.24, s * 0.18), fill="#263238"))
    it.add("Snowman", Shape(ellipse(hx, hy, s * 0.2, s * 0.05), fill="#263238"))
    return it


def _gift(sc, u, v, d, col, rib):
    it = sc.box(u, v, 0, d, d, d * 0.8, col, "Gifts")
    sc.on_left(it, v + d, u + d * 0.42, 0, u + d * 0.58, d * 0.8, rib)
    sc.on_right(it, u + d, v + d * 0.42, 0, v + d * 0.58, d * 0.8, shade(rib, -0.15))
    sc.on_top(it, d * 0.8 + 0.001, u + d * 0.42, v, u + d * 0.58, v + d, rib)
    sc.on_top(it, d * 0.8 + 0.002, u, v + d * 0.42, u + d, v + d * 0.58, rib)
    x, y = P(u + d / 2, v + d / 2, d * 0.8)
    for s in (-1, 1):
        it.add("Gifts", Shape(ellipse(x + s * d * 0.14, y - d * 0.06, d * 0.14, d * 0.08, rot=s * 0.5), fill=rib))
    return it


def christmas(rng, W, H, pal, style="iso_christmas"):
    """A snowy corner at Christmas: a house hung with lights, a decorated tree, a snowman, gifts, lamp posts and
    falling snow, at night, dusk or on a bright winter day."""
    light = rng.choice(["night", "night", "dusk", "day", "golden"])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 10.0, 9.0
    g = sc.box(0, 0, -0.6, nu, nv, 0.6, SNOW, "Ground", left="#CBD6E2", right="#A9B8C9")
    sc.on_top(g, 0.001, 0, 6.2, nu, 7.4, "#9AA7B6", "Ground")                         # a cleared path
    night = light in ("night", "dusk")
    wall = rng.choice(["#B0503C", "#E9E1D3", "#7A4B3A", "#D8C3A5", "#5B6B7A"])
    roof = rng.choice(["#3E2723", "#263238", "#5D4037", "#37474F"])
    hu, hv, hw, hd, hh = 1.0, 1.0, 4.0, 3.2, 2.0
    hs = sc.box(hu, hv, 0, hw, hd, hh, wall, "House")
    win = "#FFE082" if night else "#B3E5FC"
    for k in range(3):
        sc.on_left(hs, hv + hd, hu + 0.4 + k * 1.2, 0.8, hu + 0.9 + k * 1.2, 1.5, win)
        if night:
            _glowify(hs)
    sc.on_left(hs, hv + hd, hu + 2.8, 0, hu + 3.5, 1.3, "#5D4037")
    for k in range(2):
        sc.on_right(hs, hu + hw, hv + 0.5 + k * 1.4, 0.8, hv + 1.1 + k * 1.4, 1.5, win)
        if night:
            _glowify(hs)
    sc.gable(hu, hv, hh, hw, hd, 1.3, roof, "u", it=hs)
    sc.gable(hu, hv, hh + 0.08, hw, hd, 1.3, SNOW, "u", it=hs, over=0.18)                # snow on the roof
    sc.box(hu + 0.6, hv + 0.6, hh + 0.4, 0.45, 0.45, 1.3, "#8D6E63", "House", it=hs, top=SNOW)
    # string lights along the eaves
    bulbs = ["#E53935", "#FDD835", "#43A047", "#42A5F5", "#FF7043"]
    for k in range(22):
        uu = hu - 0.1 + (hw + 0.2) * k / 21
        x, y = P(uu, hv + hd + 0.18, hh - 0.05 + 0.08 * math.sin(k * 1.3))
        sh = GlowShape(circle(x, y, 0.05), fill=bulbs[k % len(bulbs)])
        sh._glow = True
        hs.add("House", sh)
    for k in range(14):
        vv = hv - 0.1 + (hd + 0.2) * k / 13
        x, y = P(hu + hw + 0.18, vv, hh - 0.05 + 0.08 * math.sin(k * 1.1))
        sh = GlowShape(circle(x, y, 0.05), fill=bulbs[k % len(bulbs)])
        sh._glow = True
        hs.add("House", sh)
    # wreath on the door
    x, y = P(hu + 3.15, hv + hd, 1.0)
    hs.add("House", Shape(circle(x, y, 0.18), stroke="#2E7D32", width=0.09))
    hs.add("House", Shape(circle(x, y + 0.12, 0.05), fill="#E53935"))
    _xmas_tree(sc, rng, rng.uniform(6.8, 8.2), rng.uniform(1.8, 3.2), rng.uniform(2.6, 3.4), lights=night)
    for _ in range(rng.randint(3, 5)):
        _xmas_tree(sc, rng, rng.choice([0.5, nu - 0.5]), rng.uniform(0.5, nv - 0.5), rng.uniform(1.0, 1.6), lights=night, deco=rng.random() < 0.4)
    _snowman(sc, rng.uniform(5.5, 7.5), rng.uniform(4.3, 5.4), rng.uniform(0.9, 1.2), rng.choice(["#E53935", "#1E88E5", "#43A047"]))
    gc = acc[:3] + ["#E53935", "#1E88E5", "#8E24AA", "#43A047"]
    for k in range(rng.randint(3, 5)):
        _gift(sc, 7.0 + (k % 3) * 0.55, 3.6 + (k // 3) * 0.55, rng.uniform(0.35, 0.5), rng.choice(gc), rng.choice(["#FDD835", "#FFFFFF", "#E53935"]))
    for (u, v) in ((0.6, 6.0), (4.5, 6.0), (8.5, 6.0)):
        it = sc.box(u - 0.05, v - 0.05, 0, 0.1, 0.1, 1.8, "#263238", "Lamps")
        x, y = P(u, v, 1.9)
        it.add("Lamps", Shape(rect(x - 0.1, y - 0.15, 0.2, 0.25), fill="#37474F"))
        _lamp(it, x, y - 0.03, 0.08, "#FFF3C4" if night else "#ECEFF1")
    for k in range(2):        # candy canes by the path
        u = 2.0 + k * 2.4
        it = sc.item(u - 0.1, 5.9, 0, u + 0.2, 6.0, 1.0)
        pts = [P(u, 5.95, 0), P(u, 5.95, 0.8)] + [P(u + 0.15 - 0.15 * math.cos(t), 5.95, 0.8 + 0.15 * math.sin(t)) for t in [math.pi * i / 6 for i in range(7)]]
        it.add("Canes", Shape(polygon(pts, closed=False), stroke="#FFFFFF", width=0.09, cap="round"))
        it.add("Canes", Shape(polygon(pts, closed=False), stroke="#E53935", width=0.09, cap="butt", join="round"))
        for j in range(5):
            a, b = P(u, 5.95, 0.15 * j), P(u, 5.95, 0.15 * j + 0.07)
            it.add("Canes", Shape(Path().M(*a).L(*b), stroke="#FFFFFF", width=0.09))
    _people(sc, rng, [(rng.uniform(1, 9), rng.uniform(6.4, 7.2)) for _ in range(rng.randint(1, 3))], cols=["#C62828", "#1565C0", "#2E7D32"])
    sc.render(doc, box, fill=rng.choice([1.0, 1.0, 1.16]))
    _tint(doc, light)
    _snow_flakes(doc, rng, W, H, 160 if night else 90)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Christmas House in the Snow at {ln}", ["christmas house", "christmas tree", "snowman",
                       "string lights", "gifts", "snow"], ["christmas", "winter", "holiday", "xmas", "new year", "festive", "december",
                       "celebration", "snowfall", ln.lower()], [wall, "#2E7D32"], bg, ("Holidays", "Buildings/Landmarks"))


def camping(rng, W, H, pal, style="iso_camping"):
    """A camp site in the woods: tents, a campfire with logs, a camper van, a lake with a canoe and pine trees."""
    light = _pick_light(rng, [3, 2, 2, 1.5, 2, 1])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 10.0, 9.0
    grass = rng.choice(GRASS)
    g = sc.box(0, 0, -0.6, nu, nv, 0.6, grass, "Ground", left="#8D6E63", right="#6D4C41")
    lake = [(6.5 + 2.2 * math.cos(t) + 0.3 * math.sin(3 * t), 6.3 + 1.6 * math.sin(t), 0.002) for t in [math.tau * i / 40 for i in range(41)]]
    sc.quad(g, lake, "#4FC3F7", "Lake")
    sc.quad(g, [(6.5 + (u - 6.5) * 0.7, 6.3 + (v - 6.3) * 0.7, 0.003) for u, v, _ in lake], "#29B6F6", "Lake")
    cn = sc.item(6.0, 6.0, 0, 7.4, 6.4, 0.2)
    pts = [P(6.0, 6.2, 0.05), P(6.5, 6.4, 0.0), P(7.2, 6.4, 0.0), P(7.6, 6.2, 0.05), P(7.0, 6.05, 0.12), P(6.4, 6.05, 0.12)]
    cn.add("Lake", Shape(polygon(pts), fill=rng.choice(["#E65100", "#C62828", "#FDD835"])))
    night = light in ("night", "dusk")
    tents = acc[:2] + ["#FF7043", "#43A047", "#1E88E5", "#FDD835"]
    for (u, v) in rng.sample([(1.5, 1.5), (3.8, 1.2), (1.2, 4.0), (4.2, 3.6)], rng.randint(2, 3)):
        c = rng.choice(tents)
        it = sc.item(u, v, 0, u + 1.6, v + 1.3, 1.0)
        a, b, cc, d = P(u, v + 1.3, 0), P(u + 1.6, v + 1.3, 0), P(u + 1.6, v, 0), P(u, v, 0)
        ra, rb = P(u, v + 0.65, 1.0), P(u + 1.6, v + 0.65, 1.0)
        it.add("Tents", Shape(polygon([a, b, rb, ra]), fill=c))
        it.add("Tents", Shape(polygon([b, cc, rb]), fill=shade(c, -0.3)))
        door = [P(u + 1.6, v + 0.3, 0), P(u + 1.6, v + 1.0, 0), P(u + 1.6, v + 0.65, 0.75)]
        dsh = GlowShape(polygon(door), fill="#FFE082" if night else shade(c, -0.5))
        dsh._glow = night
        it.add("Tents", dsh)
    fu, fv = rng.uniform(5.0, 6.0), rng.uniform(2.5, 3.5)
    fire = sc.item(fu - 0.5, fv - 0.5, 0, fu + 0.5, fv + 0.5, 0.8)
    for k in range(7):
        a = k / 7 * math.tau
        x, y = P(fu + 0.4 * math.cos(a), fv + 0.4 * math.sin(a), 0)
        fire.add("Fire", Shape(ellipse(x, y, 0.1, 0.06), fill="#90A4AE"))
    for k in range(3):
        a = k / 3 * math.pi
        p0, p1 = P(fu - 0.3 * math.cos(a), fv - 0.3 * math.sin(a), 0.05), P(fu + 0.3 * math.cos(a), fv + 0.3 * math.sin(a), 0.05)
        fire.add("Fire", Shape(Path().M(*p0).L(*p1), stroke="#6D4C41", width=0.1, cap="round"))
    x, y = P(fu, fv, 0.05)
    for c, k in (("#FF6F00", 1.0), ("#FFB300", 0.7), ("#FFF59D", 0.4)):
        sh = GlowShape(polygon([(x - 0.22 * k, y), (x - 0.05 * k, y - 0.55 * k), (x, y - 0.75 * k), (x + 0.08 * k, y - 0.5 * k), (x + 0.22 * k, y)]), fill=c)
        sh._glow = True
        fire.add("Fire", sh)
    for (du, dv) in ((-0.9, 0), (0.9, 0.2)):
        sc.box(fu + du - 0.35, fv + dv - 0.12, 0, 0.7, 0.24, 0.22, "#8D6E63", "Fire")
    vu, vv = rng.uniform(1.0, 2.5), rng.uniform(6.0, 7.0)
    van = sc.box(vu, vv, 0.15, 2.2, 1.0, 1.0, rng.choice(["#F5F5F5", "#FFE0B2", "#B2EBF2"]), "Van")
    sc.on_left(van, vv + 1.0, vu, 0.15, vu + 2.2, 0.55, rng.choice(acc[:2] + ["#FF7043"]))
    sc.on_left(van, vv + 1.0, vu + 0.2, 0.7, vu + 1.4, 1.0, "#FFE082" if night else "#B3E5FC")
    if night:
        _glowify(van)
    sc.on_right(van, vu + 2.2, vv + 0.15, 0.6, vv + 0.85, 1.05, "#B3E5FC")
    for wu in (vu + 0.45, vu + 1.75):
        x, y = P(wu, vv + 1.0, 0.15)
        van.add("Van", Shape(ellipse(x, y, 0.17, 0.2), fill="#212121"))
    # a jetty, stones and reeds at the lake, a table, a path and lights between the trees
    jt = sc.box(4.1, 6.5, 0.05, 1.5, 0.45, 0.08, "#A1744E", "Lake")
    for q in range(6):
        sc.on_top(jt, 0.131, 4.1 + 0.25 * q + 0.2, 6.5, 4.1 + 0.25 * q + 0.22, 6.95, "#6D4C41", "Lake")
    for q in range(26):
        a = math.tau * q / 26 + rng.uniform(-0.08, 0.08)
        u, v = 6.5 + 2.32 * math.cos(a) + 0.3 * math.sin(3 * a), 6.3 + 1.72 * math.sin(a)
        if rng.random() < 0.7 and not (u < 4.9 and 6.3 < v < 7.1):
            st = sc.item(u - 0.08, v - 0.08, 0, u + 0.08, v + 0.08, 0.1)
            x, y = P(u, v, 0.03)
            r = rng.uniform(0.06, 0.13)
            st.add("Lake", Shape(ellipse(x, y, r, r * 0.66), fill="#90A4AE"))
            st.add("Lake", Shape(ellipse(x - r * 0.2, y - r * 0.2, r * 0.62, r * 0.36), fill="#CFD8DC"))
    path = [(vu + 2.6 + (fu - vu - 2.6) * t + 0.35 * math.sin(3 * t), vv + 0.4 + (fv - vv + 0.4) * t, 0.0015) for t in (q / 14 for q in range(15))]
    _flat_stroke(g, path, "#D7B98A", 0.38, "Ground")
    tu, tv = 8.4, 1.9
    tb = sc.box(tu, tv, 0.36, 1.1, 0.5, 0.07, "#B07B4F", "Table")
    for dv in (-0.3, 0.62):
        sc.box(tu, tv + dv, 0.18, 1.1, 0.18, 0.05, "#8D6E63", "Table")
    for q, c in ((0.25, "#E53935"), (0.55, "#FFFFFF"), (0.85, "#FDD835")):
        x, y = P(tu + q, tv + 0.25, 0.44)
        tb.add("Table", Shape(ellipse(x, y, 0.06, 0.04), fill=c))
    lp = [(0.9, 0.7), (3.4, 0.55), (6.1, 0.8)]
    for a, b in zip(lp, lp[1:]):                                              # a string of lights
        it = sc.item(a[0], a[1], 1.0, b[0], b[1], 1.7)
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 1.6 - 0.9 * t * (1 - t)) for t in (q / 14 for q in range(15))]
        _flat_stroke(it, pts, "#3E2723", 0.02, "Lights")
        for q in range(1, 14, 2):
            x, y = P(*pts[q])
            sh = GlowShape(circle(x, y + 0.05, 0.055), fill=["#FFE082", "#FFAB91", "#B2EBF2"][q % 3])
            sh._glow = True
            it.add("Lights", sh)
    for u, v in lp:
        sc.box(u - 0.03, v - 0.03, 0, 0.06, 0.06, 1.62, "#6D4C41", "Lights")

    def free(u, v):
        if (u - 6.5) ** 2 / 6 + (v - 6.3) ** 2 / 3.4 < 1.35 or abs(u - fu) + abs(v - fv) < 1.5 or (vu - 0.5 < u < vu + 2.7 and vv - 0.4 < v < vv + 1.4):
            return False
        if 0.9 < u < 6.2 and 0.8 < v < 5.2 or (tu - 0.4 < u < tu + 1.5 and tv - 0.6 < v < tv + 1.1):
            return False
        return min(math.dist((u, v), q[:2]) for q in path) > 0.5
    _flowers(sc, g, rng, nu, nv, free, 90)
    _greens(sc, rng, nu, nv, free, rng.randint(26, 36), ("pine", "pine", "pine", "bush"), (1.2, 2.3))
    _people(sc, rng, [(fu + 0.85 * math.cos(a), fv + 0.85 * math.sin(a)) for a in (0.5, 2.2, 4.0)] + [(5.2, 6.72), (tu + 0.4, tv + 0.95), (vu + 1.2, vv + 1.4)], size=1.6)
    sc.render(doc, box, fill=rng.choice([0.98, 1.2, 1.3]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Camp Site in the Woods at {ln}", ["tents", "campfire", "camper van", "lake", "pine trees", "canoe"],
                       ["camping", "outdoor", "adventure", "nature", "travel", "summer", "hiking", "forest", ln.lower()],
                       [grass, tents[0]], bg, ("Nature", "Holidays"))


def concert(rng, W, H, pal, style="iso_concert"):
    """A concert stage: truss with lights, speaker stacks, instruments, a crowd and light beams."""
    light = rng.choice(["night", "night", "dusk", "sunset"])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 11.0, 9.0
    g = sc.box(0, 0, -0.5, nu, nv, 0.5, "#4E5A3C" if rng.random() < 0.5 else "#5B6573", "Ground")
    stage = sc.box(1.5, 0.8, 0, 8.0, 3.6, 0.8, "#263238", "Stage", top="#37474F")
    beams = acc[:3] + ["#E040FB", "#00E5FF", "#FFEA00", "#FF3D00"]
    tr = sc.item(1.5, 0.8, 0.8, 9.5, 1.0, 4.4)
    for u in (1.6, 9.4):
        _flat_stroke(tr, [(u, 0.9, 0.8), (u, 0.9, 4.2)], "#B0BEC5", 0.1)
    _flat_stroke(tr, [(1.6, 0.9, 4.2), (9.4, 0.9, 4.2)], "#B0BEC5", 0.12)
    for k in range(int(7.8 / 0.4)):
        _flat_stroke(tr, [(1.6 + k * 0.4, 0.9, 4.05), (1.8 + k * 0.4, 0.9, 4.35)], "#78909C", 0.03)
    for k in range(7):                      # lights on the truss and their beams on the stage
        u = 2.2 + k * 1.1
        c = rng.choice(beams)
        x, y = P(u, 0.95, 4.05)
        tx, ty = P(u + rng.uniform(-0.8, 0.8), 3.5, 0.8)
        b = GlowShape(polygon([(x - 0.08, y), (x + 0.08, y), (tx + 0.6, ty), (tx - 0.6, ty)]), fill=mix(c, bg, 0.72))
        b._glow = True
        sc.flat.append(("Beams", b))
        sc.box(u - 0.15, 0.85, 3.85, 0.3, 0.3, 0.25, "#212121", "Truss", it=tr)
        _lamp(tr, x, y + 0.05, 0.1, c)
    sc.box(2.2, 0.9, 0.8, 6.6, 0.15, 2.6, rng.choice(beams), "Screen", top="#111111")
    for u in (1.7, 8.6):
        sp = sc.box(u, 3.2, 0.8, 0.7, 0.7, 1.6, "#1C1C1C", "Speakers")
        for z in (1.1, 1.75):
            x, y = P(u + 0.35, 3.9, z)
            sp.add("Speakers", Shape(ellipse(x, y, 0.2, 0.22), fill="#424242"))
    dr = sc.cyl(5.5, 2.2, 0.8, 0.45, 0.4, "#E0E0E0", "Drums", top="#FAFAFA")
    sc.cyl(4.7, 2.5, 0.8, 0.25, 0.5, "#E0E0E0", "Drums", top="#FAFAFA")
    sc.cyl(6.3, 2.5, 0.8, 0.25, 0.5, "#E0E0E0", "Drums", top="#FAFAFA")
    del dr
    for (u, v, c) in ((3.4, 3.2, "#E53935"), (7.4, 3.2, "#1E88E5"), (5.5, 3.6, "#FDD835")):
        _people(sc, rng, [(u, v)], z=0.8, cols=[c])
    crowd = [(rng.uniform(1.2, 9.8), rng.uniform(5.0, 8.5)) for _ in range(rng.randint(90, 130))]
    _people(sc, rng, crowd, size=1.15, cols=["#263238", "#37474F", "#455A64", "#4E342E"] + beams[:2])
    for (u, v) in crowd[:12]:               # raised hands / phone lights
        x, y = P(u, v, 0.35)
        sh = GlowShape(circle(x, y, 0.03), fill="#FFF59D")
        sh._glow = True
        sc.flat.append(("Crowd", sh))
    sc.render(doc, box, fill=rng.choice([1.0, 1.0, 1.16]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Concert Stage with Crowd at {ln}", ["concert stage", "stage lights", "speakers", "drum kit",
                       "crowd", "light beams"], ["music", "festival", "live music", "concert", "band", "party", "event", "night life", ln.lower()],
                       beams[:2], bg, ("The Arts", "People"))


def playground(rng, W, H, pal, style="iso_playground"):
    """A park playground: slide, swings, seesaw, sandpit, climbing frame, benches and trees."""
    light = _pick_light(rng, [5, 2, 1.5, 0.3, 0.3, 1])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 10.0, 9.0
    grass = rng.choice(GRASS)
    g = sc.box(0, 0, -0.5, nu, nv, 0.5, grass, "Ground", left="#8D6E63", right="#6D4C41")
    soft = rng.choice(["#EF9A9A", "#90CAF9", "#FFCC80", "#CE93D8"])
    sc.on_top(g, 0.001, 1.0, 1.0, 8.5, 7.0, soft, "Ground")
    cols = acc[:3] + ["#E53935", "#FDD835", "#1E88E5", "#43A047", "#FB8C00"]
    # slide tower
    su, sv = 1.8, 1.8
    tw = sc.box(su, sv, 0, 1.2, 1.2, 1.6, rng.choice(cols), "Slide")
    sc.gable(su, sv, 1.6, 1.2, 1.2, 0.7, rng.choice(cols), "u", it=tw)
    sl = sc.item(su + 1.2, sv + 0.3, 0, su + 3.4, sv + 0.9, 1.6)
    c = rng.choice(cols)
    sl.add("Slide", Shape(polygon([P(su + 1.2, sv + 0.3, 1.5), P(su + 1.2, sv + 0.9, 1.5), P(su + 3.4, sv + 0.9, 0.1), P(su + 3.4, sv + 0.3, 0.1)]), fill=c))
    sl.add("Slide", Shape(polygon([P(su + 1.2, sv + 0.9, 1.5), P(su + 3.4, sv + 0.9, 0.1), P(su + 3.4, sv + 0.9, 0.0), P(su + 1.2, sv + 0.9, 1.35)]), fill=shade(c, -0.3)))
    # swings
    wu, wv = 5.2, 1.5
    fr = sc.item(wu, wv, 0, wu + 2.6, wv + 0.9, 2.0)
    for u in (wu, wu + 2.6):
        _flat_stroke(fr, [(u, wv, 0), (u, wv + 0.45, 2.0), (u, wv + 0.9, 0)], "#546E7A", 0.08)
    _flat_stroke(fr, [(wu, wv + 0.45, 2.0), (wu + 2.6, wv + 0.45, 2.0)], "#546E7A", 0.08)
    for k in range(2):
        u = wu + 0.8 + k * 1.0
        sw = sc.item(u - 0.25, wv + 0.3, 0.45, u + 0.25, wv + 0.6, 2.0)
        _flat_stroke(sw, [(u - 0.2, wv + 0.45, 2.0), (u - 0.2, wv + 0.45, 0.5)], "#90A4AE", 0.025)
        _flat_stroke(sw, [(u + 0.2, wv + 0.45, 2.0), (u + 0.2, wv + 0.45, 0.5)], "#90A4AE", 0.025)
        sc.box(u - 0.25, wv + 0.32, 0.45, 0.5, 0.26, 0.06, rng.choice(cols), "Swings", it=sw)
    # seesaw, sandpit, climbing dome, benches, trees
    ss = sc.box(5.0, 4.5, 0, 0.2, 0.2, 0.35, "#546E7A", "Seesaw")
    a = rng.uniform(-0.25, 0.25)
    sc.quad(ss, [(4.0, 4.5, 0.35 + a), (6.2, 4.5, 0.35 - a), (6.2, 4.7, 0.35 - a), (4.0, 4.7, 0.35 + a)], rng.choice(cols), "Seesaw")
    sp = sc.box(1.6, 4.6, 0, 2.2, 2.0, 0.25, "#A1887F", "Sandpit", top="#F3D9A4")
    sc.cyl(2.3, 5.4, 0.25, 0.2, 0.25, rng.choice(cols), "Sandpit")
    del sp
    du, dv, dr = 7.2, 4.6, 0.9
    dm = sc.item(du - dr, dv - dr, 0, du + dr, dv + dr, dr)
    x0, y0 = P(du, dv, 0)
    for k in range(5):
        a = math.pi * k / 4
        pts = [P(du + dr * math.cos(a) * math.cos(t), dv + dr * math.sin(a) * math.cos(t), dr * math.sin(t)) for t in [math.pi * i / 12 for i in range(13)]]
        dm.add("Dome", Shape(polygon(pts, closed=False), stroke=rng.choice(cols), width=0.07))
    for k in range(1, 4):
        z = dr * k / 4
        rr = math.sqrt(dr * dr - z * z)
        pts = [P(du + rr * math.cos(t), dv + rr * math.sin(t), z) for t in [math.tau * i / 24 for i in range(25)]]
        dm.add("Dome", Shape(polygon(pts, closed=False), stroke="#78909C", width=0.05))
    del x0, y0
    for (u, v) in ((0.4, 7.4), (8.8, 7.5)):
        b = sc.box(u, v, 0.3, 1.0, 0.35, 0.08, "#8D6E63", "Benches")
        sc.box(u, v, 0.38, 1.0, 0.06, 0.35, "#795548", "Benches", it=b)
    for (u, v) in ((0.5, 0.5), (9.4, 0.6), (9.4, 3.8), (0.5, 3.4), (4.8, 8.4)):
        sc.tree(u, v, 0, rng.uniform(1.2, 1.7), rng.choice(GRASS + ["#2E7D32"]), rng.choice(["round", "round", "pine"]))
    # painted ground: big discs, a hopscotch and stepping stones
    for u, v, r, c in ((2.6, 2.9, 1.3, shade(soft, 0.14)), (7.2, 4.6, 1.35, shade(soft, 0.14)), (7.2, 4.6, 0.95, shade(soft, 0.26)), (5.0, 6.9, 0.8, shade(soft, -0.1))):
        sc.quad(g, [(u + r * math.cos(math.tau * q / 48), v + r * math.sin(math.tau * q / 48), 0.0015) for q in range(48)], c, "Ground")
    for q in range(7):
        for w in ((0,) if q % 3 != 1 else (-0.18, 0.18)):
            sc.on_top(g, 0.002, 6.3 + q * 0.36, 7.0 + w, 6.63 + q * 0.36, 7.33 + w, ["#FFFFFF", "#FFE066", "#7FD8F7", "#FF9EBB"][q % 4], "Ground")
    # rubber animals on springs, a roundabout, a basketball hoop, a kite, a blanket, balls
    for u, v in ((4.3, 7.0), (5.1, 7.4)):
        c = rng.choice(cols)
        r = sc.box(u, v, 0, 0.1, 0.1, 0.22, "#78909C", "Rider")
        sc.box(u - 0.22, v - 0.05, 0.22, 0.56, 0.2, 0.2, c, "Rider", it=r)
        sc.box(u + 0.2, v - 0.02, 0.4, 0.17, 0.15, 0.2, shade(c, 0.12), "Rider", it=r)
    rd = sc.cyl(4.7, 2.9 + 0.35, 0, 0.62, 0.1, rng.choice(cols), "Roundabout", top=shade(rng.choice(cols), 0.1))
    x, y = P(4.7, 3.25, 0.1)
    for q in range(3):
        a = math.tau * q / 3 + 0.4
        p1 = (4.7 + 0.5 * math.cos(a), 3.25 + 0.5 * math.sin(a))
        _flat_stroke(rd, [(4.7, 3.25, 0.1), (4.7, 3.25, 0.5), (p1[0], p1[1], 0.5), (p1[0], p1[1], 0.1)], "#ECEFF1", 0.05, "Roundabout")
    hp = sc.box(8.75, 5.6, 0, 0.1, 0.1, 1.5, "#546E7A", "Hoop")
    sc.box(8.66, 5.25, 1.3, 0.06, 0.8, 0.55, "#FFFFFF", "Hoop", it=hp)
    x, y = P(8.45, 5.65, 1.4)
    hp.add("Hoop", Shape(ellipse(x, y, 0.2, 0.11), stroke="#E65100", width=0.045))
    bl = [(0.3 + 0.0, 5.4), (1.3, 5.4), (1.3, 6.6), (0.3, 6.6)]
    sc.quad(g, [(u, v, 0.003) for u, v in bl], "#E53935", "Ground")
    for q in range(1, 5, 2):
        sc.on_top(g, 0.004, 0.3 + q * 0.2, 5.4, 0.3 + (q + 1) * 0.2, 6.6, "#FFFFFF", "Ground")
    bk = sc.box(0.55, 5.8, 0.003, 0.35, 0.25, 0.2, "#C58B4E", "Picnic")
    del bk
    for u, v in ((3.6, 7.6), (6.1, 6.2), (4.2, 4.0)):
        it = sc.item(u - 0.12, v - 0.12, 0, u + 0.12, v + 0.12, 0.24)
        x, y = P(u, v, 0.12)
        c = rng.choice(cols)
        it.add("Balls", Shape(circle(x, y, 0.13), fill=shade(c, -0.12)))
        it.add("Balls", Shape(circle(x - 0.025, y - 0.025, 0.1), fill=c))
        it.add("Balls", Shape(circle(x - 0.05, y - 0.055, 0.03), fill="#FFFFFF"))
    # a low fence round the park with an opening in front
    for u0, v0, u1, v1 in ((0.12, 0.12, nu - 0.12, 0.12), (0.12, 0.12, 0.12, nv - 0.12), (nu - 0.12, 0.12, nu - 0.12, nv - 0.12), (0.12, nv - 0.12, 3.6, nv - 0.12), (5.6, nv - 0.12, nu - 0.12, nv - 0.12)):
        n = max(2, int(max(u1 - u0, v1 - v0) / 0.42))
        for q in range(n):
            a, b = (u0 + (u1 - u0) * q / n, v0 + (v1 - v0) * q / n), (u0 + (u1 - u0) * (q + 1) / n, v0 + (v1 - v0) * (q + 1) / n)
            it = sc.item(a[0], a[1], 0, b[0] + 0.01, b[1] + 0.01, 0.36)
            for z in (0.14, 0.28):
                _flat_stroke(it, [(a[0], a[1], z), (b[0], b[1], z)], "#FFFFFF", 0.045, "Fence")
            _flat_stroke(it, [(a[0], a[1], 0), (a[0], a[1], 0.36)], "#FFFFFF", 0.06, "Fence")
    sc.on_top(g, 0.0012, 3.8, 8.0, 5.4, nv, "#E8D3A8", "Ground")
    free = lambda u, v: not (0.8 < u < 9.0 and 0.8 < v < 8.1) and not (3.3 < u < 5.9 and v > 7.5) and not (u < 1.6 and 5.1 < v < 8.2)
    _flowers(sc, g, rng, nu, nv, free, 120)
    _greens(sc, rng, nu, nv, free, rng.randint(16, 22), tall=(1.2, 1.9))
    kids = [(rng.uniform(1.5, 8.6), rng.uniform(1.5, 7.6)) for _ in range(rng.randint(9, 13))]
    kids = [q for q in kids if not (1.6 < q[0] < 5.4 and 1.6 < q[1] < 3.2)] + [(2.4, 5.0), (3.2, 5.9), (4.6, 8.5)]
    _people(sc, rng, kids, cols=cols, size=1.35)
    sc.render(doc, box, fill=rng.choice([0.98, 1.2, 1.3]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Kids Playground in the Park at {ln}", ["playground", "slide", "swings", "seesaw", "sandpit",
                       "climbing dome"], ["kids", "children", "park", "play", "family", "school", "summer", "outdoor", ln.lower()],
                       [soft, cols[0]], bg, ("People", "Parks/Outdoor"))


def game_level(rng, W, H, pal, style="iso_game_level"):
    """A video game level on floating blocks: grass and stone tiles at different heights, coins, gems, a treasure
    chest, crates, a portal and a little hero; no characters from real games."""
    light = _pick_light(rng, [3, 1.5, 2, 1.5, 2, 1])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    theme = rng.choice(["grass", "snow", "desert", "lava", "candy"])
    top, side = {"grass": ("#7CC67A", "#8D6E63"), "snow": ("#F4F8FC", "#90A4AE"), "desert": ("#F3C77B", "#C98E4B"),
                 "lava": ("#5D4037", "#3E2723"), "candy": ("#F8BBD0", "#CE93D8")}[theme]
    n = 7
    hmap = {}
    for i in range(n):
        for j in range(n):
            if rng.random() < 0.82 or (i, j) in ((0, 0), (n - 1, n - 1)):
                hmap[(i, j)] = rng.choice([0, 0, 1, 1, 2]) * 0.5
    for (i, j), h in hmap.items():
        it = sc.box(i, j, -1.0, 1.0, 1.0, 1.0 + h, shade(side, -0.05 * ((i + j) % 2)), "Blocks",
                    top=shade(top, 0.04 * ((i + j) % 2)), left=shade(side, -0.1), right=shade(side, -0.3))
        if theme == "lava" and rng.random() < 0.25:
            sc.on_top(it, h + 0.001, i + 0.15, j + 0.15, i + 0.85, j + 0.85, "#FF6D00", "Blocks")
    spots = list(hmap.items())
    rng.shuffle(spots)
    coin = "#FFD54F"
    for (i, j), h in spots[:8]:
        for k in range(rng.randint(1, 3)):
            x, y = P(i + 0.5, j + 0.5, h + 0.35 + k * 0.35)
            it = sc.item(i + 0.4, j + 0.4, h, i + 0.6, j + 0.6, h + 1.2)
            it.add("Items", Shape(ellipse(x, y, 0.1, 0.14), fill=shade(coin, -0.25)))
            it.add("Items", Shape(ellipse(x + 0.02, y, 0.08, 0.13), fill=coin))
    for (i, j), h in spots[8:11]:
        sc.box(i + 0.2, j + 0.2, h, 0.6, 0.6, 0.6, "#A1887F", "Crates", top="#BCAAA4")
    (ci, cj), ch = spots[11]
    chest = sc.box(ci + 0.2, cj + 0.25, ch, 0.6, 0.45, 0.35, "#8D6E63", "Chest")
    sc.box(ci + 0.2, cj + 0.25, ch + 0.35, 0.6, 0.45, 0.15, "#6D4C41", "Chest", it=chest)
    sc.on_left(chest, cj + 0.7, ci + 0.45, ch + 0.25, ci + 0.55, ch + 0.4, "#FFD54F")
    for (i, j), h in spots[12:15]:
        x, y = P(i + 0.5, j + 0.5, h + 0.5)
        it = sc.item(i + 0.4, j + 0.4, h, i + 0.6, j + 0.6, h + 0.8)
        gc = rng.choice(["#E040FB", "#00E5FF", "#76FF03", "#FF1744"])
        it.add("Items", Shape(polygon([(x, y - 0.22), (x + 0.14, y - 0.05), (x, y + 0.2), (x - 0.14, y - 0.05)]), fill=gc))
        it.add("Items", Shape(polygon([(x, y - 0.22), (x + 0.14, y - 0.05), (x, y - 0.02)]), fill=mix(gc, "#FFFFFF", 0.5)))
    (pi_, pj), ph = spots[15]
    pt = sc.item(pi_, pj + 0.4, ph, pi_ + 1, pj + 0.6, ph + 1.6)
    ring = [P(pi_ + 0.5 + 0.4 * math.cos(t), pj + 0.5, ph + 0.75 + 0.6 * math.sin(t)) for t in [math.tau * i / 30 for i in range(31)]]
    pc = rng.choice(["#7C4DFF", "#00E5FF", "#FF4081"])
    gl = GlowShape(polygon(ring), fill=mix(pc, "#FFFFFF", 0.4))
    gl._glow = True
    pt.add("Portal", gl)
    pt.add("Portal", Shape(polygon(ring), stroke="#455A64", width=0.12))
    (hi, hj), hh = spots[16]
    hero = sc.box(hi + 0.4, hj + 0.4, hh, 0.2, 0.2, 0.3, rng.choice(acc[:2] + ["#1E88E5"]), "Hero")
    sc.box(hi + 0.42, hj + 0.42, hh + 0.3, 0.16, 0.16, 0.16, "#FFDBAC", "Hero", it=hero)
    sc.box(hi + 0.4, hj + 0.4, hh + 0.46, 0.2, 0.2, 0.06, "#E53935", "Hero", it=hero)
    for (i, j), h in spots[17:22]:
        if theme in ("grass", "candy"):
            sc.tree(i + 0.5, j + 0.5, h, 0.9, "#43A047" if theme == "grass" else "#F06292", "round")
        elif theme == "snow":
            sc.tree(i + 0.5, j + 0.5, h, 1.0, "#2E7D32", "pine")
        elif theme == "desert":
            it = sc.box(i + 0.42, j + 0.42, h, 0.16, 0.16, 0.8, "#689F38", "Cactus")
            sc.box(i + 0.25, j + 0.42, h + 0.35, 0.17, 0.16, 0.12, "#689F38", "Cactus", it=it)
            sc.box(i + 0.25, j + 0.42, h + 0.35, 0.1, 0.16, 0.35, "#689F38", "Cactus", it=it)
    sc.render(doc, box, fill=rng.choice([1.0, 1.0, 1.16]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    tn = {"grass": "Grassland", "snow": "Snow", "desert": "Desert", "lava": "Lava", "candy": "Candy"}[theme]
    return doc, _iinfo(style, f"Isometric {tn} Game Level with Coins and Treasure", ["game level", "blocks", "coins", "treasure chest",
                       "portal", "gems"], ["video game", "gaming", "platformer", "adventure", "level design", "game asset", "fantasy", "rpg"],
                       [top, side], bg, ("Technology", "Arts"))


STYLES = {"iso_christmas": "Christmas house in the snow (isometric)", "iso_camping": "Camp site (isometric)",
          "iso_concert": "Concert stage (isometric)", "iso_playground": "Kids playground (isometric)",
          "iso_game_level": "Video game level (isometric)"}
GENERATORS = {"iso_christmas": christmas, "iso_camping": camping, "iso_concert": concert, "iso_playground": playground,
              "iso_game_level": game_level}
