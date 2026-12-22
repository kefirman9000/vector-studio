"""Isometric outdoor scenes with lighting: a running track stadium, sports courts and fields, a construction site,
a beach, hot air balloons over the countryside, and an underwater reef cutaway with fish.

Each scene picks a time of day (day, golden hour, sunset, dusk, night, dawn): the sky changes and every face of the
scene is tinted toward that light, and balloons and fish are shaded from the side the light comes from."""
import math

from .core import Shape, Path, rect, polygon, circle, ellipse, smooth_closed, smooth_open, shade, mix, luminance, star
from .iso import Scene, P, C30, S30, faces, ell_pts, _frame, _info, _colors, _slab, GRASS, WALL

LIGHTS = {
    #  name: (sky top, sky bottom, tint, amount, sun colour, light angle on screen, sun or moon)
    "day": ("#8EC9F0", "#D9F0FB", "#FFFFFF", 0.0, "#FFE27A", -2.4, "sun"),
    "golden": ("#F6B26B", "#FDE3B5", "#FF9F43", 0.16, "#FFD166", -2.8, "sun"),
    "sunset": ("#6A4C93", "#FF8E72", "#FF6B6B", 0.22, "#FFB26B", -3.0, "sun"),
    "dusk": ("#2B2D5B", "#8E6CB5", "#6A5AC0", 0.2, "#F8D8A8", -0.6, "moon"),
    "night": ("#121C4E", "#34489A", "#24398A", 0.25, "#F4F1DE", -0.8, "moon"),
    "dawn": ("#A7C5EB", "#FFD6C2", "#FFB4A2", 0.12, "#FFE0B2", -0.3, "sun"),
}
LIGHT_NAMES = {"day": "Sunny Day", "golden": "Golden Hour", "sunset": "Sunset", "dusk": "Dusk", "night": "Night", "dawn": "Dawn"}


def _pick_light(rng, weights=None):
    names = list(LIGHTS)
    w = weights or [4, 2, 2, 1, 1.5, 1]
    return rng.choices(names, w)[0]


def _sky(doc, W, H, light, rng, stars=True):
    top, bot, _, _, sunc, ang, body = LIGHTS[light]
    n = 60
    for i in range(n):
        doc.add("Sky", Shape(rect(0, H * i / n, W, H - H * i / n), fill=mix(top, bot, i / (n - 1))))
    s = min(W, H)
    x, y = W * rng.uniform(0.12, 0.88), H * rng.uniform(0.1, 0.3)
    if body == "sun":
        for k, f in ((3, 0.85), (2, 0.7), (1, 0.5)):
            doc.add("Sky", Shape(circle(x, y, s * 0.05 * (1 + k * 0.5)), fill=mix(sunc, mix(top, bot, y / H), f)))
        doc.add("Sky", Shape(circle(x, y, s * 0.05), fill=sunc))
    else:
        if stars:
            for _ in range(70):
                doc.add("Sky", Shape(circle(rng.uniform(0, W), rng.uniform(0, H * 0.6), s * rng.uniform(0.0008, 0.0022)),
                                     fill=mix("#FFFFFF", top, rng.uniform(0.1, 0.5))))
        doc.add("Sky", Shape(circle(x, y, s * 0.045), fill=sunc))
        doc.add("Sky", Shape(circle(x + s * 0.018, y - s * 0.01, s * 0.04), fill=mix(top, bot, y / H)))
    return mix(top, bot, 0.5)


def _tint(doc, light, skip=("Sky",)):
    """Pull every colour in the scene toward the light's tint; lit windows and lamps stay bright."""
    _, _, tint, amt, _, _, _ = LIGHTS[light]
    if not amt:
        return
    for name, shapes in doc.layers:
        if name in skip:
            continue
        for sh in shapes:
            if getattr(sh, "_glow", False):
                continue
            if sh.fill:
                sh.fill = mix(sh.fill, tint, amt) if luminance(sh.fill) < 0.9 or amt < 0.3 else mix(sh.fill, tint, amt * 0.8)
                if light in ("night", "dusk"):
                    sh.fill = shade(sh.fill, -amt * 0.4)
            if sh.stroke:
                sh.stroke = mix(sh.stroke, tint, amt * 0.7)


def _glow(sh):
    sh._glow = True
    return sh


class GlowShape(Shape):
    __slots__ = ("_glow",)


def _lamp(it, x, y, r, col):
    s = GlowShape(circle(x, y, r), fill=col)
    s._glow = True
    it.add("Scene", s)
    return s


def _flat_stroke(it, pts3, col, w, layer="Detail", closed=False):
    it.add(layer, Shape(polygon([P(*p) for p in pts3], closed=closed), stroke=col, width=w, cap="round"))


def _stadium_pts(cu, cv, L, R, n=24):
    """An athletics track outline (two straights and two half circles) on the ground, centred at (cu, cv), long along u."""
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        pts.append((cu + L / 2 + R * math.cos(a), cv + R * math.sin(a)))
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n
        pts.append((cu - L / 2 + R * math.cos(a), cv + R * math.sin(a)))
    return pts


def _people(sc, rng, spots, z=0.0, cols=None, size=1.0):
    """Small figures: legs, a coloured top and a round head."""
    cols = cols or ["#EF5350", "#42A5F5", "#FFCA28", "#66BB6A", "#AB47BC", "#FF7043", "#26C6DA"]
    for (u, v) in spots:
        e = size * rng.uniform(0.92, 1.08)
        w = 0.075 * e
        it = sc.box(u - w * 0.8, v - w * 0.7, z, 1.6 * w, 1.4 * w, 0.17 * e, rng.choice(["#37474F", "#3E5BA9", "#6D4C41", "#F5F0E1"]), "People")
        sc.box(u - w, v - w * 0.85, z + 0.17 * e, 2 * w, 1.7 * w, 0.2 * e, rng.choice(cols), "People", it=it)
        x, y = P(u, v, z + 0.45 * e)
        skin = rng.choice(["#F1C27D", "#C68642", "#8D5524", "#FFDBAC"])
        it.grow(u - w, v - w, z, u + w, v + w, z + 0.55 * e)
        it.add("People", Shape(circle(x, y, 0.082 * e), fill=skin))
        it.add("People", Shape(ellipse(x, y - 0.035 * e, 0.088 * e, 0.058 * e), fill=rng.choice(["#2B1B14", "#5A3A22", "#C98B3C", "#1F1F28", "#8C4A2F"])))


def _greens(sc, rng, nu, nv, free, n=40, kinds=("round", "round", "pine", "bush"), tall=(1.0, 1.7)):
    """Trees, bushes and flowers on the free parts of the ground. free(u, v) -> is there room?"""
    put = []
    for _ in range(n * 12):
        if len(put) >= n:
            break
        u, v = rng.uniform(0.25, nu - 0.25), rng.uniform(0.25, nv - 0.25)
        if not free(u, v) or any(abs(u - a) + abs(v - b) < 0.75 for a, b in put):
            continue
        put.append((u, v))
        kind = rng.choice(kinds)
        front = (u + v) / (nu + nv)                                           # low plants in front, so that nothing is hidden
        if kind != "bush" and front > 0.78:
            kind = "bush"
        if kind == "bush":
            sc.tree(u, v, 0, rng.uniform(0.35, 0.55), rng.choice(GRASS + ["#2E7D32", "#4E9F4B"]), "bush")
        else:
            sc.tree(u, v, 0, rng.uniform(*tall), rng.choice(GRASS + ["#2E7D32", "#3E8E41"]), kind)


def _flowers(sc, ground, rng, nu, nv, free, n=60):
    for _ in range(n):
        u, v = rng.uniform(0.2, nu - 0.2), rng.uniform(0.2, nv - 0.2)
        if free(u, v):
            x, y = P(u, v, 0.01)
            c = rng.choice(["#FFFFFF", "#FFE066", "#FF8FB1", "#FFB347"])
            ground.add("Ground", Shape(ellipse(x, y, 0.045, 0.03), fill=c))


def _light_tower(sc, u, v, h, night):
    it = sc.box(u - 0.05, v - 0.05, 0, 0.1, 0.1, h, "#9AA5B1", "Lights")
    sc.box(u - 0.3, v - 0.05, h, 0.6, 0.1, 0.25, "#CFD8DC", "Lights", it=it)
    if night:
        x, y = P(u, v + 0.1, h + 0.12)
        _lamp(it, x, y, 0.16, "#FFF8D6")


# ==================================================================== track
def track(rng, W, H, pal, style="track"):
    light = _pick_light(rng)
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 14.0, 11.2
    grass = rng.choice(GRASS)
    ground = sc.box(0, 0, -0.5, nu, nv, 0.5, shade(grass, -0.08), "Ground", left=shade(grass, -0.3), right=shade(grass, -0.45))
    tcol = rng.choice(["#C0392B", "#D35400", "#B7472A", "#2563EB", "#1E7F4F", "#7B4BB7"])
    cu, cv, L, R = nu / 2, 6.1, 6.0, 2.6                  # the track sits clear of the grandstand along the far side
    lanes = rng.choice([6, 8])
    lw = 0.17
    outer = _stadium_pts(cu, cv, L, R + lanes * lw)
    inner = _stadium_pts(cu, cv, L, R)
    sc.quad(ground, [(u, v, 0.001) for u, v in outer], tcol, "Track")
    stripe = rng.random() < 0.5
    sc.quad(ground, [(u, v, 0.002) for u, v in inner], grass, "Track")
    if stripe:                               # mown stripes in the infield
        for k in range(8):
            u0 = cu - L / 2 + L * k / 8
            if k % 2 == 0:
                sc.quad(ground, [(u0, cv - R * 0.92, 0.003), (u0 + L / 8, cv - R * 0.92, 0.003), (u0 + L / 8, cv + R * 0.92, 0.003),
                                 (u0, cv + R * 0.92, 0.003)], shade(grass, 0.08), "Track")
    for k in range(lanes + 1):
        pts = _stadium_pts(cu, cv, L, R + k * lw)
        _flat_stroke(ground, [(u, v, 0.004) for u, v in pts], "#FFFFFF", 0.02, "Track", closed=True)
    infield = rng.choice(["soccer", "plain", "plain", "football"])
    if infield != "plain":                   # field markings on the infield
        fu0, fu1, fv0, fv1 = cu - L / 2 - R * 0.55, cu + L / 2 + R * 0.55, cv - R * 0.75, cv + R * 0.75
        _flat_stroke(ground, [(fu0, fv0, 0.005), (fu1, fv0, 0.005), (fu1, fv1, 0.005), (fu0, fv1, 0.005)], "#FFFFFF", 0.02, "Track", True)
        _flat_stroke(ground, [(cu, fv0, 0.005), (cu, fv1, 0.005)], "#FFFFFF", 0.02, "Track")
        if infield == "soccer":
            _flat_stroke(ground, [(cu + 0.6 * math.cos(a), cv + 0.6 * math.sin(a), 0.005) for a in [i / 24 * 6.283 for i in range(25)]], "#FFFFFF", 0.02, "Track")
            for side in (-1, 1):
                x = cu + side * (fu1 - cu)
                _flat_stroke(ground, [(x, cv - 1.0, 0.005), (x - side * 0.9, cv - 1.0, 0.005), (x - side * 0.9, cv + 1.0, 0.005), (x, cv + 1.0, 0.005)], "#FFFFFF", 0.02, "Track")
                g = sc.item(x - 0.05, cv - 0.4, 0, x + 0.05, cv + 0.4, 0.3)
                _flat_stroke(g, [(x, cv - 0.4, 0), (x, cv - 0.4, 0.3), (x, cv + 0.4, 0.3), (x, cv + 0.4, 0)], "#FFFFFF", 0.04, "Goals")
        else:
            for k in range(1, 10):
                u = fu0 + (fu1 - fu0) * k / 10
                _flat_stroke(ground, [(u, fv0, 0.005), (u, fv1, 0.005)], "#FFFFFF", 0.012, "Track")
    # start and finish line across the lanes on the near straight
    fu = cu + rng.uniform(-1.5, 1.5)
    for k in range(lanes):
        v0 = cv + R + k * lw
        sc.quad(ground, [(fu, v0, 0.006), (fu + 0.05, v0, 0.006), (fu + 0.05, v0 + lw, 0.006), (fu, v0 + lw, 0.006)], "#FFFFFF", "Track")
        for j in range(2):                   # checkered finish strip
            if (k + j) % 2 == 0:
                sc.quad(ground, [(fu - 0.12 + j * 0.06, v0, 0.006), (fu - 0.06 + j * 0.06, v0, 0.006), (fu - 0.06 + j * 0.06, v0 + lw, 0.006),
                                 (fu - 0.12 + j * 0.06, v0 + lw, 0.006)], "#222222", "Track")
    # grandstand along the far side
    seat = rng.choice(acc[:3] + ["#455A64", "#1565C0"])
    stand = None
    rows = rng.randint(4, 6)
    for k in range(rows):
        stand = sc.box(2.0, 0.15 + k * 0.28, 0, nu - 4.0, 0.28, 0.25 + (rows - k) * 0.22, shade(seat, -0.05 * (k % 2)), "Stand", it=stand)
    sc.box(2.0, 0.0, 0.25 + rows * 0.22, nu - 4.0, 0.6, 0.08, "#ECEFF1", "Stand", it=stand)          # roof edge
    for k in range(int((nu - 4) / 0.3)):                                                              # crowd dots
        for r in range(rows):
            if rng.random() < 0.55:
                x, y = P(2.1 + k * 0.3, 0.15 + r * 0.28 + 0.14, 0.25 + (rows - r) * 0.22 + 0.02)
                stand.add("Stand", Shape(circle(x, y, 0.05), fill=rng.choice(["#FFFFFF", "#FFCA28", "#EF5350", "#42A5F5", "#263238"])))
    night = light in ("night", "dusk")
    for (u, v) in ((0.8, 0.8), (nu - 0.8, 0.8), (0.8, nv - 0.8), (nu - 0.8, nv - 0.8)):
        _light_tower(sc, u, v, 3.2, night)
    _people(sc, rng, [(cu + rng.uniform(-3, 3), cv + R + lw * (k + 0.5)) for k in range(rng.randint(3, 6))], size=1.5)
    _people(sc, rng, [(cu + rng.uniform(-3.5, 3.5), cv + rng.uniform(-1.6, 1.6)) for _ in range(rng.randint(5, 9))], size=1.5)
    if infield == "plain":                                                    # field events on the grass
        mat = sc.box(cu + 1.2, cv - 1.4, 0, 1.5, 1.0, 0.28, rng.choice(["#1E88E5", "#8E24AA", "#E53935"]), "Field")
        _flat_stroke(mat, [(cu + 1.15, cv - 1.5, 0), (cu + 1.15, cv - 1.5, 0.75), (cu + 1.15, cv - 0.3, 0.75), (cu + 1.15, cv - 0.3, 0)], "#FFFFFF", 0.05, "Field")
        sc.quad(ground, [(cu - 4.2, cv + 0.6, 0.005), (cu - 0.4, cv + 0.6, 0.005), (cu - 0.4, cv + 1.1, 0.005), (cu - 4.2, cv + 1.1, 0.005)], tcol, "Track")
        sc.quad(ground, [(cu - 0.4, cv + 0.45, 0.005), (cu + 1.5, cv + 0.45, 0.005), (cu + 1.5, cv + 1.25, 0.005), (cu - 0.4, cv + 1.25, 0.005)], "#F0D9A0", "Track")
        sc.quad(ground, [(cu - 3.6 + 0.9 * math.cos(math.tau * q / 40), cv - 0.9 + 0.9 * math.sin(math.tau * q / 40), 0.005) for q in range(40)], shade(grass, 0.14), "Track")
        _flat_stroke(ground, [(cu - 3.6 + 0.45 * math.cos(math.tau * q / 40), cv - 0.9 + 0.45 * math.sin(math.tau * q / 40), 0.006) for q in range(41)], "#FFFFFF", 0.04, "Track")
    for q in range(3):                                                        # hurdles on the near straight
        hu = cu - 2.2 + q * 1.6
        for z in range(0, lanes, 2):
            v0 = cv + R + z * lw + 0.02
            hd = sc.item(hu, v0, 0, hu + 0.03, v0 + lw, 0.26)
            _flat_stroke(hd, [(hu, v0, 0), (hu, v0, 0.24), (hu, v0 + lw * 0.8, 0.24), (hu, v0 + lw * 0.8, 0)], "#ECEFF1", 0.035, "Field")
            _flat_stroke(hd, [(hu, v0, 0.24), (hu, v0 + lw * 0.8, 0.24)], "#E53935", 0.05, "Field")
    for q in range(9):                                                        # flags over the stand
        u = 2.3 + q * (nu - 4.6) / 8
        z0 = 0.33 + rows * 0.22
        fl = sc.item(u, 0.05, z0, u + 0.4, 0.1, z0 + 0.9)
        _flat_stroke(fl, [(u, 0.08, z0), (u, 0.08, z0 + 0.85)], "#CFD8DC", 0.03, "Stand")
        fl.add("Stand", Shape(polygon([P(u, 0.08, z0 + 0.85), P(u + 0.42, 0.08, z0 + 0.72), P(u, 0.08, z0 + 0.58)]), fill=["#E53935", "#FDD835", "#1E88E5", "#43A047"][q % 4]))
    out = R + lanes * lw + 0.45

    def free(u, v):
        du = max(abs(u - cu) - L / 2, 0)
        return math.hypot(du, v - cv) > out and not (1.6 < u < nu - 1.6 and v < 2.6) and min(abs(u - 0.8) + abs(v - a) for a in (0.8, nv - 0.8)) > 0.5
    _greens(sc, rng, nu, nv, free, rng.randint(26, 36), tall=(0.8, 1.4))
    sc.render(doc, box, fill=rng.choice([0.98, 1.22, 1.3]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    sub = "Isometric Running Track Stadium"
    return doc, _iinfo(style, f"{sub} at {ln}", ["running track", "athletics stadium", "lanes", "grandstand", "floodlights"],
                       ["sport", "athletics", "race", "olympics", "running", "competition", "stadium", ln.lower()],
                       [tcol, grass], bg, ("Sports/Recreation", "Buildings/Landmarks"))


def _iinfo(style, subject, motifs, tags, colors, bg, ss):
    d = _info(style, subject, motifs, tags, colors, bg, ss=ss)
    d["title_parts"] = (f"{subject}, 3D Isometric Vector Illustration with {', '.join(m.title() for m in motifs[:3])}",
                        [subject, subject.split(" at ")[0]], f"{subject}: an isometric 3D scene with {', '.join(motifs[:4])}.")
    return d


# ==================================================================== courts and fields
def court(rng, W, H, pal, style="iso_court"):
    """An isometric sports venue: soccer pitch, basketball court, tennis court, american football field or baseball
    diamond, with stands, fences, lights and players."""
    light = _pick_light(rng)
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    kind = rng.choice(["soccer", "basketball", "tennis", "football", "baseball"])
    grass = rng.choice(GRASS)
    if kind == "basketball":
        nu, nv = 9.0, 6.0
        surf = rng.choice(["#D9A066", "#C98B4F", "#2F6FB5", "#B5473A", "#3B8F5A"])
        base = rng.choice(["#90A4AE", "#B0BEC5", "#78909C"])
    elif kind == "tennis":
        nu, nv = 9.0, 6.0
        surf = rng.choice(["#3D7BC2", "#2E8B57", "#C1440E", "#5B4A9E"])
        base = shade(surf, 0.25) if rng.random() < 0.5 else grass
    else:
        nu, nv = 13.0, 8.0
        surf, base = grass, shade(grass, -0.1)
    g = sc.box(0, 0, -0.45, nu, nv, 0.45, base, "Ground")
    m = 1.0
    u0, v0, u1, v1 = m, m, nu - m, nv - m
    sc.on_top(g, 0.001, u0 - 0.3, v0 - 0.3, u1 + 0.3, v1 + 0.3, shade(surf, -0.06), "Court")
    sc.on_top(g, 0.002, u0, v0, u1, v1, surf, "Court")
    line = "#FFFFFF"
    lw = 0.035
    L = lambda pts, w=lw: _flat_stroke(g, [(a, b, 0.004) for a, b in pts], line, w, "Court")        # noqa: E731
    box_ = lambda a, b, c, d: L([(a, b), (c, b), (c, d), (a, d), (a, b)])                         # noqa: E731
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    circ = lambda r, a0=0, a1=6.283, uu=None: L([((uu if uu is not None else cu) + r * math.cos(a0 + (a1 - a0) * i / 32), cv + r * math.sin(a0 + (a1 - a0) * i / 32)) for i in range(33)])   # noqa: E731
    if kind in ("soccer", "football"):
        for k in range(12):
            if k % 2 == 0:
                a = u0 + (u1 - u0) * k / 12
                sc.on_top(g, 0.003, a, v0, a + (u1 - u0) / 12, v1, shade(surf, 0.08), "Court")
    box_(u0, v0, u1, v1)
    if kind == "soccer":
        L([(cu, v0), (cu, v1)]); circ(0.9)
        for side, x in ((1, u0), (-1, u1)):
            box_(x, cv - 1.8, x + side * 1.6, cv + 1.8); box_(x, cv - 0.8, x + side * 0.6, cv + 0.8)
            gi = sc.item(x - 0.4 * (side > 0), cv - 0.6, 0, x + 0.4 * (side < 0), cv + 0.6, 0.45)
            _flat_stroke(gi, [(x, cv - 0.6, 0), (x, cv - 0.6, 0.45), (x, cv + 0.6, 0.45), (x, cv + 0.6, 0)], "#FFFFFF", 0.06, "Goals")
            _flat_stroke(gi, [(x - side * 0.4, cv - 0.6, 0), (x - side * 0.4, cv + 0.6, 0), (x, cv + 0.6, 0.45)], "#E0E0E0", 0.025, "Goals")
        what = "Soccer Stadium"
    elif kind == "football":
        ez = (u1 - u0) / 12
        for side in (0, 1):
            a = u0 if side == 0 else u1 - ez
            sc.on_top(g, 0.0035, a, v0, a + ez, v1, rng.choice(acc[:2]), "Court")
        for k in range(1, 11):
            x = u0 + ez + (u1 - u0 - 2 * ez) * k / 10
            L([(x, v0), (x, v1)], lw * (1.4 if k == 5 else 0.8))
        box_(u0, v0, u1, v1)
        for x in (u0 - 0.2, u1 + 0.2):
            gi = sc.item(x - 0.05, cv - 0.5, 0, x + 0.05, cv + 0.5, 1.4)
            _flat_stroke(gi, [(x, cv, 0), (x, cv, 0.6), (x, cv - 0.5, 0.6), (x, cv - 0.5, 1.4)], "#FFD54F", 0.06, "Goals")
            _flat_stroke(gi, [(x, cv, 0.6), (x, cv + 0.5, 0.6), (x, cv + 0.5, 1.4)], "#FFD54F", 0.06, "Goals")
        what = "American Football Stadium"
    elif kind == "basketball":
        paint = rng.choice(acc[:3])
        for side, x in ((1, u0), (-1, u1)):
            sc.on_top(g, 0.003, min(x, x + side * 1.6), cv - 0.6, max(x, x + side * 1.6), cv + 0.6, paint, "Court")
            L([(x + side * 1.6, cv - 0.6), (x + side * 1.6, cv + 0.6)])
            L([(x + side * 1.6 + 0.6 * math.cos(a), cv + 0.6 * math.sin(a)) for a in [(-math.pi / 2 + math.pi * i / 16) * side + (0 if side > 0 else 0) for i in range(17)]] if side > 0 else
              [(x - 1.6 - 0.6 * math.cos(a), cv + 0.6 * math.sin(a)) for a in [-math.pi / 2 + math.pi * i / 16 for i in range(17)]])
            L([(x + side * 0.45 + side * 2.2 * math.cos(a), cv + 2.2 * math.sin(a)) for a in [-1.35 + 2.7 * i / 30 for i in range(31)]])
            pole = sc.box(x - side * 0.55 - 0.06, cv - 0.06, 0, 0.12, 0.12, 1.4, "#455A64", "Hoops")
            sc.box(x - side * 0.5, cv - 0.15, 1.4, side * 0.5, 0.3, 0.06, "#455A64", "Hoops", it=pole)
            sc.box(x - 0.03, cv - 0.4, 1.35, 0.06, 0.8, 0.5, "#FFFFFF", "Hoops", it=pole)
            rx, ry = P(x + side * 0.15, cv, 1.45)
            pole.add("Hoops", Shape(ellipse(rx, ry, 0.13, 0.07), stroke="#FF6F00", width=0.03))
        L([(cu, v0), (cu, v1)]); circ(0.6)
        box_(u0, v0, u1, v1)
        what = "Basketball Court"
    elif kind == "tennis":
        box_(u0, v0, u1, v1)
        al = (v1 - v0) * 0.12
        L([(u0, v0 + al), (u1, v0 + al)]); L([(u0, v1 - al), (u1, v1 - al)])
        for x in (cu - (u1 - u0) * 0.27, cu + (u1 - u0) * 0.27):
            L([(x, v0 + al), (x, v1 - al)])
        L([(cu - (u1 - u0) * 0.27, cv), (cu + (u1 - u0) * 0.27, cv)])
        net = sc.item(cu - 0.03, v0 - 0.2, 0, cu + 0.03, v1 + 0.2, 0.4)
        sc.quad(net, [(cu, v0 - 0.2, 0), (cu, v1 + 0.2, 0), (cu, v1 + 0.2, 0.36), (cu, v0 - 0.2, 0.36)], "#263238", "Net")
        for k in range(1, 12):
            vv = v0 - 0.2 + (v1 - v0 + 0.4) * k / 12
            _flat_stroke(net, [(cu, vv, 0), (cu, vv, 0.36)], "#546E7A", 0.01, "Net")
        _flat_stroke(net, [(cu, v0 - 0.2, 0.37), (cu, v1 + 0.2, 0.37)], "#FFFFFF", 0.05, "Net")
        what = "Tennis Court"
    else:   # baseball diamond
        sc.quad(g, [(u0 + 0.5, cv, 0.0032)] + [(u0 + 0.5 + 6.5 * math.cos(a), cv + 6.5 * math.sin(a), 0.0032) for a in [-0.75 + 1.5 * i / 24 for i in range(25)]],
                "#C58B57", "Court")
        sc.quad(g, [(u0 + 0.5, cv, 0.0034)] + [(u0 + 0.5 + 5.3 * math.cos(a), cv + 5.3 * math.sin(a), 0.0034) for a in [-0.75 + 1.5 * i / 24 for i in range(25)]],
                surf, "Court")
        d = 2.2
        bases = [(u0 + 0.8, cv), (u0 + 0.8 + d * 0.707, cv - d * 0.707), (u0 + 0.8 + d * 1.414, cv), (u0 + 0.8 + d * 0.707, cv + d * 0.707)]
        sc.quad(g, [(a, b, 0.0036) for a, b in bases], shade(surf, 0.05), "Court")
        L(bases + [bases[0]])
        L([bases[0], (u0 + 0.5 + 6.5 * math.cos(-0.75), cv + 6.5 * math.sin(-0.75))]); L([bases[0], (u0 + 0.5 + 6.5 * math.cos(0.75), cv + 6.5 * math.sin(0.75))])
        for a, b in bases:
            sc.on_top(g, 0.004, a - 0.1, b - 0.1, a + 0.1, b + 0.1, "#FFFFFF", "Court")
        sc.quad(g, [(bases[0][0] + d * 0.707 + 0.35 * math.cos(t), cv + 0.35 * math.sin(t), 0.0038) for t in [i / 16 * 6.283 for i in range(17)]], "#C58B57", "Court")
        what = "Baseball Field"
    # stands, fence and lights
    seat = rng.choice(acc[:3] + ["#455A64"])
    if kind in ("soccer", "football", "baseball"):
        st = None
        for k in range(4):
            st = sc.box(1.0, -0.1 - k * 0.0 + k * 0.0 + 0.0, 0, nu - 2.0, 0.85 - k * 0.2, 0.25 + k * 0.25, shade(seat, -0.06 * k), "Stand", it=st)
    else:                                        # a fence round the court
        fc = "#37474F"
        it = sc.item(0.4, 0.4, 0, nu - 0.4, 0.45, 1.0)
        for x in [0.4 + i * (nu - 0.8) / 12 for i in range(13)]:
            _flat_stroke(it, [(x, 0.4, 0), (x, 0.4, 1.0)], fc, 0.04, "Fence")
        _flat_stroke(it, [(0.4, 0.4, 1.0), (nu - 0.4, 0.4, 1.0)], fc, 0.04, "Fence")
        it2 = sc.item(0.4, 0.4, 0, 0.45, nv - 0.4, 1.0)
        for v in [0.4 + i * (nv - 0.8) / 8 for i in range(9)]:
            _flat_stroke(it2, [(0.4, v, 0), (0.4, v, 1.0)], fc, 0.04, "Fence")
        _flat_stroke(it2, [(0.4, 0.4, 1.0), (0.4, nv - 0.4, 1.0)], fc, 0.04, "Fence")
        for k in range(rng.randint(1, 3)):
            sc.box(nu - 0.9, 1.5 + k * 1.3, 0, 0.45, 1.0, 0.25, "#8D6E63", "Bench")
    night = light in ("night", "dusk")
    for (u, v) in ((0.2, 0.2), (nu - 0.2, 0.2), (0.2, nv - 0.2), (nu - 0.2, nv - 0.2)):
        _light_tower(sc, u, v, 2.6 if kind in ("basketball", "tennis") else 3.4, night)
    nplay = {"soccer": 8, "football": 8, "basketball": 5, "tennis": 2, "baseball": 5}[kind]
    team = [rng.choice(acc[:2] + ["#E53935"]), rng.choice(["#1E88E5", "#FFFFFF", "#FDD835"])]
    for k in range(nplay):
        side = k % 2
        u = cu + (rng.uniform(0.3, 1) * (u1 - cu) * (1 if side else -1)) * 0.85
        _people(sc, rng, [(u, rng.uniform(v0 + 0.4, v1 - 0.4))], cols=[team[side]])
    for (u, v) in [(nu + 0.4, 1.0), (nu + 0.4, nv - 1.5), (1.5, nv + 0.4), (nu - 2.5, nv + 0.4)]:
        if rng.random() < 0.6:
            sc.tree(min(u, nu - 0.3), min(v, nv - 0.3), 0, rng.uniform(0.8, 1.2), rng.choice(GRASS + ["#2E7D32"]), rng.choice(["round", "pine", "bush"]))
    sc.render(doc, box, fill=rng.choice([1.0, 1.0, 1.16]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric {what} at {ln}", [what.lower(), "stands", "floodlights", "players", "field markings"],
                       ["sport", "stadium", kind, "game", "match", "competition", "arena", ln.lower(), "team"],
                       [surf, seat], bg, ("Sports/Recreation", "Buildings/Landmarks"))


# ==================================================================== construction
def construction(rng, W, H, pal, style="iso_construction"):
    light = _pick_light(rng, [5, 2, 1.5, 0.5, 0.6, 1])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 12.0, 9.0
    dirt = rng.choice(["#C8A27A", "#B9956C", "#D4B48C"])
    g = sc.box(0, 0, -0.5, nu, nv, 0.5, dirt, "Ground")
    sc.on_top(g, 0.001, 0, nv - 1.4, nu, nv, "#5B6573", "Ground")                     # road along the front
    for k in range(10):
        sc.on_top(g, 0.002, 0.4 + k * 1.2, nv - 0.75, 1.0 + k * 1.2, nv - 0.65, "#FFFFFF", "Ground")
    yel = rng.choice(["#F9B208", "#FFC107", "#F57F17", "#FFB300"])
    # the building going up: finished floors, then bare columns and a slab
    bu, bv, bw, bd = 1.0, 1.0, 4.5, 3.5
    floors = rng.randint(2, 4)
    fh = 0.9
    glass = rng.choice(["#90CAF9", "#80DEEA", "#B39DDB"])
    wall = rng.choice([WALL, "#ECEFF1", "#D7CCC8"])
    bld = sc.box(bu, bv, 0, bw, bd, floors * fh, wall, "Building")
    sc.windows(bld, bu, bv, 0, bw, bd, floors * fh, glass, rows=floors * 2)
    z = floors * fh
    cols = sc.box(bu, bv, z, bw, bd, 0.12, "#B0BEC5", "Building", it=bld)
    for i in range(4):
        for j in range(3):
            if (i, j) == (3, 2) and rng.random() < 0.5:
                continue
            sc.box(bu + 0.1 + i * (bw - 0.3) / 3, bv + 0.1 + j * (bd - 0.3) / 2, z + 0.12, 0.12, 0.12, fh, "#CFD8DC", "Building", it=bld)
    sc.box(bu, bv, z + fh + 0.12, bw * 0.6, bd, 0.1, "#B0BEC5", "Building", it=bld)
    # scaffold on the front face
    sf = sc.item(bu, bv + bd, 0, bu + bw, bv + bd + 0.35, z + fh)
    for k in range(7):
        x = bu + bw * k / 6
        _flat_stroke(sf, [(x, bv + bd + 0.3, 0), (x, bv + bd + 0.3, z + fh)], "#8D6E63", 0.04, "Scaffold")
    for k in range(int((z + fh) / 0.45) + 1):
        _flat_stroke(sf, [(bu, bv + bd + 0.3, k * 0.45), (bu + bw, bv + bd + 0.3, k * 0.45)], yel, 0.05, "Scaffold")
    # tower crane
    mu, mv = bu + bw + 0.9, bv + 0.6
    mh = floors * fh + 4.2
    crane = sc.item(mu - 0.2, mv - 0.2, 0, mu + 0.2, mv + 0.2, mh + 0.5)
    sc.box(mu - 0.35, mv - 0.35, 0, 0.7, 0.7, 0.2, "#90A4AE", "Crane", it=crane)
    sc.box(mu - 0.15, mv - 0.15, 0.2, 0.3, 0.3, mh, yel, "Crane", it=crane)
    for k in range(int(mh / 0.3)):                                                   # lattice
        _flat_stroke(crane, [(mu - 0.15, mv + 0.15, 0.2 + k * 0.3), (mu + 0.15, mv + 0.15, 0.5 + k * 0.3)], shade(yel, -0.35), 0.02, "Crane")
        _flat_stroke(crane, [(mu + 0.15, mv - 0.15, 0.2 + k * 0.3), (mu + 0.15, mv + 0.15, 0.5 + k * 0.3)], shade(yel, -0.45), 0.02, "Crane")
    jib = rng.choice(["u", "v"])
    jl = rng.uniform(4.5, 6.0)
    if jib == "u":
        jt = sc.box(mu - 1.8, mv - 0.1, mh, jl + 1.8, 0.2, 0.2, yel, "Crane")
        sc.box(mu - 1.8, mv - 0.25, mh - 0.35, 0.6, 0.5, 0.35, "#607D8B", "Crane", it=jt)
        sc.box(mu - 0.25, mv - 0.25, mh + 0.2, 0.5, 0.5, 0.5, shade(yel, 0.1), "Crane", it=jt)
        hu = mu - rng.uniform(1.5, 3.0) if False else mu + rng.uniform(1.5, jl - 0.5)
        hook = (hu, mv, mh)
    else:
        jt = sc.box(mu - 0.1, mv - 0.1, mh, 0.2, jl, 0.2, yel, "Crane")
        sc.box(mu - 0.25, mv - 0.25, mh + 0.2, 0.5, 0.5, 0.5, shade(yel, 0.1), "Crane", it=jt)
        hook = (mu, mv + rng.uniform(1.5, jl - 0.5), mh)
    load_z = rng.uniform(1.5, mh - 1.5)
    ld = sc.box(hook[0] - 0.4, hook[1] - 0.15, load_z - 0.25, 0.8, 0.3, 0.2, rng.choice(["#E65100", "#795548", "#546E7A"]), "Load")
    _flat_stroke(ld, [(hook[0], hook[1], hook[2]), (hook[0], hook[1], load_z - 0.05)], "#37474F", 0.02, "Load")
    # excavator
    eu, ev = rng.uniform(6.5, 8.5), rng.uniform(4.6, 5.6)
    ex = sc.box(eu, ev, 0, 1.3, 0.8, 0.22, "#37474F", "Machines")
    sc.box(eu + 0.15, ev + 0.05, 0.22, 1.0, 0.7, 0.42, yel, "Machines", it=ex)
    sc.box(eu + 0.15, ev + 0.05, 0.64, 0.45, 0.7, 0.4, yel, "Machines", it=ex)
    sc.on_left(ex, ev + 0.75, eu + 0.2, 0.68, eu + 0.55, 0.98, "#B3E5FC")
    arm = sc.item(eu - 1.6, ev + 0.3, 0, eu + 0.4, ev + 0.5, 1.6)
    _flat_stroke(arm, [(eu + 0.6, ev + 0.4, 0.7), (eu - 0.4, ev + 0.4, 1.5), (eu - 1.3, ev + 0.4, 0.4)], yel, 0.12, "Machines")
    arm.add("Machines", Shape(polygon([P(eu - 1.5, ev + 0.4, 0.45), P(eu - 1.1, ev + 0.4, 0.45), P(eu - 1.2, ev + 0.4, 0.05), P(eu - 1.6, ev + 0.4, 0.15)]), fill="#455A64"))
    sc.box(eu - 2.6, ev - 0.6, 0, 1.0, 1.0, 0.0, dirt, "Pile")
    pile = sc.item(eu - 2.8, ev - 0.6, 0, eu - 1.6, ev + 0.6, 0.6)
    pile.add("Pile", Shape(polygon([P(eu - 2.8, ev + 0.6, 0), P(eu - 1.6, ev + 0.6, 0), P(eu - 1.6, ev - 0.6, 0), P(eu - 2.2, ev, 0.6)]), fill=shade(dirt, -0.15)))
    pile.add("Pile", Shape(polygon([P(eu - 2.8, ev + 0.6, 0), P(eu - 2.8, ev - 0.6, 0), P(eu - 2.2, ev, 0.6)]), fill=shade(dirt, -0.05)))
    # dump truck on the road
    tu, tv = rng.uniform(1.0, 6.0), nv - 1.2
    tr = sc.box(tu, tv, 0.1, 0.8, 0.8, 0.6, rng.choice(["#E53935", "#1E88E5", yel]), "Machines")
    sc.on_left(tr, tv + 0.8, tu + 0.4, 0.35, tu + 0.72, 0.6, "#B3E5FC")
    sc.box(tu + 0.85, tv, 0.2, 1.8, 0.8, 0.6, "#78909C", "Machines", it=tr)
    sc.box(tu + 0.9, tv + 0.05, 0.8, 1.7, 0.7, 0.15, shade(dirt, -0.1), "Machines", it=tr)
    for wu in (tu + 0.3, tu + 1.3, tu + 2.2):
        x, y = P(wu, tv + 0.8, 0.12)
        tr.add("Machines", Shape(ellipse(x, y, 0.12, 0.13), fill="#212121"))
    # cones, barriers, pipes and bricks
    for k in range(rng.randint(5, 9)):
        u, v = rng.uniform(5.5, nu - 0.5), rng.uniform(6.8, 7.4)
        c = sc.cyl(u, v, 0, 0.12, 0.05, "#ECEFF1", "Cones")
        cx_, cy_ = P(u, v, 0.05)
        tx, ty = P(u, v, 0.45)
        c.add("Cones", Shape(polygon([(cx_ - 0.13, cy_), (cx_ + 0.13, cy_), (tx, ty)]), fill="#FF6D00"))
        c.add("Cones", Shape(polygon([(cx_ - 0.085, cy_ - 0.14), (cx_ + 0.085, cy_ - 0.14), (cx_ + 0.06, cy_ - 0.22), (cx_ - 0.06, cy_ - 0.22)]), fill="#FFFFFF"))
    bar = sc.box(0.4, nv - 1.7, 0, 3.6, 0.12, 0.35, "#FFFFFF", "Barrier")
    for k in range(9):
        sc.quad(bar, [(0.4 + k * 0.4, nv - 1.58, 0.0), (0.6 + k * 0.4, nv - 1.58, 0.0), (0.8 + k * 0.4, nv - 1.58, 0.35), (0.6 + k * 0.4, nv - 1.58, 0.35)] if k < 8 else
                [(0.4 + k * 0.4, nv - 1.58, 0.0), (0.6 + k * 0.4, nv - 1.58, 0.0), (0.6 + k * 0.4, nv - 1.58, 0.35), (0.4 + k * 0.4, nv - 1.58, 0.35)], "#E53935", "Barrier")
    for k in range(3):
        sc.cyl(9.6 + k * 0.0, 1.2 + k * 0.33, 0.15, 0.15, 0.01, "#9E9E9E", "Pipes")
    for k in range(3):
        pi = sc.item(9.0, 1.05 + k * 0.33, 0, 11.0, 1.35 + k * 0.33, 0.3)
        x0_, y0_ = P(9.0, 1.2 + k * 0.33, 0.15)
        x1_, y1_ = P(11.0, 1.2 + k * 0.33, 0.15)
        pi.add("Pipes", Shape(Path().M(x0_, y0_).L(x1_, y1_), stroke="#78909C", width=0.26, cap="round"))
        pi.add("Pipes", Shape(ellipse(x0_, y0_, 0.11, 0.13), fill="#455A64"))
    for i in range(3):
        for j in range(2):
            sc.box(9.2 + i * 0.45, 3.2 + j * 0.3, 0, 0.42, 0.28, 0.3 - 0.1 * j, "#C0603E", "Bricks")
    _people(sc, rng, [(rng.uniform(5.5, 9), rng.uniform(2.5, 6)) for _ in range(rng.randint(3, 5))], cols=["#FF6D00", "#FFD600"])
    sc.render(doc, box, fill=rng.choice([1.0, 1.0, 1.16]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Construction Site at {ln}", ["construction site", "tower crane", "excavator", "dump truck",
                       "scaffolding", "traffic cones"], ["building", "construction", "engineering", "real estate", "development", "industry",
                       "work", "architecture", ln.lower()], [yel, dirt], bg, ("Industrial", "Buildings/Landmarks"))


# ==================================================================== beach
def _palm(sc, u, v, h, rng, lean=None):
    it = sc.item(u - 1.0, v - 1.0, 0, u + 1.0, v + 1.0, h + 0.6)
    lean = lean if lean is not None else rng.uniform(-0.5, 0.5)
    pts = [(u + lean * (k / 6) ** 2, v + lean * 0.3 * (k / 6) ** 2, h * k / 6) for k in range(7)]
    for k in range(6):
        a, b = P(*pts[k]), P(*pts[k + 1])
        it.add("Palms", Shape(Path().M(*a).L(*b), stroke="#8D6E63" if k % 2 else "#A1887F", width=0.16 - k * 0.012, cap="round"))
    tx, ty = P(*pts[-1])
    leaf = rng.choice(["#2E7D32", "#388E3C", "#43A047"])
    for k in range(7):
        a = k / 7 * 2 * math.pi + rng.uniform(-0.2, 0.2)
        L = rng.uniform(0.8, 1.1)
        ex, ey = tx + L * math.cos(a), ty + L * 0.45 * math.sin(a) + L * 0.35
        mx, my = tx + L * 0.55 * math.cos(a), ty + L * 0.25 * math.sin(a) - 0.12
        nx, ny = -(ey - ty), (ex - tx)
        d = math.hypot(nx, ny) or 1
        nx, ny = nx / d * 0.16, ny / d * 0.16
        p = smooth_closed([(tx, ty), (mx + nx, my + ny), (ex, ey), (mx - nx, my - ny)])
        it.add("Palms", Shape(p, fill=shade(leaf, 0.12 if math.sin(a) < 0 else -0.12)))
    for k in range(3):
        it.add("Palms", Shape(circle(tx + (k - 1) * 0.09, ty + 0.08, 0.08), fill="#6D4C41"))
    return it


def _umbrella(sc, u, v, cols, r=0.7):
    it = sc.item(u - r, v - r, 0, u + r, v + r, 1.4)
    a, b = P(u, v, 0), P(u, v, 1.3)
    it.add("Umbrellas", Shape(Path().M(*a).L(*b), stroke="#ECEFF1", width=0.05))
    cx, cy = P(u, v, 1.1)
    tx, ty = P(u, v, 1.4)
    rx, ry = r * 1.2, r * 0.6
    n = 8
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        p0 = (cx + rx * math.cos(a0), cy + ry * math.sin(a0))
        p1 = (cx + rx * math.cos(a1), cy + ry * math.sin(a1))
        it.add("Umbrellas", Shape(polygon([(tx, ty), p0, p1]), fill=cols[k % 2] if k < n / 2 else shade(cols[k % 2], -0.15)))
    for k in range(n):
        a0, a1 = math.pi + math.pi * k / n, math.pi + math.pi * (k + 1) / n
        p0 = (cx + rx * math.cos(a0), cy + ry * math.sin(a0))
        p1 = (cx + rx * math.cos(a1), cy + ry * math.sin(a1))
        it.add("Umbrellas", Shape(polygon([(tx, ty), p0, p1]), fill=shade(cols[k % 2], 0.1)))
    for k in range(n):        # the near half again so it sits in front of the far half
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        p0 = (cx + rx * math.cos(a0), cy + ry * math.sin(a0))
        p1 = (cx + rx * math.cos(a1), cy + ry * math.sin(a1))
        it.add("Umbrellas", Shape(polygon([(tx, ty), p0, p1]), fill=cols[k % 2] if k < n / 2 else shade(cols[k % 2], -0.15)))
    return it


def beach(rng, W, H, pal, style="iso_beach"):
    light = _pick_light(rng, [5, 2, 2.5, 0.6, 0.8, 1])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng)
    sc = Scene()
    nu, nv = 12.0, 10.0
    sand = rng.choice(["#F3D9A4", "#EED3A0", "#F6E3B8", "#E9C88F"])
    sea = rng.choice(["#29B6F6", "#26C6DA", "#039BE5", "#4DD0E1"])
    g = sc.box(0, 0, -0.6, nu, nv, 0.6, sand, "Ground", left=shade(sand, -0.15), right=shade(sand, -0.3))
    # the shore curve splits the top: sea on the near (+v) part
    shore = [(u, 5.5 + 0.7 * math.sin(u / nu * 6.0 + rng.uniform(0, 1)) + 0.3 * math.sin(u * 1.7), 0.002) for u in [nu * i / 40 for i in range(41)]]
    sc.quad(g, shore + [(nu, nv, 0.002), (0, nv, 0.002)], sea, "Sea")
    sc.quad(g, [(u, v + 0.6, 0.003) for u, v, _ in shore] + [(nu, nv, 0.003), (0, nv, 0.003)], shade(sea, -0.12), "Sea")
    sc.quad(g, [(u, v + 2.2, 0.004) for u, v, _ in shore] + [(nu, nv, 0.004), (0, nv, 0.004)], shade(sea, -0.25), "Sea")
    _flat_stroke(g, [(u, v - 0.05, 0.005) for u, v, _ in shore], "#FFFFFF", 0.09, "Sea")
    _flat_stroke(g, [(u, v + 0.35, 0.005) for u, v, _ in shore[5:30]], mix("#FFFFFF", sea, 0.4), 0.04, "Sea")
    sc.on_left(g, nv, 0, -0.6, nu, 0, shade(sea, -0.3), "Sea")
    sc.on_right(g, nu, shore[-1][1], -0.6, nv, 0, shade(sea, -0.42), "Sea")
    for k in range(10):                   # little wave marks
        u, v = rng.uniform(0.5, nu - 0.5), rng.uniform(6.8, nv - 0.4)
        _flat_stroke(g, [(u, v, 0.006), (u + 0.25, v - 0.05, 0.006), (u + 0.5, v, 0.006)], mix("#FFFFFF", sea, 0.5), 0.03, "Sea")
    # palms, umbrellas, towels, loungers, lifeguard tower, boat, sandcastle, ball
    for (u, v) in rng.sample([(1.0, 1.2), (2.2, 0.8), (10.8, 1.0), (9.6, 1.8), (0.9, 3.4), (11.2, 3.2)], rng.randint(3, 5)):
        _palm(sc, u, v, rng.uniform(2.0, 2.8), rng)
    ucols = [(rng.choice(acc[:3] + ["#E53935", "#FB8C00"]), "#FFFFFF") for _ in range(3)]
    spots = rng.sample([(3.5, 3.2), (5.5, 2.6), (7.5, 3.4), (4.8, 4.4), (8.8, 4.2)], 3)
    for (u, v), cols in zip(spots, ucols):
        _umbrella(sc, u, v, cols)
        tw = sc.item(u + 0.3, v - 0.3, 0, u + 0.9, v + 0.9, 0.01)
        stripes = cols[0], rng.choice(["#FFFFFF", "#FFEB3B", "#4FC3F7"])
        for k in range(5):
            sc.quad(tw, [(u + 0.3 + k * 0.12, v - 0.4, 0.008), (u + 0.42 + k * 0.12, v - 0.4, 0.008), (u + 0.42 + k * 0.12, v + 0.8, 0.008),
                         (u + 0.3 + k * 0.12, v + 0.8, 0.008)], stripes[k % 2], "Towels")
    lu, lv = rng.choice([(2.5, 4.2), (10.0, 4.6)])
    lt = sc.box(lu, lv, 0.9, 0.9, 0.9, 0.7, "#FFFFFF", "Tower")
    sc.gable(lu, lv, 1.6, 0.9, 0.9, 0.35, "#E53935", "u", it=lt)
    for (a, b) in ((lu, lv), (lu + 0.85, lv), (lu, lv + 0.85), (lu + 0.85, lv + 0.85)):
        sc.box(a, b, 0, 0.06, 0.06, 0.9, "#8D6E63", "Tower", it=lt)
    sc.on_left(lt, lv + 0.9, lu + 0.1, 1.0, lu + 0.8, 1.15, "#E53935")
    bu, bv = rng.uniform(3, 8), rng.uniform(8.0, 9.0)
    bt = sc.item(bu, bv, 0, bu + 1.6, bv + 0.6, 1.8)
    hull = [P(bu, bv + 0.3, 0.25), P(bu + 1.6, bv + 0.3, 0.25), P(bu + 1.35, bv + 0.3, 0), P(bu + 0.15, bv + 0.3, 0)]
    bt.add("Boat", Shape(polygon(hull), fill=rng.choice(["#6D4C41", "#ECEFF1", "#1E88E5"])))
    m0, m1 = P(bu + 0.8, bv + 0.3, 0.25), P(bu + 0.8, bv + 0.3, 1.7)
    bt.add("Boat", Shape(Path().M(*m0).L(*m1), stroke="#5D4037", width=0.04))
    bt.add("Boat", Shape(polygon([m1, P(bu + 0.8, bv + 0.3, 0.4), P(bu + 1.5, bv + 0.3, 0.4)]), fill="#FFFFFF"))
    bt.add("Boat", Shape(polygon([m1, P(bu + 0.8, bv + 0.3, 0.45), P(bu + 0.2, bv + 0.3, 0.45)]), fill=rng.choice(acc[:2] + ["#FF7043"])))
    cu, cv = rng.uniform(5.5, 8.5), rng.uniform(4.6, 5.0)
    cs = sc.box(cu, cv, 0, 0.6, 0.6, 0.3, shade(sand, -0.1), "Castle")
    sc.box(cu + 0.15, cv + 0.15, 0.3, 0.3, 0.3, 0.25, shade(sand, -0.1), "Castle", it=cs)
    for (a, b) in ((cu, cv), (cu + 0.45, cv), (cu, cv + 0.45), (cu + 0.45, cv + 0.45)):
        sc.box(a, b, 0.3, 0.15, 0.15, 0.12, shade(sand, -0.1), "Castle", it=cs)
    x, y = P(rng.uniform(4, 9), rng.uniform(1.5, 4), 0.18)
    ball = sc.item(0, 0, 0, 0, 0, 0)
    ball.b = (5.0, 3.0, 0, 5.3, 3.3, 0.3)
    for k, c in enumerate(["#E53935", "#FFFFFF", "#1E88E5", "#FFFFFF", "#FDD835", "#FFFFFF"]):
        a0, a1 = k / 6 * 2 * math.pi, (k + 1) / 6 * 2 * math.pi
        ball.add("Ball", Shape(polygon([(x, y)] + [(x + 0.17 * math.cos(a0 + (a1 - a0) * i / 6), y + 0.17 * math.sin(a0 + (a1 - a0) * i / 6)) for i in range(7)]), fill=c))
    _people(sc, rng, [(rng.uniform(2, 10), rng.uniform(5.8, 7.5)) for _ in range(rng.randint(2, 4))], z=-0.1)
    _people(sc, rng, [(rng.uniform(3, 9), rng.uniform(2.5, 4.8)) for _ in range(rng.randint(1, 3))])
    sc.render(doc, box, fill=rng.choice([1.0, 1.0, 1.16]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Tropical Beach at {ln}", ["beach", "palm trees", "beach umbrellas", "sea", "sailboat",
                       "lifeguard tower"], ["summer", "vacation", "holiday", "tropical", "travel", "seaside", "resort", "coast", ln.lower()],
                       [sand, sea], bg, ("Holidays", "Nature"))


# ==================================================================== balloons
def _balloon(sc, u, v, z, size, cols, light, rng):
    """A hot air balloon: gores shaded from the light side, a rim highlight, ropes and a wicker basket."""
    it = sc.item(u - size, v - size, z - size * 1.4, u + size, v + size, z + size * 1.2)
    cx, cy = P(u, v, z)
    R = size
    ang = LIGHTS[light][5]                    # where the light comes from, as an angle on screen
    lx = math.cos(ang)
    prof = []                                 # envelope radius from top (t=0) to the neck (t=1)
    for i in range(25):
        t = i / 24
        a = t * math.pi * 0.78
        r = R * math.sin(a + 0.32) * (1.0 - 0.55 * max(0, t - 0.55) / 0.45)
        prof.append((cy - R * 1.05 + t * R * 2.1, max(r, R * 0.18 if t > 0.95 else r)))
    ng = rng.choice([10, 12, 14])
    pattern = rng.choice(["stripes", "stripes", "bands", "zigzag", "solid"])
    for gi in range(ng):
        p0 = -math.pi / 2 + math.pi * gi / ng
        p1 = -math.pi / 2 + math.pi * (gi + 1) / ng
        pm = (p0 + p1) / 2
        light_k = 0.5 + 0.5 * (math.sin(pm) * lx)       # +1 when facing the light
        base = cols[gi % len(cols)] if pattern in ("stripes", "zigzag") else cols[0]
        f = shade(base, -0.35 + 0.45 * light_k)
        left = [(cx + r * math.sin(p0), y) for y, r in prof]
        right = [(cx + r * math.sin(p1), y) for y, r in prof]
        it.add("Balloons", Shape(polygon(left + right[::-1]), fill=f))
        if pattern == "bands":
            for (t0, t1), bc in (((0.35, 0.5), cols[1 % len(cols)]), ((0.62, 0.7), cols[2 % len(cols)])):
                i0, i1 = int(t0 * 24), int(t1 * 24)
                l2 = [(cx + r * math.sin(p0), y) for y, r in prof[i0:i1 + 1]]
                r2 = [(cx + r * math.sin(p1), y) for y, r in prof[i0:i1 + 1]]
                it.add("Balloons", Shape(polygon(l2 + r2[::-1]), fill=shade(bc, -0.35 + 0.45 * light_k)))
        elif pattern == "zigzag" and gi % 2 == 0:
            i0, i1 = 8, 14
            l2 = [(cx + r * math.sin(p0), y) for y, r in prof[i0:i1 + 1]]
            r2 = [(cx + r * math.sin(p1), y) for y, r in prof[i0:i1 + 1]]
            it.add("Balloons", Shape(polygon([l2[0], r2[len(r2) // 2], l2[-1]]), fill=shade(cols[-1], -0.35 + 0.45 * light_k)))
    if LIGHTS[light][3] > 0.15:               # warm rim on the lit edge at sunset and golden hour
        side = 1 if lx > 0 else -1
        rim = [(cx + side * r * 0.98, y) for y, r in prof[2:20]]
        it.add("Balloons", Shape(smooth_open(rim), stroke=mix(LIGHTS[light][4], "#FFFFFF", 0.3), width=R * 0.05, cap="round"))
    hx = cx - lx * R * 0.35
    ny = prof[-1][0]
    nr = prof[-1][1]
    by = ny + R * 0.55
    bw = R * 0.32
    for sx in (-1, 1):
        it.add("Balloons", Shape(Path().M(cx + sx * nr, ny).L(cx + sx * bw * 0.9, by), stroke="#5D4037", width=R * 0.018))
    it.add("Balloons", Shape(rect(cx - nr, ny - R * 0.03, nr * 2, R * 0.07), fill="#6D4C41"))
    bb = sc.box(u - bw * 0.6, v - bw * 0.6, z - R * 1.6, bw * 1.2, bw * 1.2, bw * 0.9, "#A1887F", "Balloons", it=it)
    del bb
    # the basket sits under the neck in screen space: place a small box there
    return it


def balloons(rng, W, H, pal, style="iso_balloons"):
    light = _pick_light(rng, [3, 3, 3, 1.2, 1, 2])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    _sky(doc, W, H, light, rng, stars=True)
    sc = Scene()
    nu, nv = 12.0, 10.0
    grass = rng.choice(GRASS)
    g = sc.box(0, 0, -0.5, nu, nv, 0.5, grass, "Ground", left=shade("#8D6E63", 0), right=shade("#6D4C41", 0))
    fields = [shade(grass, 0.1), shade(grass, -0.08), "#D4C26A", "#C5E1A5", "#A5D6A7"]
    for i in range(4):                         # a patchwork of fields
        for j in range(3):
            if rng.random() < 0.75:
                sc.on_top(g, 0.001, 0.3 + i * 2.9, 0.3 + j * 3.2, 0.3 + i * 2.9 + 2.7, 0.3 + j * 3.2 + 3.0, rng.choice(fields), "Fields")
    river_v = rng.uniform(3.5, 6.5)
    rv = [(u, river_v + 0.8 * math.sin(u * 0.7), 0.002) for u in [nu * i / 30 for i in range(31)]]
    _flat_stroke(g, rv, "#4FC3F7", 0.55, "River")
    for k in range(rng.randint(10, 16)):
        sc.tree(rng.uniform(0.4, nu - 0.4), rng.uniform(0.4, nv - 0.4), 0, rng.uniform(0.5, 0.9), rng.choice(GRASS + ["#2E7D32", "#558B2F"]),
                rng.choice(["round", "pine", "bush"]))
    for k in range(rng.randint(2, 4)):
        u, v = rng.uniform(1, nu - 2), rng.uniform(1, nv - 2)
        hs = sc.box(u, v, 0, 0.8, 0.6, 0.5, rng.choice([WALL, "#FFF3E0"]), "Houses")
        sc.gable(u, v, 0.5, 0.8, 0.6, 0.35, rng.choice(["#E57373", "#8D6E63", "#5C6BC0"]), "u", it=hs)
        if light in ("night", "dusk"):
            x, y = P(u + 0.4, v + 0.6, 0.25)
            _lamp(hs, x, y, 0.06, "#FFE082")
    cols_sets = [["#E53935", "#FFFFFF", "#1E88E5"], ["#FDD835", "#E53935"], ["#26A69A", "#FF8A80", "#FFD54F"], ["#7E57C2", "#FFCA28"],
                 ["#FF7043", "#FFF59D", "#4DB6AC"], ["#EC407A", "#FFFFFF"], ["#42A5F5", "#FFEE58", "#EF5350"]]
    if acc:
        cols_sets.append(acc[:3])
        cols_sets.append([acc[0], "#FFFFFF"])
    n = rng.randint(5, 8)
    for k in range(n):                        # kept low over the land, so the whole scene fills the frame
        u, v = rng.uniform(1, nu - 1), rng.uniform(1, nv - 1)
        z = rng.uniform(2.2, 4.6)
        size = rng.uniform(0.9, 1.4) * (1.1 if z > 4 else 1.0)
        _balloon(sc, u, v, z, size, rng.choice(cols_sets), light, rng)
    sc.render(doc, box, fill=rng.choice([1.0, 1.0, 1.16]))
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, f"Isometric Hot Air Balloons at {ln}", ["hot air balloons", "countryside", "fields", "river", "village"],
                       ["travel", "adventure", "flight", "festival", "sky", "freedom", "landscape", "summer", ln.lower()],
                       [c for c in cols_sets[0]], bg, ("Transportation", "Nature"))


# ==================================================================== reef cutaway
def _fish(it, x, y, L, col, rng, facing=1, light_x=-1.0):
    """A side-view fish with a lighter belly, tail and fins, stripes or spots, and an eye."""
    kind = rng.choice(["round", "long", "tall", "clown"])
    hgt = {"round": 0.55, "long": 0.32, "tall": 0.75, "clown": 0.5}[kind] * L
    f = facing
    body = smooth_closed([(x + f * L * 0.5, y), (x + f * L * 0.2, y - hgt * 0.5), (x - f * L * 0.25, y - hgt * 0.42),
                          (x - f * L * 0.45, y), (x - f * L * 0.25, y + hgt * 0.42), (x + f * L * 0.2, y + hgt * 0.5)])
    tail = polygon([(x - f * L * 0.4, y), (x - f * L * 0.75, y - hgt * 0.55), (x - f * L * 0.65, y), (x - f * L * 0.75, y + hgt * 0.55)])
    dark, lite = shade(col, -0.3), mix(col, "#FFFFFF", 0.45)
    it.add("Fish", Shape(tail, fill=dark))
    it.add("Fish", Shape(polygon([(x + f * L * 0.1, y - hgt * 0.45), (x - f * L * 0.2, y - hgt * 0.8), (x - f * L * 0.28, y - hgt * 0.4)]), fill=dark))
    it.add("Fish", Shape(body, fill=col))
    belly = smooth_closed([(x + f * L * 0.45, y + hgt * 0.05), (x + f * L * 0.1, y + hgt * 0.42), (x - f * L * 0.35, y + hgt * 0.15),
                           (x - f * L * 0.1, y + hgt * 0.12)])
    it.add("Fish", Shape(belly, fill=lite))
    if kind == "clown":
        for k in (0.15, -0.15):
            it.add("Fish", Shape(ellipse(x + f * L * k, y, L * 0.05, hgt * 0.44), fill="#FFFFFF"))
    elif rng.random() < 0.5:
        for k in range(3):
            it.add("Fish", Shape(ellipse(x + f * L * (0.1 - k * 0.15), y, L * 0.03, hgt * 0.36), fill=dark))
    else:
        for _ in range(5):
            it.add("Fish", Shape(circle(x + f * L * rng.uniform(-0.25, 0.25), y + hgt * rng.uniform(-0.3, 0.1), L * 0.03), fill=lite))
    it.add("Fish", Shape(polygon([(x + f * L * 0.05, y + hgt * 0.1), (x - f * L * 0.12, y + hgt * 0.32), (x - f * L * 0.05, y + hgt * 0.05)]), fill=dark))
    ex, ey = x + f * L * 0.3, y - hgt * 0.1
    it.add("Fish", Shape(circle(ex, ey, L * 0.07), fill="#FFFFFF"))
    it.add("Fish", Shape(circle(ex + f * L * 0.015, ey, L * 0.04), fill="#1A1A2E"))
    it.add("Fish", Shape(Path().M(x + f * L * 0.1, y - hgt * 0.35).L(x + f * L * 0.1, y + hgt * 0.35), stroke=shade(col, -0.15), width=L * 0.02))


def reef(rng, W, H, pal, style="iso_reef"):
    """An underwater cutaway block: sand floor, rocks, coral, seaweed and shells inside a glass-like block of sea,
    with schools of fish, a turtle-shaped rock and light rays from the surface."""
    light = rng.choice(["day", "day", "golden", "dawn"])
    bg, acc = _colors(rng, pal, 0.0)
    doc, box = _frame(W, H, bg)
    if rng.random() < 0.5:
        _sky(doc, W, H, light, rng, stars=False)
    else:                                          # a plain backdrop from the palette, light to lighter
        b0 = bg if luminance(bg) > 0.5 else mix(bg, "#FFFFFF", 0.7)
        for i in range(60):
            doc.add("Sky", Shape(rect(0, H * i / 60, W, H - H * i / 60), fill=mix(shade(b0, -0.08), mix(b0, "#FFFFFF", 0.5), i / 59)))
    sc = Scene()
    nu, nv, dz = 8.0, 8.0, 5.0
    sea = rng.choice(["#1E88E5", "#0288D1", "#00838F", "#1565C0", "#00ACC1"])
    deep = shade(sea, -0.35)
    sand = rng.choice(["#E8CFA0", "#F0D9AE", "#D9BC8A"])
    # far walls of water (visible from inside the cut) drawn as the back of the block
    back = sc.item(-0.01, -0.01, -1.0, nu, nv, dz)
    n = 10
    for k in range(n):
        z0, z1 = dz * k / n, dz * (k + 1) / n
        c = mix(deep, sea, k / (n - 1))
        sc.quad(back, [(0, 0, z0), (nu, 0, z0), (nu, 0, z1), (0, 0, z1)], c, "Water")
        sc.quad(back, [(0, 0, z0), (0, nv, z0), (0, nv, z1), (0, 0, z1)], shade(c, -0.08), "Water")
    for k in range(5):                             # light rays falling from the surface
        u = rng.uniform(0.5, nu - 1.5)
        sc.quad(back, [(u, 0, dz), (u + 0.5, 0, dz), (u + 1.2, 0, 0.3), (u + 0.6, 0, 0.3)], mix("#FFFFFF", sea, 0.82), "Water")
    floor = sc.box(0, 0, -1.0, nu, nv, 1.0, sand, "Floor", left=shade(sand, -0.15), right=shade(sand, -0.3))
    for k in range(3):
        sc.on_left(floor, nv, 0, -1.0 + k * 0.33, nu, -1.0 + k * 0.33 + 0.12, shade(sand, -0.25), "Floor")
    for _ in range(25):
        u, v = rng.uniform(0.3, nu - 0.3), rng.uniform(0.3, nv - 0.3)
        sc.on_top(floor, 0.002, u, v, u + 0.08, v + 0.08, shade(sand, -0.12), "Floor")
    # rocks
    for _ in range(rng.randint(3, 5)):
        u, v = rng.uniform(0.5, nu - 1.5), rng.uniform(0.5, nv - 1.5)
        rc = rng.choice(["#78909C", "#8D6E63", "#607D8B", "#7E6B8F"])
        rk = None
        for k in range(rng.randint(2, 4)):          # a cluster of rounded stones
            rk = sc.cyl(u + rng.uniform(-0.3, 0.3), v + rng.uniform(-0.3, 0.3), 0, rng.uniform(0.22, 0.42), rng.uniform(0.2, 0.5),
                        shade(rc, rng.uniform(-0.1, 0.1)), "Rocks", it=rk)
    # coral and seaweed
    coral_cols = ["#FF7043", "#F06292", "#FFB74D", "#BA68C8", "#FF8A65", "#4DB6AC"] + acc[:2]
    for _ in range(rng.randint(12, 18)):
        u, v = rng.uniform(0.4, nu - 0.4), rng.uniform(0.4, nv - 0.4)
        kind = rng.choice(["branch", "brain", "fan", "tube"])
        c = rng.choice(coral_cols)
        if kind == "brain":
            sc.cyl(u, v, 0, rng.uniform(0.3, 0.5), 0.3, c, "Coral")
        elif kind == "tube":
            it = None
            for k in range(rng.randint(3, 5)):
                it = sc.cyl(u + rng.uniform(-0.25, 0.25), v + rng.uniform(-0.25, 0.25), 0, 0.09, rng.uniform(0.4, 1.0), c, "Coral", it=it)
        else:
            it = sc.item(u - 0.5, v - 0.05, 0, u + 0.5, v + 0.05, 1.4)
            def br(x, y, z, a, L, d):
                if d == 0:
                    return
                x2, z2 = x + L * math.cos(a), z + L * math.sin(a)
                _flat_stroke(it, [(x, v, z), (x2, v, z2)], c, 0.12 * (d / 3 + 0.3), "Coral")
                br(x2, y, z2, a - 0.45, L * 0.7, d - 1)
                br(x2, y, z2, a + 0.45, L * 0.7, d - 1)
            if kind == "branch":
                br(u, v, 0, math.pi / 2, 0.7, 4)
            else:
                pts = [P(u + 0.6 * math.cos(t), v, 0.1 + 0.9 * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]]
                it.add("Coral", Shape(polygon([P(u, v, 0)] + pts), fill=shade(c, 0.05)))
                for t in [math.pi * i / 8 for i in range(1, 8)]:
                    _flat_stroke(it, [(u, v, 0), (u + 0.6 * math.cos(t), v, 0.1 + 0.9 * math.sin(t))], shade(c, -0.25), 0.03, "Coral")
    for _ in range(rng.randint(5, 9)):
        u, v = rng.uniform(0.3, nu - 0.3), rng.uniform(0.3, nv - 0.3)
        it = sc.item(u - 0.2, v - 0.05, 0, u + 0.2, v + 0.05, 2.5)
        h = rng.uniform(1.2, 2.6)
        pts = [P(u + 0.2 * math.sin(k * 0.9 + rng.uniform(0, 1)), v, h * k / 8) for k in range(9)]
        it.add("Seaweed", Shape(smooth_open(pts), stroke=rng.choice(["#43A047", "#2E7D32", "#66BB6A", "#558B2F"]), width=0.12, cap="round"))
    # starfish and shells on the sand
    for _ in range(rng.randint(2, 4)):
        u, v = rng.uniform(0.5, nu - 0.5), rng.uniform(2, nv - 0.5)
        it = sc.item(u - 0.15, v - 0.15, 0, u + 0.15, v + 0.15, 0.02)
        x, y = P(u, v, 0.01)
        it.add("Shells", Shape(star(x, y, 0.2, 0.08, 5), fill=rng.choice(["#FF7043", "#FFB74D", "#F06292"])))
    # fish, in schools
    ang = LIGHTS[light][5]
    fish_cols = ["#FFB300", "#FF7043", "#29B6F6", "#AB47BC", "#EF5350", "#FFEE58", "#26A69A"] + acc[:2]
    for _ in range(rng.randint(4, 7)):
        u, v, z = rng.uniform(1, nu - 1), rng.uniform(1, nv - 1), rng.uniform(1.0, dz - 0.6)
        c = rng.choice(fish_cols)
        face = rng.choice([-1, 1])
        count = rng.choice([1, 1, 3, 5])
        size = rng.uniform(0.6, 0.9) if count > 1 else rng.uniform(1.0, 1.6)
        for k in range(count):
            du, dv, dz_ = rng.uniform(-0.8, 0.8), rng.uniform(-0.6, 0.6), rng.uniform(-0.5, 0.5)
            uu, vv, zz = min(nu - 0.3, max(0.3, u + du)), min(nv - 0.3, max(0.3, v + dv)), min(dz - 0.3, max(0.5, z + dz_))
            it = sc.item(uu - 0.2, vv - 0.2, zz - 0.2, uu + 0.2, vv + 0.2, zz + 0.2)
            x, y = P(uu, vv, zz)
            _fish(it, x, y, size, c, rng, face, math.cos(ang))
    for _ in range(18):                          # bubbles
        u, v, z = rng.uniform(0.3, nu - 0.3), rng.uniform(0.3, nv - 0.3), rng.uniform(0.5, dz)
        it = sc.item(u, v, z, u + 0.01, v + 0.01, z + 0.01)
        x, y = P(u, v, z)
        r = rng.uniform(0.04, 0.1)
        it.add("Bubbles", Shape(circle(x, y, r), stroke=mix("#FFFFFF", sea, 0.3), width=r * 0.3))
    # the cut edges and the water surface
    top = sc.item(0, 0, dz, nu, nv, dz + 0.01)
    surf = [P(0, 0, dz), P(nu, 0, dz), P(nu, nv, dz), P(0, nv, dz)]
    top.add("Surface", Shape(polygon(surf), stroke=mix("#FFFFFF", sea, 0.2), width=0.06))
    for k in range(1, 6):
        z = dz * k / 6
        del z
    edge = sc.item(nu, nv, -1, nu + 0.01, nv + 0.01, dz)
    for a, b in ((P(nu, nv, 0), P(nu, nv, dz)), (P(0, nv, 0), P(0, nv, dz)), (P(nu, 0, 0), P(nu, 0, dz))):
        edge.add("Surface", Shape(Path().M(*a).L(*b), stroke=mix("#FFFFFF", sea, 0.4), width=0.04))
    sc.render(doc, box, fill=0.98)
    _tint(doc, light)
    ln = LIGHT_NAMES[light]
    return doc, _iinfo(style, "Isometric Coral Reef Cutaway with Tropical Fish", ["coral reef", "tropical fish", "seaweed", "underwater",
                       "sand floor", "bubbles"], ["ocean", "sea", "marine life", "aquarium", "underwater", "nature", "diving", "sea life"],
                       [sea, sand], bg, ("Animals/Wildlife", "Nature"))


STYLES = {"iso_track": "Running track stadium (isometric)", "iso_court": "Sports courts and fields (isometric)",
          "iso_construction": "Construction site (isometric)", "iso_beach": "Beach (isometric)",
          "iso_balloons": "Hot air balloons (isometric)", "iso_reef": "Coral reef cutaway (isometric)"}
GENERATORS = {"iso_track": lambda rng, W, H, pal: track(rng, W, H, pal, "iso_track"), "iso_court": court,
              "iso_construction": construction, "iso_beach": beach, "iso_balloons": balloons, "iso_reef": reef}
