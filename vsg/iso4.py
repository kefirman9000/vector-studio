"""Isometric scenes, batch two: a haunted Halloween house, a ski slope with a lodge and lift, a harbour with ships and
cranes, a moon base, and a science laboratory. Same lighting presets as the other isometric scenes."""
import math

from .core import Shape, Path, polygon, circle, ellipse, star, smooth_open, smooth_closed, shade, mix, luminance, rect
from .iso import Scene, P, _frame, _colors, GRASS, WALL
from .iso2 import LIGHTS, LIGHT_NAMES, _pick_light, _sky, _tint, _lamp, _flat_stroke, _people, _iinfo, GlowShape
from .iso3 import _glowify, _snow_flakes, SNOW


def _glow(it, shape, layer="Scene"):
    g = GlowShape(shape.path, shape.fill, shape.stroke, shape.width, shape.cap, shape.join, shape.evenodd)
    g._glow = True
    it.add(layer, g)
    return g


def _pumpkin(sc, u, v, r, lit):
    it = sc.item(u - r, v - r, 0, u + r, v + r, r * 1.6)
    x, y = P(u, v, r * 0.7)
    for dx, k in ((-0.45, -0.12), (0.45, -0.25), (0, 0)):
        it.add("Pumpkins", Shape(ellipse(x + dx * r, y, r * 0.62, r * 0.7), fill=shade("#F57C00", k)))
    it.add("Pumpkins", Shape(rect(x - r * 0.08, y - r * 0.95, r * 0.16, r * 0.3), fill="#5D4037"))
    face = "#FFD54F" if lit else "#4E342E"
    for sx in (-1, 1):
        sh = Shape(polygon([(x + sx * r * 0.32, y - r * 0.25), (x + sx * r * 0.12, y - r * 0.05), (x + sx * r * 0.42, y - r * 0.02)]), fill=face)
        _glow(it, sh, "Pumpkins") if lit else it.add("Pumpkins", sh)
    m = Shape(polygon([(x - r * 0.4, y + r * 0.15), (x - r * 0.2, y + r * 0.25), (x - r * 0.05, y + r * 0.15), (x + r * 0.1, y + r * 0.28),
                       (x + r * 0.25, y + r * 0.15), (x + r * 0.4, y + r * 0.2), (x + r * 0.2, y + r * 0.42), (x - r * 0.2, y + r * 0.42)]), fill=face)
    _glow(it, m, "Pumpkins") if lit else it.add("Pumpkins", m)
    return it


def halloween(rng, W, H, pal, style="iso_halloween"):
    light = rng.choice(["night", "night", "dusk", "sunset"])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 10.0, 9.0
    grass = rng.choice(["#4E6B3A", "#5B6B3A", "#3E5A40"])
    g = sc.box(0, 0, -0.6, nu, nv, 0.6, grass, "Ground", left="#5D4037", right="#4E342E")
    sc.on_top(g, 0.001, 4.2, 4.0, 5.0, nv, "#8D8D8D", "Ground")                     # path to the door
    wall = rng.choice(["#5E4B6B", "#4A4E69", "#6B4E4E", "#3D3D50"])
    roof = rng.choice(["#2B2238", "#1F1B2E", "#3B2B2B"])
    hs = sc.box(2.5, 1.0, 0, 4.2, 3.0, 2.2, wall, "House")
    sc.gable(2.5, 1.0, 2.2, 4.2, 3.0, 1.6, roof, "u", it=hs)
    tw = sc.box(5.6, 0.6, 0, 1.4, 1.4, 3.6, shade(wall, -0.05), "House", it=hs)       # a tower
    del tw
    sc.gable(5.6, 0.6, 3.6, 1.4, 1.4, 1.6, roof, "v", it=hs)
    win = "#FFCA28"
    for k in range(3):
        sc.on_left(hs, 4.0, 2.8 + k * 1.0, 1.1, 3.3 + k * 1.0, 1.8, win)
        _glowify(hs)
    sc.on_left(hs, 4.0, 4.4, 0, 4.9, 1.1, "#3E2723")
    sc.on_right(hs, 7.0, 1.0, 2.2, 1.5, 3.0, win)
    _glowify(hs)
    for _ in range(rng.randint(3, 6)):
        _pumpkin(sc, rng.uniform(0.8, 9.2), rng.uniform(4.6, 8.4), rng.uniform(0.28, 0.45), True)
    for k in range(rng.randint(4, 7)):         # gravestones
        u, v = rng.uniform(7.5, 9.5), rng.uniform(1.0, 4.5)
        st = sc.box(u, v, 0, 0.45, 0.14, 0.6, "#9E9E9E", "Graves")
        x, y = P(u + 0.225, v + 0.14, 0.6)
        st.add("Graves", Shape(ellipse(x - 0.02, y - 0.02, 0.2, 0.12), fill="#9E9E9E"))
        sc.on_left(st, v + 0.14, u + 0.1, 0.3, u + 0.35, 0.36, "#616161")
    for (u, v) in ((0.8, 1.0), (1.2, 3.5), (8.8, 7.8)):     # bare trees
        it = sc.item(u - 0.8, v - 0.8, 0, u + 0.8, v + 0.8, 2.5)
        def br(x, y, z, a, L, d):
            if d == 0:
                return
            x2, z2 = x + L * math.cos(a), z + L * math.sin(a)
            _flat_stroke(it, [(x, y, z), (x2, y, z2)], "#3E2723", 0.05 * d, "Trees")
            br(x2, y, z2, a - 0.5, L * 0.7, d - 1)
            br(x2, y, z2, a + 0.45, L * 0.7, d - 1)
        br(u, v, 0, math.pi / 2 + rng.uniform(-0.15, 0.15), 1.0, 4)
    fence = sc.item(0.3, nv - 0.3, 0, nu - 0.3, nv - 0.2, 0.7)
    for k in range(25):
        u = 0.3 + k * (nu - 0.6) / 24
        if 4.2 < u < 5.0:
            continue
        _flat_stroke(fence, [(u, nv - 0.25, 0), (u, nv - 0.25, 0.7)], "#212121", 0.06, "Fence")
    _flat_stroke(fence, [(0.3, nv - 0.25, 0.55), (4.2, nv - 0.25, 0.55)], "#212121", 0.05, "Fence")
    _flat_stroke(fence, [(5.0, nv - 0.25, 0.55), (nu - 0.3, nv - 0.25, 0.55)], "#212121", 0.05, "Fence")
    sc.render(doc, box, fill=0.9)
    _tint(doc, light)
    s = min(W, H)
    for _ in range(rng.randint(4, 8)):         # bats
        x, y, r = rng.uniform(0.1, 0.9) * W, rng.uniform(0.05, 0.35) * H, s * rng.uniform(0.012, 0.025)
        doc.add("Bats", Shape(polygon([(x, y), (x - r, y - r * 0.6), (x - r * 0.7, y), (x - r * 1.6, y - r * 0.3), (x - r * 1.2, y + r * 0.3),
                                       (x, y + r * 0.3), (x + r * 1.2, y + r * 0.3), (x + r * 1.6, y - r * 0.3), (x + r * 0.7, y), (x + r, y - r * 0.6)]),
                                  fill="#14101C"))
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Haunted House for Halloween at {ln}", ["haunted house", "jack o lanterns", "graveyard", "bats",
                       "spooky trees"], ["halloween", "spooky", "october", "autumn", "trick or treat", "horror", "party", "pumpkin", ln.lower()],
                       [wall, "#F57C00"], bg, ("Holidays", "Buildings/Landmarks"))


def ski(rng, W, H, pal, style="iso_ski"):
    light = _pick_light(rng, [4, 2, 2, 0.8, 1, 1.5])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 10.0, 10.0
    g = sc.box(0, 0, -0.6, nu, nv, 0.6, SNOW, "Ground", left="#CBD6E2", right="#A9B8C9")
    # the mountain: a peak towards the back corner, its two near faces lit differently, snow over grey rock
    pk = (1.6, 1.4, rng.uniform(4.6, 5.6))
    mu, mv = 7.6, 6.6
    mt = sc.item(0, 0, 0, mu, mv, pk[2])
    lit, shadow = "#EEF3F8", "#C3D0DE"
    rock = "#8E99A6"
    def face_pt(edge_a, edge_b, t, f):
        """A point on the face from the peak (t=0) to the base edge (t=1), f along the edge."""
        ex = edge_a[0] + (edge_b[0] - edge_a[0]) * f
        ey = edge_a[1] + (edge_b[1] - edge_a[1]) * f
        return (pk[0] + (ex - pk[0]) * t, pk[1] + (ey - pk[1]) * t, pk[2] * (1 - t))
    left = ((0, mv), (mu, mv))
    right = ((mu, mv), (mu, 0))
    for edge, col in ((left, lit), (right, shadow)):
        mt.add("Mountain", Shape(polygon([P(*pk), P(*edge[0], 0), P(*edge[1], 0)]), fill=col))
        jag = [P(*face_pt(edge[0], edge[1], 0.35 + 0.08 * math.sin(f * 17) + 0.05 * (k % 2), f)) for k, f in enumerate([i / 14 for i in range(15)])]
        band = [P(*face_pt(edge[0], edge[1], 0.62 + 0.06 * math.sin(f * 11 + 1), f)) for f in [i / 14 for i in range(15)]]
        mt.add("Mountain", Shape(polygon(jag + band[::-1]), fill=mix(rock, col, 0.55)))
    mt.add("Mountain", Shape(Path().M(*P(*pk)).L(*P(mu, mv, 0)), stroke="#B4C2D2", width=0.04))
    piste = mt
    pts = [face_pt(left[0], left[1], t, 0.3 + 0.12 * math.sin(t * 7)) for t in [0.08 + 0.92 * i / 24 for i in range(25)]]
    pts = [(u, v + 0.01, z) for u, v, z in pts]
    _flat_stroke(piste, pts, "#FFFFFF", 0.5, "Piste")
    _flat_stroke(piste, [(u + 0.05, v + 0.02, z) for u, v, z in pts], "#DDE6F0", 0.08, "Piste")
    lu, lv = rng.uniform(7.9, 8.2), rng.uniform(3.0, 6.5)
    lodge = sc.box(lu, lv, 0, 2.2, 1.8, 1.2, "#8D6E63", "Lodge")
    sc.gable(lu, lv, 1.2, 2.2, 1.8, 1.0, "#5D4037", "u", it=lodge)
    sc.gable(lu, lv, 1.28, 2.2, 1.8, 1.0, SNOW, "u", it=lodge, over=0.2)
    night = light in ("night", "dusk")
    for k in range(3):
        sc.on_left(lodge, lv + 1.8, lu + 0.3 + k * 0.6, 0.4, lu + 0.6 + k * 0.6, 0.9, "#FFE082" if night else "#B3E5FC")
        if night:
            _glowify(lodge)
    sc.box(lu + 0.4, lv + 0.3, 1.6, 0.3, 0.3, 1.0, "#6D4C41", "Lodge", it=lodge, top=SNOW)
    # chairlift: towers up the slope with a cable and chairs
    towers = [face_pt(left[0], left[1], t, 0.62) for t in (0.95, 0.7, 0.45, 0.22)]
    towers = [(u, v + 0.02, z) for u, v, z in towers]
    lift = sc.item(2.0, 0.8, 0, 5.0, 6.7, 6.2)
    tops = []
    for (u, v, z) in towers:
        _flat_stroke(lift, [(u, v, z), (u, v, z + 2.0)], "#546E7A", 0.08, "Lift")
        _flat_stroke(lift, [(u - 0.3, v, z + 2.0), (u + 0.3, v, z + 2.0)], "#546E7A", 0.08, "Lift")
        tops.append((u, v, z + 2.0))
    _flat_stroke(lift, tops, "#37474F", 0.03, "Lift")
    for k in range(5):
        t = (k + 0.5) / 5
        i = min(2, int(t * 3))
        f = t * 3 - i
        a, b = tops[i], tops[i + 1]
        u, v, z = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
        _flat_stroke(lift, [(u, v, z), (u, v, z - 0.5)], "#37474F", 0.025, "Lift")
        x, y = P(u, v, z - 0.55)
        lift.add("Lift", Shape(rect(x - 0.15, y - 0.05, 0.3, 0.1), fill=rng.choice(acc[:2] + ["#E53935"])))
    for _ in range(rng.randint(10, 16)):
        u, v = rng.uniform(0.4, 9.6), rng.uniform(6.9, 9.6) if rng.random() < 0.6 else rng.uniform(0.4, 9.6)
        if (u < mu + 0.3 and v < mv + 0.3) or (lu - 0.4 < u < lu + 2.6 and lv - 0.4 < v < lv + 2.2):
            continue
        sc.tree(u, v, 0, rng.uniform(1.0, 1.6), rng.choice(["#2E7D32", "#1B5E20", "#33691E"]), "pine")
    skiers = [pts[rng.randint(3, len(pts) - 2)] for _ in range(4)]
    for (u, v, z) in skiers:
        it = sc.box(u - 0.05, v - 0.05, z, 0.1, 0.1, 0.22, rng.choice(["#E53935", "#1E88E5", "#FDD835", "#8E24AA"]), "Skiers")
        _flat_stroke(it, [(u - 0.2, v, z), (u + 0.2, v, z)], "#263238", 0.03, "Skiers")
    sc.render(doc, box, fill=0.9)
    _tint(doc, light)
    if rng.random() < 0.6:
        _snow_flakes(doc, rng, W, H, 100)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Ski Resort with Lodge and Chairlift at {ln}", ["ski slope", "ski lodge", "chairlift", "pine trees",
                       "skiers", "snowy mountain"], ["winter", "skiing", "snow", "holiday", "mountain", "resort", "sport", "vacation", ln.lower()],
                       ["#FFFFFF", "#8D6E63"], bg, ("Sports/Recreation", "Holidays"))


def harbor(rng, W, H, pal, style="iso_harbor"):
    light = _pick_light(rng)
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 12.0, 10.0
    sea = rng.choice(["#1E88E5", "#0288D1", "#26A69A", "#1565C0"])
    g = sc.box(0, 0, -0.8, nu, nv, 0.8, sea, "Water", left=shade(sea, -0.25), right=shade(sea, -0.4))
    for _ in range(18):
        u, v = rng.uniform(0.3, nu - 0.3), rng.uniform(4.5, nv - 0.3)
        _flat_stroke(g, [(u, v, 0.003), (u + 0.3, v - 0.05, 0.003), (u + 0.6, v, 0.003)], mix("#FFFFFF", sea, 0.5), 0.04, "Water")
    quay = sc.box(0, 0, 0, nu, 3.6, 0.5, "#9E9E9E", "Quay", top="#BDBDBD")
    for k in range(int(nu / 0.6)):
        sc.on_left(quay, 3.6, k * 0.6, 0.05, k * 0.6 + 0.08, 0.45, "#757575")
    cols = acc[:3] + ["#E53935", "#1E88E5", "#43A047", "#FB8C00", "#FDD835"]
    for i in range(rng.randint(10, 16)):          # stacked containers
        u, v = 0.4 + (i % 5) * 1.3, 0.3 + (i // 5) * 0.75
        h = rng.randint(1, 3)
        for k in range(h):
            c = rng.choice(cols)
            ct = sc.box(u, v, 0.5 + k * 0.5, 1.2, 0.6, 0.5, c, "Containers")
            for j in range(5):
                sc.on_left(ct, v + 0.6, u + 0.1 + j * 0.22, 0.55 + k * 0.5, u + 0.14 + j * 0.22, 0.95 + k * 0.5, shade(c, -0.2))
    for cu in (7.4, 9.6):                           # gantry cranes
        cr = sc.item(cu - 0.1, 2.4, 0.5, cu + 1.3, 5.6, 4.5)
        cc = rng.choice(["#F9A825", "#E53935", "#1E88E5"])
        for (a, b) in ((cu, 2.6), (cu + 1.0, 2.6), (cu, 3.4), (cu + 1.0, 3.4)):
            _flat_stroke(cr, [(a, b, 0.5), (a, b, 3.5)], cc, 0.1, "Cranes")
        sc.box(cu - 0.1, 2.4, 3.5, 1.2, 3.4, 0.25, cc, "Cranes", it=cr)
        sc.box(cu + 0.2, 4.6, 3.0, 0.6, 0.5, 0.5, shade(cc, -0.2), "Cranes", it=cr)
        _flat_stroke(cr, [(cu + 0.5, 4.85, 3.0), (cu + 0.5, 4.85, 1.4)], "#37474F", 0.03, "Cranes")
    # a container ship and a tug
    su, sv = rng.uniform(1.0, 3.0), 5.2
    hull = rng.choice(["#263238", "#B71C1C", "#1A237E"])
    ship = sc.box(su, sv, -0.1, 6.0, 1.6, 0.9, hull, "Ship", top="#78909C")
    sc.on_left(ship, sv + 1.6, su, -0.1, su + 6.0, 0.15, "#B71C1C")
    for i in range(7):
        for k in range(rng.randint(1, 2)):
            sc.box(su + 0.3 + i * 0.7, sv + 0.15, 0.8 + k * 0.4, 0.65, 1.3, 0.4, rng.choice(cols), "Ship", it=ship)
    sc.box(su + 5.2, sv + 0.2, 0.8, 0.7, 1.2, 1.2, WALL, "Ship", it=ship)
    sc.on_left(ship, sv + 1.4, su + 5.25, 1.6, su + 5.85, 1.8, "#90CAF9")
    tu, tv = rng.uniform(7.5, 10.0), rng.uniform(7.5, 8.8)
    tug = sc.box(tu, tv, -0.05, 1.4, 0.7, 0.4, rng.choice(["#E53935", "#FB8C00"]), "Ship")
    sc.box(tu + 0.4, tv + 0.1, 0.35, 0.6, 0.5, 0.45, WALL, "Ship", it=tug)
    lh = sc.cyl(nu - 0.8, nv - 0.8, 0, 0.35, 2.6, "#FFFFFF", "Lighthouse")
    sc.cyl(nu - 0.8, nv - 0.8, 1.0, 0.36, 0.4, "#E53935", "Lighthouse", it=lh)
    x, y = P(nu - 0.8, nv - 0.8, 2.75)
    if light in ("night", "dusk"):
        _lamp(lh, x, y, 0.25, "#FFF59D")
    lh.add("Lighthouse", Shape(polygon([(x - 0.3, y), (x + 0.3, y), (x, y - 0.4)]), fill="#E53935"))
    sc.render(doc, box, fill=0.92)
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Cargo Port with Container Ship at {ln}", ["cargo port", "container ship", "shipping containers",
                       "gantry cranes", "tugboat", "lighthouse"], ["logistics", "shipping", "export", "import", "trade", "transport", "harbor",
                       "supply chain", ln.lower()], [sea, cols[0]], bg, ("Transportation", "Industrial"))


def moon_base(rng, W, H, pal, style="iso_moon_base"):
    light = "night"
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    s = min(W, H)
    ex, ey, er = W * rng.uniform(0.75, 0.9), H * rng.uniform(0.12, 0.25), s * 0.08
    doc.add("Sky", Shape(circle(ex, ey, er), fill="#1E88E5"))
    for dx, dy, r in ((-0.3, -0.2, 0.35), (0.2, 0.25, 0.3), (0.35, -0.3, 0.2)):
        doc.add("Sky", Shape(circle(ex + dx * er, ey + dy * er, r * er), fill="#43A047"))
    sc = Scene()
    nu, nv = 10.0, 9.0
    dust = rng.choice(["#9E9E9E", "#A1887F", "#B0A89B"])
    g = sc.box(0, 0, -0.8, nu, nv, 0.8, dust, "Ground", left=shade(dust, -0.2), right=shade(dust, -0.35))
    for _ in range(rng.randint(5, 8)):            # craters
        u, v, r = rng.uniform(0.8, nu - 0.8), rng.uniform(0.8, nv - 0.8), rng.uniform(0.3, 0.7)
        sc.quad(g, [(u + r * math.cos(t), v + r * math.sin(t), 0.002) for t in [math.tau * i / 20 for i in range(21)]], shade(dust, -0.12), "Craters")
        sc.quad(g, [(u + r * 0.75 * math.cos(t) + 0.06, v + r * 0.75 * math.sin(t) + 0.06, 0.003) for t in [math.tau * i / 20 for i in range(21)]],
                shade(dust, -0.22), "Craters")
    domec = rng.choice(["#ECEFF1", "#CFD8DC"])
    for (u, v, r) in ((3.0, 3.0, 1.3), (6.0, 2.2, 0.9)):     # domes
        it = sc.item(u - r, v - r, 0, u + r, v + r, r)
        x, y = P(u, v, 0)
        rx, ry = r * math.sqrt(2) * 0.866, r * math.sqrt(2) * 0.5
        it.add("Base", Shape(polygon([(x + rx * math.cos(t), y + ry * math.sin(t)) for t in [math.pi * i / 24 for i in range(25)]] +
                                    [(x - rx * math.cos(t), y - r * 1.3 * math.sin(t)) for t in [math.pi * i / 24 for i in range(25)]][::-1]), fill=domec))
        it.add("Base", Shape(polygon([(x + rx * math.cos(t), y - r * 1.3 * math.sin(t)) for t in [math.pi / 2 * i / 12 for i in range(13)]] + [(x, y)]),
                             fill=shade(domec, -0.15)))
        for k in range(1, 3):
            it.add("Base", Shape(ellipse(x, y - r * 0.45 * k, rx * math.cos(math.asin(min(0.99, 0.45 * k / 1.3 * 1.3 / 1.3))), ry * 0.6),
                                 stroke=shade(domec, -0.2), width=0.03))
        _glow(it, Shape(rect(x - rx * 0.35, y - r * 0.5, rx * 0.25, r * 0.18), fill="#FFE082"), "Base")
    tube = sc.box(3.9, 2.4, 0, 1.6, 0.5, 0.45, "#B0BEC5", "Base")
    del tube
    hab = sc.box(5.5, 4.8, 0, 2.2, 1.2, 0.9, domec, "Base")
    for k in range(3):
        sc.on_left(hab, 6.0, 5.7 + k * 0.6, 0.35, 6.0 + k * 0.6, 0.65, "#FFE082")
        _glowify(hab)
    # solar panels, antenna, rover, rocket
    for k in range(4):
        pu, pv = 0.6 + k * 0.9, 6.8
        sp = sc.box(pu, pv, 0, 0.08, 0.08, 0.5, "#78909C", "Solar")
        sc.quad(sp, [(pu - 0.35, pv - 0.3, 0.5), (pu + 0.35, pv - 0.3, 0.5), (pu + 0.35, pv + 0.5, 0.75), (pu - 0.35, pv + 0.5, 0.75)], "#1A3D7C", "Solar")
    an = sc.item(8.4, 6.4, 0, 9.0, 7.0, 2.2)
    _flat_stroke(an, [(8.7, 6.7, 0), (8.7, 6.7, 1.6)], "#90A4AE", 0.07, "Antenna")
    x, y = P(8.7, 6.7, 1.7)
    an.add("Antenna", Shape(ellipse(x, y, 0.45, 0.25, rot=-0.5), fill="#ECEFF1"))
    _lamp(an, x + 0.05, y - 0.1, 0.06, "#FF5252")
    ru, rv = rng.uniform(2.0, 4.0), rng.uniform(5.4, 6.2)
    rover = sc.box(ru, rv, 0.15, 0.9, 0.6, 0.3, rng.choice(acc[:2] + ["#FFFFFF"]), "Rover")
    for (a, b) in ((ru + 0.15, rv + 0.6), (ru + 0.75, rv + 0.6)):
        x, y = P(a, b, 0.12)
        rover.add("Rover", Shape(ellipse(x, y, 0.12, 0.14), fill="#263238"))
    rk = sc.cyl(8.2, 2.0, 0, 0.35, 2.8, "#ECEFF1", "Rocket")
    x, y = P(8.2, 2.0, 2.8)
    rk.add("Rocket", Shape(polygon([(x - 0.43, y), (x + 0.43, y), (x, y - 0.9)]), fill=rng.choice(["#E53935", "#1E88E5"])))
    for sx in (-1, 1):
        bx, by = P(8.2, 2.0, 0.3)
        rk.add("Rocket", Shape(polygon([(bx + sx * 0.4, by - 0.6), (bx + sx * 0.75, by + 0.1), (bx + sx * 0.4, by + 0.15)]), fill="#90A4AE"))
    for _ in range(3):
        _people(sc, rng, [(rng.uniform(2, 8), rng.uniform(4.5, 8.0))], cols=["#ECEFF1"])
    sc.render(doc, box, fill=0.9)
    _tint(doc, "dusk")
    return doc, _iinfo(style, "Isometric Moon Base with Domes, Rover and Rocket", ["moon base", "space colony", "domes", "rover", "rocket",
                       "solar panels"], ["space", "astronomy", "future", "science fiction", "exploration", "lunar", "mars", "technology"],
                       [dust, domec], bg, ("Science", "Technology"))


def laboratory(rng, W, H, pal, style="iso_lab"):
    light = "day"
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    s = min(W, H)
    sc = Scene()
    floor = rng.choice(["#ECEFF1", "#E0F2F1", "#E8EAF6"])
    wallc = rng.choice(["#FFFFFF", "#F5F7FA", "#EEF4F8"])
    n = 8.0
    sc.box(0, 0, -0.3, n, n, 0.3, floor, "Room")
    sc.box(0, 0, 0, n, 0.2, 3.2, wallc, "Room")
    sc.box(0, 0, 0, 0.2, n, 3.2, shade(wallc, -0.04), "Room")
    accent = acc[0]
    bench = sc.box(0.2, 0.2, 0, 5.5, 1.1, 1.0, "#ECEFF1", "Bench", top="#90A4AE")
    for k in range(3):
        sc.on_left(bench, 1.3, 0.4 + k * 1.8, 0.1, 1.9 + k * 1.8, 0.85, shade(accent, 0.25))
    for k in range(4):                               # shelves of bottles on the back wall
        sh = sc.box(0.4 + k * 1.3, 0.2, 1.9, 1.1, 0.35, 0.06, "#B0BEC5", "Shelves")
        for j in range(3):
            c = rng.choice(acc[:3] + ["#66BB6A", "#EF5350", "#42A5F5", "#FFCA28"])
            sc.cyl(0.6 + k * 1.3 + j * 0.33, 0.37, 1.96, 0.1, rng.uniform(0.25, 0.45), c, "Shelves")
        del sh
    # glassware on the bench
    gl = mix("#E3F2FD", "#FFFFFF", 0.3)
    for (u, v, kind) in ((0.8, 0.6, "flask"), (1.7, 0.7, "beaker"), (2.6, 0.6, "tubes"), (3.6, 0.6, "micro"), (4.7, 0.6, "flask")):
        it = sc.item(u - 0.35, v - 0.35, 1.0, u + 0.35, v + 0.35, 2.0)
        x, y = P(u, v, 1.0)
        c = rng.choice(acc[:3] + ["#66BB6A", "#AB47BC", "#29B6F6"])
        if kind == "flask":
            it.add("Glass", Shape(polygon([(x - 0.08, y - 0.75), (x + 0.08, y - 0.75), (x + 0.08, y - 0.45), (x + 0.32, y), (x - 0.32, y), (x - 0.08, y - 0.45)]), fill=gl))
            it.add("Glass", Shape(polygon([(x - 0.2, y - 0.2), (x + 0.2, y - 0.2), (x + 0.3, y - 0.02), (x - 0.3, y - 0.02)]), fill=c))
        elif kind == "beaker":
            it.add("Glass", Shape(rect(x - 0.22, y - 0.55, 0.44, 0.55), fill=gl))
            it.add("Glass", Shape(rect(x - 0.22, y - 0.3, 0.44, 0.3), fill=c))
            for k in range(3):
                it.add("Glass", Shape(rect(x + 0.1, y - 0.5 + k * 0.12, 0.1, 0.02), fill="#90A4AE"))
        elif kind == "tubes":
            it.add("Glass", Shape(rect(x - 0.35, y - 0.25, 0.7, 0.1), fill="#8D6E63"))
            for k in range(4):
                cc = rng.choice(acc[:3] + ["#66BB6A", "#EF5350", "#42A5F5"])
                it.add("Glass", Shape(rect(x - 0.3 + k * 0.17, y - 0.6, 0.1, 0.55), fill=gl))
                it.add("Glass", Shape(rect(x - 0.3 + k * 0.17, y - 0.3, 0.1, 0.25), fill=cc))
        else:   # microscope
            it.add("Glass", Shape(rect(x - 0.3, y - 0.08, 0.6, 0.1), fill="#37474F"))
            it.add("Glass", Shape(Path().M(x + 0.15, y - 0.08).L(x + 0.15, y - 0.5).L(x - 0.05, y - 0.75), stroke="#455A64", width=0.1, cap="round"))
            it.add("Glass", Shape(Path().M(x - 0.05, y - 0.75).L(x - 0.15, y - 0.5), stroke="#263238", width=0.12, cap="round"))
            it.add("Glass", Shape(rect(x - 0.25, y - 0.35, 0.3, 0.05), fill="#90A4AE"))
    # side bench with a computer and a fume hood
    sb = sc.box(0.2, 2.0, 0, 1.1, 4.0, 1.0, "#ECEFF1", "Bench", top="#90A4AE")
    del sb
    mon = sc.box(0.35, 2.4, 1.0, 0.15, 1.2, 0.8, "#263238", "Computer")
    sc.on_right(mon, 0.5, 2.48, 1.08, 3.52, 1.72, mix(accent, "#FFFFFF", 0.4))
    hood = sc.box(0.2, 4.4, 1.0, 1.1, 1.5, 1.6, "#CFD8DC", "Hood")
    sc.on_right(hood, 1.3, 4.5, 1.1, 5.8, 2.3, mix("#B3E5FC", "#FFFFFF", 0.3))
    # a centre table with a DNA model, chairs and scientists
    tb = sc.box(3.0, 3.5, 0, 2.4, 1.6, 0.9, "#ECEFF1", "Table", top="#B0BEC5")
    del tb
    dn = sc.item(4.0, 4.1, 0.9, 4.4, 4.5, 2.4)
    for k in range(14):
        z = 1.0 + k * 0.1
        a = k * 0.6
        p1, p2 = P(4.2 + 0.22 * math.cos(a), 4.3 + 0.22 * math.sin(a), z), P(4.2 - 0.22 * math.cos(a), 4.3 - 0.22 * math.sin(a), z)
        dn.add("DNA", Shape(Path().M(*p1).L(*p2), stroke="#B0BEC5", width=0.03))
        dn.add("DNA", Shape(circle(*p1, 0.06), fill=acc[0]))
        dn.add("DNA", Shape(circle(*p2, 0.06), fill=acc[1] if len(acc) > 1 else "#EF5350"))
    for (u, v) in ((3.6, 5.4), (4.8, 5.4)):
        sc.box(u, v, 0.4, 0.4, 0.4, 0.06, "#455A64", "Chairs")
    _people(sc, rng, [(2.2, 2.2), (6.0, 4.2)], cols=["#FFFFFF"])
    sc.render(doc, box, fill=0.88)
    return doc, _iinfo(style, "Isometric Science Laboratory with Glassware and Microscope", ["laboratory", "microscope", "flasks", "test tubes",
                       "dna model", "fume hood"], ["science", "research", "chemistry", "biology", "medicine", "education", "experiment", "pharmacy"],
                       [floor, accent], bg, ("Science", "Healthcare/Medical"))


STYLES = {"iso_halloween": "Haunted house for Halloween (isometric)", "iso_ski": "Ski resort (isometric)",
          "iso_harbor": "Cargo port with ship (isometric)", "iso_moon_base": "Moon base (isometric)",
          "iso_lab": "Science laboratory (isometric)"}
GENERATORS = {"iso_halloween": halloween, "iso_ski": ski, "iso_harbor": harbor, "iso_moon_base": moon_base, "iso_lab": laboratory}
