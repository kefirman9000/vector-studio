"""Clean, glossy isometric scenes in the style of modern flat 3D stock vectors:
- tech_devices: a set of devices on white - an open laptop, a phone standing up, a wifi router with antennas,
  a server stack with a cloud on top, a coffee mug, a monitor and a tablet - with rounded corners and screens
  showing soft wave or facet wallpapers;
- town_blocks: a bright city district - blocks with sidewalks and grass, roads with dashed lines and crosswalks,
  colourful buildings with window grids and roof units, a park with a fountain, paths, a gazebo and trees,
  and cars on the roads.
Rounded objects are built as prisms over rounded outlines, each side face shaded by which way it points."""
import math

from .core import Doc, Shape, Path, rect, polygon, circle, ellipse, smooth_closed, shade, mix, luminance
from .iso import Scene, P, _frame, _info


# ======================================================================== rounded prisms
def _add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def _rr(o, ax, bx, w, h, r, n=5):
    """A rounded rectangle in the plane through o spanned by unit vectors ax, bx (w along ax, h along bx)."""
    r = min(r, w / 2, h / 2)
    pts = []
    for (cx, cy, a0) in ((w - r, r, -math.pi / 2), (w - r, h - r, 0.0), (r, h - r, math.pi / 2), (r, r, math.pi)):
        for i in range(n + 1):
            a = a0 + math.pi / 2 * i / n
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            pts.append(_add(_add(o, ax, x), bx, y))
    return pts


def _face_col(col, n):
    nu, nv, nz = n
    L = math.sqrt(nu * nu + nv * nv + nz * nz) or 1
    nu, nv, nz = nu / L, nv / L, nz / L
    pu, pv, pz = max(nu, 0) ** 2, max(nv, 0) ** 2, max(nz, 0) ** 2
    tot = pu + pv + pz or 1
    return shade(col, (-0.3 * pu - 0.13 * pv + 0.0 * pz) / tot)


def _prism(it, base, e, col, layer="Devices", cap=None, side=None):
    """A prism over a convex outline `base` (3D points) extruded by e. Draws the visible sides, then the cap."""
    n = len(base)
    c = tuple(sum(p[k] for p in base) / n for k in range(3))
    for i in range(n):
        a, b = base[i], base[(i + 1) % n]
        ed = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        nr = (ed[1] * e[2] - ed[2] * e[1], ed[2] * e[0] - ed[0] * e[2], ed[0] * e[1] - ed[1] * e[0])
        mid = ((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1], (a[2] + b[2]) / 2 - c[2])
        if nr[0] * mid[0] + nr[1] * mid[1] + nr[2] * mid[2] < 0:
            nr = (-nr[0], -nr[1], -nr[2])
        if nr[0] + nr[1] + nr[2] <= 1e-9:
            continue
        pts = [P(*a), P(*b), P(*_add(b, e)), P(*_add(a, e))]
        it.add(layer, Shape(polygon(pts), fill=_face_col(side or col, nr), stroke=_face_col(side or col, nr), width=0.004))
    front = e[0] + e[1] + e[2] > 0
    capn = e if front else (-e[0], -e[1], -e[2])
    cp = [P(*_add(p, e)) if front else P(*p) for p in base]
    it.add(layer, Shape(polygon(cp), fill=cap or _face_col(col, capn)))
    return [(_add(p, e) if front else p) for p in base]


def _place(it, layer, shapes, w, h, corners):
    """Map 2D shapes drawn in w x h onto a world quad: corners = TL, TR, BR, BL (3D)."""
    from .finance10 import _place_item
    _place_item(it, layer, shapes, w, h, [P(*q) for q in corners])


def _wallpaper(rng, w, h, base, kind):
    d = Doc(w, h, base)
    add = lambda sh: d.add("W", sh)          # noqa: E731
    add(Shape(rect(0, 0, w, h), fill=shade(base, -0.05)))
    light = mix(base, "#FFFFFF", 0.45)
    deep = shade(base, -0.25)
    if kind == "waves":
        for k in range(4):
            y0 = h * (0.25 + 0.17 * k)
            amp = h * rng.uniform(0.06, 0.14)
            ph = rng.uniform(0, math.tau)
            pts = [(w * i / 20, y0 + amp * math.sin(i / 20 * math.pi * 2 * rng.uniform(0.7, 1.0) + ph)) for i in range(21)]
            pts += [(w, h), (0, h)]
            add(Shape(polygon(pts), fill=mix(light, deep, k / 3)))
    else:
        pts = [(rng.uniform(0, w), rng.uniform(0, h)) for _ in range(7)]
        for k in range(len(pts) - 2):
            add(Shape(polygon([pts[k], pts[k + 1], pts[k + 2]]), fill=mix(light, deep, rng.random())))
        add(Shape(polygon([(0, h * 0.4), (w, h * 0.2), (w, h * 0.55), (0, h * 0.8)]), fill=mix(base, "#FFFFFF", 0.25)))
        add(Shape(polygon([(0, h * 0.8), (w, h * 0.55), (w, h), (0, h)]), fill=mix(base, "#FFFFFF", 0.4)))
    return [sh for _, ss in d.layers for sh in ss]


def _shadow(sc, u, v, du, dv, col, r=0.3):
    it = sc.item(u - 0.2, v - 0.2, -0.02, u + du + 0.4, v + dv + 0.4, -0.01)
    pts = _rr((u + 0.1, v + 0.15, 0), (1, 0, 0), (0, 1, 0), du + 0.2, dv + 0.15, r)
    it.add("Shadows", Shape(polygon([P(*p) for p in pts]), fill=col))


# ======================================================================== devices
def _laptop(sc, u, v, acc, rng, shc):
    w, d = 3.2, 2.2
    _shadow(sc, u, v, w, d, shc)
    it = sc.item(u, v - 0.6, 0, u + w, v + d, 2.2)
    silver = rng.choice(["#D7DCE3", "#C9D0D9", "#E3E7EC", "#3A4150"])
    # screen: hinge along the back edge, leaning back a little
    a = math.radians(rng.uniform(8, 18))
    tb = (0, -math.sin(a), math.cos(a))
    th = (0, math.cos(a) * 0.06, math.sin(a) * 0.06)
    sh_ = 2.0
    o = (u + 0.05, v + 0.05, 0.12)
    front = _prism(it, _rr(o, (1, 0, 0), tb, w - 0.1, sh_, 0.12), th, "#1F2430")
    m = 0.1
    corner = lambda x, y: _add(_add(_add(o, (1, 0, 0), x), tb, y), th)          # noqa: E731
    _place(it, "Devices", _wallpaper(rng, 600, 380, acc, rng.choice(["waves", "facets"])), 600, 380,
           [corner(m, sh_ - m), corner(w - 0.1 - m, sh_ - m), corner(w - 0.1 - m, m * 1.4), corner(m, m * 1.4)])
    x, y = P(*corner((w - 0.1) / 2, sh_ - m / 2))
    it.add("Devices", Shape(circle(x, y, 0.025), fill="#4B5563"))
    del front
    # base
    top = _prism(it, _rr((u, v, 0), (1, 0, 0), (0, 1, 0), w, d, 0.15), (0, 0, 0.12), silver)
    del top
    kc = shade(silver, -0.55) if luminance(silver) > 0.4 else "#151922"
    for i in range(5):
        for j in range(13):
            a0 = u + 0.25 + j * (w - 0.5) / 13
            b0 = v + 0.25 + i * 0.22
            ww = (w - 0.5) / 13 * 0.78
            if i == 4 and 3 < j < 9:
                if j != 4:
                    continue
                ww = (w - 0.5) / 13 * 5 - (w - 0.5) / 13 * 0.22
            sc.on_top(it, 0.121, a0, b0, a0 + ww, b0 + 0.16, kc, "Devices")
    sc.on_top(it, 0.121, u + w * 0.34, v + 1.45, u + w * 0.66, v + 2.0, shade(silver, -0.08), "Devices")
    return it


def _phone(sc, u, v, acc, rng, shc):
    w, h, t = 1.5, 3.1, 0.14
    _shadow(sc, u, v, w, t + 0.2, shc, 0.1)
    it = sc.item(u, v, 0, u + w, v + t, h)
    body = rng.choice(["#1F2430", "#2B3140", "#E5E7EB"])
    o = (u, v, 0)
    _prism(it, _rr(o, (1, 0, 0), (0, 0, 1), w, h, 0.16), (0, t, 0), body)
    corner = lambda x, y: (u + x, v + t + 0.001, y)          # noqa: E731
    m = 0.06
    _place(it, "Devices", _wallpaper(rng, 300, 620, acc, rng.choice(["facets", "waves"])), 300, 620,
           [corner(m, h - m), corner(w - m, h - m), corner(w - m, m), corner(m, m)])
    pill = [P(*corner(w * 0.36, h - 0.12)), P(*corner(w * 0.64, h - 0.12)), P(*corner(w * 0.64, h - 0.2)), P(*corner(w * 0.36, h - 0.2))]
    it.add("Devices", Shape(polygon(pill), fill="#0B0D12"))
    return it


def _router(sc, u, v, acc, rng, shc):
    w, d, h = 2.4, 1.8, 0.45
    _shadow(sc, u, v, w, d, shc)
    it = sc.item(u, v, 0, u + w, v + d, 1.9)
    body = rng.choice([shade(acc, -0.45), "#1E3A5F", "#2B3140", "#E5E7EB"])
    for au in (u + 0.35, u + w - 0.45):                    # antennas behind
        a, b = P(au, v + 0.25, h * 0.7), P(au - 0.05, v + 0.05, h + 1.35)
        it.add("Devices", Shape(Path().M(*a).L(*b), stroke=shade(body, -0.35), width=0.15))
        it.add("Devices", Shape(Path().M(a[0] - 0.03, a[1]).L(b[0] - 0.03, b[1]), stroke=shade(body, -0.15), width=0.05))
    _prism(it, _rr((u, v, 0), (1, 0, 0), (0, 1, 0), w, d, 0.3), (0, 0, h), body)
    cu, cv = u + w / 2, v + d * 0.55                        # wifi sign on top, facing the viewer
    ex, ey = (0.7071, -0.7071), (-0.7071, -0.7071)
    def pt(x, y):
        return P(cu + ex[0] * x + ey[0] * y, cv + ex[1] * x + ey[1] * y, h + 0.001)
    for r in (0.25, 0.45, 0.65):
        arcp = [pt(r * math.cos(a), r * math.sin(a)) for a in [math.pi / 4 + math.pi / 2 * i / 12 for i in range(13)]]
        it.add("Devices", Shape(polygon(arcp, closed=False), stroke="#FFFFFF", width=0.09))
    x, y = pt(0, 0.05)
    it.add("Devices", Shape(ellipse(x, y, 0.07, 0.045), fill="#FFFFFF"))
    for k, lc in enumerate(["#4ADE80", "#4ADE80", "#FACC15", "#60A5FA", "#4ADE80"]):
        x, y = P(u + 0.7 + k * 0.28, v + d, h * 0.45)
        it.add("Devices", Shape(circle(x, y, 0.045), fill=lc))
    return it


def _cloud_pts(cx, cz, sc_):
    blobs = [(-1.6, 0.0, 0.9), (-0.7, 0.55, 1.15), (0.5, 0.9, 1.45), (1.6, 0.35, 1.05), (2.3, -0.1, 0.75)]
    out = []
    for k in range(80):
        t = math.tau * k / 80
        dx, dz = math.cos(t), math.sin(t)
        lo, hi = 0.0, 5.0
        for _ in range(24):
            mid = (lo + hi) / 2
            x, z = 0.3 + dx * mid, 0.2 + dz * mid
            if any((x - bx) ** 2 + (z - bz) ** 2 <= r * r for bx, bz, r in blobs) or (-1.9 <= x <= 2.5 and -0.85 <= z <= 0.1):
                lo = mid
            else:
                hi = mid
        out.append((cx + (0.3 + dx * lo) * sc_, cz + (0.2 + dz * lo) * sc_))
    return out


def _server_cloud(sc, u, v, acc, rng, shc):
    w, d = 2.0, 1.8
    _shadow(sc, u, v, w, d, shc)
    it = sc.item(u, v - 0.4, 0, u + w + 0.6, v + d, 4.6)
    body = rng.choice(["#1F2937", "#243045", "#2B3140"])
    for k in range(3):
        z = k * 0.78
        _prism(it, _rr((u, v, z), (1, 0, 0), (0, 1, 0), w, d, 0.12), (0, 0, 0.72), body)
        for q in range(3):
            a, b = P(u + 0.25, v + d, z + 0.2 + q * 0.14), P(u + 0.8, v + d, z + 0.2 + q * 0.14)
            it.add("Devices", Shape(Path().M(*a).L(*b), stroke=shade(body, 0.25), width=0.04))
        for q in range(2):
            x, y = P(u + 1.4 + q * 0.25, v + d, z + 0.36)
            it.add("Devices", Shape(ellipse(x, y, 0.06, 0.07), fill=mix(acc, "#FFFFFF", 0.3)))
    # cloud standing on the stack, extruded toward the viewer
    pts = _cloud_pts(0, 0, 0.55)
    cu0, cz0, dep = u + w * 0.55, 2.55, 0.55
    vb = v + 0.25
    back = [P(cu0 + x, vb, cz0 + z) for x, z in pts]
    frontp = [P(cu0 + x, vb + dep, cz0 + z) for x, z in pts]
    cl = mix(acc, "#FFFFFF", 0.7)
    for k in range(9):
        f = k / 8
        ring = [(b[0] + (fr[0] - b[0]) * f, b[1] + (fr[1] - b[1]) * f) for b, fr in zip(back, frontp)]
        it.add("Devices", Shape(smooth_closed(ring, tension=0.5), fill=mix(mix(acc, "#FFFFFF", 0.35), cl, f)))
    it.add("Devices", Shape(smooth_closed(frontp, tension=0.5), fill=mix(cl, "#FFFFFF", 0.4)))
    inner = [P(cu0 + 0.15 + (x - 0.15) * 0.88, vb + dep + 0.01, cz0 + 0.1 + (z - 0.1) * 0.88) for x, z in pts]
    it.add("Devices", Shape(smooth_closed(inner, tension=0.5), stroke=mix(acc, "#FFFFFF", 0.4), width=0.05))
    return it


def _mug(sc, u, v, acc, rng, shc):
    r, h = 0.75, 1.5
    it0 = sc.item(u - r - 0.1, v - r - 0.1, -0.02, u + r + 0.3, v + r + 0.3, -0.01)
    x, y = P(u + 0.1, v + 0.1, 0)
    it0.add("Shadows", Shape(ellipse(x, y, r * 1.35, r * 0.8), fill=shc))
    it = sc.item(u - r, v - r - 0.8, 0, u + r + 0.8, v + r, h)
    sc.cyl(u, v, 0, r, h, "#F3F4F6", "Devices", top="#FFFFFF", it=it)
    tx, ty = P(u, v, h)
    rx, ry = r * math.sqrt(2) * 0.866, r * math.sqrt(2) * 0.5
    it.add("Devices", Shape(ellipse(tx, ty, rx * 0.88, ry * 0.88), fill=acc))
    it.add("Devices", Shape(ellipse(tx, ty + 0.08, rx * 0.74, ry * 0.7), fill=rng.choice(["#4A2C1D", "#5B3A29", "#3E2518", "#C7A27C"])))
    # handle on the right side
    pts = []
    for i in range(13):                                 # sticks out to the screen's right: along (+u, -v)
        a = -math.pi / 2 + math.pi * i / 12
        k = r * 0.92 + 0.45 * math.cos(a)
        pts.append(P(u + k * 0.7071, v - k * 0.7071, h * 0.5 - 0.42 * math.sin(a)))
    it.add("Devices", Shape(polygon(pts, closed=False), stroke=shade(acc, -0.2), width=0.24))
    it.add("Devices", Shape(polygon(pts, closed=False), stroke=acc, width=0.14))
    return it


def _monitor(sc, u, v, acc, rng, shc):
    w, h = 3.0, 1.9
    _shadow(sc, u + 0.8, v, 1.4, 1.0, shc)
    it = sc.item(u, v - 0.2, 0, u + w, v + 1.0, 2.6)
    body = rng.choice(["#1F2430", "#D7DCE3"])
    _prism(it, _rr((u + w / 2 - 0.15, v + 0.2, 0.08), (1, 0, 0), (0, 0, 1), 0.3, 0.8, 0.05), (0, 0.1, 0), shade(body, 0.2))
    _prism(it, _rr((u + 0.8, v, 0), (1, 0, 0), (0, 1, 0), 1.4, 0.9, 0.3), (0, 0, 0.08), shade(body, 0.2))
    o = (u, v + 0.1, 0.7)
    _prism(it, _rr(o, (1, 0, 0), (0, 0, 1), w, h, 0.1), (0, 0.1, 0), body)
    c = lambda x, y: (u + x, v + 0.201, 0.7 + y)          # noqa: E731
    m = 0.08
    _place(it, "Devices", _wallpaper(rng, 600, 380, acc, rng.choice(["waves", "facets"])), 600, 380, [c(m, h - m), c(w - m, h - m), c(w - m, m * 2), c(m, m * 2)])
    return it


def _tablet(sc, u, v, acc, rng, shc):
    w, d = 2.2, 3.0
    _shadow(sc, u, v, w, d, shc)
    it = sc.item(u, v, 0, u + w, v + d, 0.1)
    _prism(it, _rr((u, v, 0), (1, 0, 0), (0, 1, 0), w, d, 0.2), (0, 0, 0.1), rng.choice(["#1F2430", "#D7DCE3"]))
    m = 0.12
    c = lambda x, y: (u + x, v + y, 0.101)          # noqa: E731
    _place(it, "Devices", _wallpaper(rng, 380, 520, acc, rng.choice(["waves", "facets"])), 380, 520, [c(m, m), c(w - m, m), c(w - m, d - m), c(m, d - m)])
    return it


DEVICES = {"laptop": (_laptop, 3.6, 2.8), "phone": (_phone, 1.6, 0.8), "router": (_router, 2.8, 2.4), "server": (_server_cloud, 2.8, 2.4),
           "mug": (_mug, 2.0, 2.0), "monitor": (_monitor, 3.4, 1.6), "tablet": (_tablet, 2.6, 3.4)}


def tech_devices(rng, W, H, pal):
    bg = "#FFFFFF" if rng.random() < 0.6 else rng.choice(["#F5F7FB", "#EEF4FF", "#F3F0FF", "#0F172A"])
    acc = rng.choice(["#2F80ED", "#3B82F6", "#2563EB", "#0EA5E9", "#6366F1", "#14B8A6", "#8B5CF6"])
    if pal.colors and rng.random() < 0.3:
        cs = [c for c in pal.colors if 0.15 < luminance(c) < 0.6]
        if cs:
            acc = cs[0]
    shc = mix(bg, mix(acc, "#3B3B6B", 0.6), 0.1 if luminance(bg) > 0.5 else -0.0) if luminance(bg) > 0.5 else shade(bg, -0.3)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    names = ["laptop", "phone", "router", "server", "mug"]
    extra = [n for n in ("monitor", "tablet") if rng.random() < 0.35]
    pool = names + extra
    rng.shuffle(pool)
    k = rng.randint(4, min(6, len(pool)))
    chosen = pool[:k]
    if "laptop" not in chosen and rng.random() < 0.7:
        chosen[0] = "laptop"
    cols = 3 if k > 4 else 2
    cell = 4.6
    for i, name in enumerate(chosen):
        r_, c_ = divmod(i, cols)
        fn, du, dv = DEVICES[name]
        u = c_ * cell + (cell - du) / 2 + r_ * 0.3
        v = r_ * cell + (cell - dv) / 2 - c_ * 0.3
        fn(sc, u, v, acc, rng, shc)
    sc.render(doc, box, fill=0.9)
    return doc, _info("tech_devices", "Isometric Technology Devices Set: Laptop, Smartphone, Router, Server and Cloud",
                      ["laptop", "smartphone", "wifi router", "server", "cloud", "coffee mug"],
                      ["technology", "devices", "gadgets", "internet", "network", "cloud computing", "work from home", "office"],
                      [acc], bg, ss=("Technology", "Objects"), tech=True)


# ======================================================================== town
BUILD = ["#3B82F6", "#22C55E", "#F97316", "#A855F7", "#14B8A6", "#F59E0B", "#EF4444", "#E5E7EB", "#60A5FA", "#34D399", "#FB923C"]


def _car(sc, u, v, along, col):
    L, Wd = 1.2, 0.6
    if along == "u":
        it = sc.item(u, v, 0, u + L, v + Wd, 0.5)
        _prism(it, _rr((u, v, 0.06), (1, 0, 0), (0, 1, 0), L, Wd, 0.12), (0, 0, 0.2), col, "Cars")
        _prism(it, _rr((u + 0.2, v + 0.04, 0.26), (1, 0, 0), (0, 1, 0), L * 0.5, Wd - 0.08, 0.1), (0, 0, 0.17), shade(col, 0.1), "Cars")
        sc.on_left(it, v + Wd - 0.04 + 0.001, u + 0.25, 0.29, u + 0.2 + L * 0.5 - 0.06, 0.4, "#1E293B", "Cars")
        sc.on_right(it, u + 0.2 + L * 0.5 + 0.001, v + 0.08, 0.29, v + Wd - 0.08, 0.4, "#334155", "Cars")
    else:
        it = sc.item(u, v, 0, u + Wd, v + L, 0.5)
        _prism(it, _rr((u, v, 0.06), (1, 0, 0), (0, 1, 0), Wd, L, 0.12), (0, 0, 0.2), col, "Cars")
        _prism(it, _rr((u + 0.04, v + 0.2, 0.26), (1, 0, 0), (0, 1, 0), Wd - 0.08, L * 0.5, 0.1), (0, 0, 0.17), shade(col, 0.1), "Cars")
        sc.on_right(it, u + Wd - 0.04 + 0.001, v + 0.25, 0.29, v + 0.2 + L * 0.5 - 0.06, 0.4, "#334155", "Cars")
        sc.on_left(it, v + 0.2 + L * 0.5 + 0.001, u + 0.08, 0.29, u + Wd - 0.08, 0.4, "#1E293B", "Cars")
    return it


def _building(sc, rng, u, v, du, dv, z, col):
    kind = rng.choice(["office", "office", "glass", "stepped", "banded"])
    if kind == "glass":
        col = rng.choice(["#3B82F6", "#2563EB", "#0EA5E9", "#60A5FA"])
    floors = rng.randint(3, 6) if kind != "glass" else rng.randint(6, 10)
    fh = 0.5
    h = floors * fh
    trim = "#F8FAFC"
    wall = col if kind != "glass" else mix(col, "#FFFFFF", 0.1)
    it = sc.box(u, v, z, du, dv, h, wall, "Buildings", top=trim)
    glass = mix("#BFDBFE", col, 0.25) if kind != "glass" else mix(col, "#FFFFFF", 0.35)
    glass2 = shade(glass, -0.2)
    for f in range(floors):
        z0 = z + f * fh
        if kind == "glass":
            for k in range(int(du / 0.3)):
                a = u + 0.05 + k * 0.3
                sc.on_left(it, v + dv, a, z0 + 0.04, a + 0.24, z0 + fh - 0.04, glass)
            for k in range(int(dv / 0.3)):
                a = v + 0.05 + k * 0.3
                sc.on_right(it, u + du, a, z0 + 0.04, a + 0.24, z0 + fh - 0.04, glass2)
            continue
        if kind == "banded":
            sc.on_left(it, v + dv, u + 0.08, z0 + 0.14, u + du - 0.08, z0 + 0.4, glass)
            sc.on_right(it, u + du, v + 0.08, z0 + 0.14, v + dv - 0.08, z0 + 0.4, glass2)
        else:
            nu_, nv_ = max(2, int(du / 0.42)), max(2, int(dv / 0.42))
            for k in range(nu_):
                a = u + 0.12 + k * (du - 0.24) / nu_
                sc.on_left(it, v + dv, a, z0 + 0.13, a + (du - 0.24) / nu_ * 0.7, z0 + 0.4, glass)
            for k in range(nv_):
                a = v + 0.12 + k * (dv - 0.24) / nv_
                sc.on_right(it, u + du, a, z0 + 0.13, a + (dv - 0.24) / nv_ * 0.7, z0 + 0.4, glass2)
        if f and kind != "banded":
            sc.on_left(it, v + dv, u, z0 - 0.02, u + du, z0 + 0.03, mix(wall, "#FFFFFF", 0.6))
            sc.on_right(it, u + du, v, z0 - 0.02, v + dv, z0 + 0.03, mix(shade(wall, -0.3), "#FFFFFF", 0.4))
    zt = z + h
    sc.on_top(it, zt + 0.001, u + 0.1, v + 0.1, u + du - 0.1, v + dv - 0.1, mix(wall, "#FFFFFF", 0.3) if kind != "glass" else "#E2E8F0")
    if kind == "stepped" and du > 1.6 and dv > 1.6:
        _building_top = sc.box(u + 0.4, v + 0.4, zt, du - 0.8, dv - 0.8, fh * 2, wall, "Buildings", top=trim)
        for k in range(max(2, int((du - 0.8) / 0.42))):
            a = u + 0.5 + k * 0.42
            if a + 0.3 < u + du - 0.4:
                sc.on_left(_building_top, v + dv - 0.4, a, zt + 0.15, a + 0.28, zt + 0.42, glass)
                sc.on_left(_building_top, v + dv - 0.4, a, zt + 0.65, a + 0.28, zt + 0.92, glass)
        zt += fh * 2
        u, v, du, dv = u + 0.4, v + 0.4, du - 0.8, dv - 0.8
    for _ in range(rng.randint(1, 3)):                      # roof units and planters
        a, b = rng.uniform(u + 0.2, u + du - 0.6), rng.uniform(v + 0.2, v + dv - 0.6)
        if rng.random() < 0.6:
            sc.box(a, b, zt, 0.4, 0.35, 0.25, "#CBD5E1", "Roof", top="#E2E8F0")
        else:
            sc.box(a, b, zt, 0.35, 0.35, 0.12, "#8D6E63", "Roof", top="#4CAF50")
            x, y = P(a + 0.17, b + 0.17, zt + 0.2)
            sc.item(a, b, zt, a + 0.35, b + 0.35, zt + 0.3).add("Roof", Shape(circle(x, y, 0.13), fill="#43A047"))
    return it


def _park(sc, rng, u, v, B, z, grass_it):
    path = "#F3E2C3"
    cu, cv = u + B / 2, v + B / 2
    sc.on_top(grass_it, z + 0.001, cu - 0.25, v + 0.2, cu + 0.25, v + B - 0.2, path, "Park")
    sc.on_top(grass_it, z + 0.001, u + 0.2, cv - 0.25, u + B - 0.2, cv + 0.25, path, "Park")
    ring = [P(cu + 1.1 * math.cos(a), cv + 1.1 * math.sin(a), z + 0.002) for a in [math.tau * i / 40 for i in range(40)]]
    grass_it.add("Park", Shape(polygon(ring), fill=path))
    ring2 = [P(cu + 0.75 * math.cos(a), cv + 0.75 * math.sin(a), z + 0.003) for a in [math.tau * i / 40 for i in range(40)]]
    grass_it.add("Park", Shape(polygon(ring2), fill=rng.choice(["#7CC67A", "#8BC34A"])))
    f = sc.cyl(cu, cv, z, 0.55, 0.15, "#E2E8F0", "Park", top="#F8FAFC")
    x, y = P(cu, cv, z + 0.15)
    rx, ry = 0.55 * math.sqrt(2) * 0.866, 0.55 * math.sqrt(2) * 0.5
    f.add("Park", Shape(ellipse(x, y, rx * 0.82, ry * 0.82), fill="#38BDF8"))
    f.add("Park", Shape(ellipse(x - rx * 0.1, y - ry * 0.1, rx * 0.4, ry * 0.3), fill="#7DD3FC"))
    sc.cyl(cu, cv, z + 0.15, 0.12, 0.3, "#E2E8F0", "Park", top="#BAE6FD")
    # gazebo in one corner
    gu, gv = u + 0.6, v + 0.6
    g = sc.box(gu - 0.45, gv - 0.45, z, 0.9, 0.9, 0.08, "#E7D3B5", "Park")
    for (a, b) in ((-0.38, -0.38), (0.3, -0.38), (-0.38, 0.3), (0.3, 0.3)):
        sc.box(gu + a, gv + b, z + 0.08, 0.08, 0.08, 0.55, "#FFFFFF", "Park", it=g)
    rc = rng.choice(["#E4572E", "#F97316", "#DC2626"])
    apex = P(gu, gv, z + 1.05)
    corners = [P(gu - 0.55, gv - 0.55, z + 0.63), P(gu + 0.55, gv - 0.55, z + 0.63), P(gu + 0.55, gv + 0.55, z + 0.63), P(gu - 0.55, gv + 0.55, z + 0.63)]
    g.grow(gu - 0.55, gv - 0.55, z, gu + 0.55, gv + 0.55, z + 1.05)
    g.add("Park", Shape(polygon([corners[3], corners[2], apex]), fill=shade(rc, -0.1)))
    g.add("Park", Shape(polygon([corners[1], corners[2], apex]), fill=shade(rc, -0.3)))
    # benches and flower beds
    for (a, b) in ((u + B - 1.2, v + 0.5), (u + 0.5, v + B - 1.2)):
        sc.box(a, b, z, 0.5, 0.18, 0.15, "#A0522D", "Park")
    for (a, b) in ((u + B - 1.0, v + B - 1.0), (u + B - 1.3, v + 0.9)):
        bed = sc.box(a, b, z, 0.5, 0.3, 0.1, "#795548", "Park", top="#558B2F")
        for k in range(5):
            x, y = P(a + 0.08 + k * 0.09, b + 0.15, z + 0.12)
            bed.add("Park", Shape(circle(x, y, 0.035), fill=rng.choice(["#F59E0B", "#EF4444", "#F472B6", "#FDE047"])))
    for _ in range(rng.randint(8, 12)):
        a, b = rng.uniform(u + 0.3, u + B - 0.3), rng.uniform(v + 0.3, v + B - 0.3)
        if abs(a - cu) < 1.3 and abs(b - cv) < 1.3:
            continue
        if abs(a - cu) < 0.4 or abs(b - cv) < 0.4 or (a < u + 1.2 and b < v + 1.2):
            continue
        kind = rng.choice(["round", "round", "pine"])
        sc.tree(a, b, z, rng.uniform(0.8, 1.1), rng.choice(["#4CAF50", "#43A047", "#66BB6A", "#2E7D32"]), kind=kind, trunk="#795548")


def town_blocks(rng, W, H, pal):
    bg = "#FFFFFF" if rng.random() < 0.55 else rng.choice(["#F1F5F9", "#EEF6FF", "#F0FDF4", "#FFF7ED"])
    doc, box = _frame(W, H, bg)
    sc = Scene()
    n = rng.choice([3, 3, 4])
    B, R = 4.0, 1.6
    edges = []
    x = 0.0
    for k in range(2 * n + 1):
        w = R if k % 2 == 0 else B
        edges.append((x, w))
        x += w
    blocks = {(i, j) for i in range(n) for j in range(n)}
    for c in rng.sample([(0, 0), (n - 1, n - 1), (0, n - 1), (n - 1, 0)], rng.randint(1, 2)):
        blocks.discard(c)
    park = rng.choice(sorted(blocks))
    road, road_side, line = "#4B5563", "#374151", "#F8FAFC"
    side_col, grass = "#E5E7EB", rng.choice(["#7CC67A", "#8BC34A", "#6DBE6B"])
    cols = list(BUILD)
    if pal.colors and rng.random() < 0.4:
        cols = [c for c in pal.colors if 0.1 < luminance(c) < 0.8] + cols[:5]

    def present(a, b):
        if a % 2 and b % 2:
            return ((a - 1) // 2, (b - 1) // 2) in blocks
        near = [((a + da - 1) // 2, (b + db - 1) // 2) for da in (-1, 0, 1) for db in (-1, 0, 1) if (a + da) % 2 and (b + db) % 2]
        return any(q in blocks for q in near)

    cars_spots = []
    for a in range(2 * n + 1):
        for b in range(2 * n + 1):
            if not present(a, b):
                continue
            u, du = edges[a]
            v, dv = edges[b]
            if a % 2 and b % 2:
                bi = ((a - 1) // 2, (b - 1) // 2)
                sw = sc.box(u, v, -0.3, du, dv, 0.42, side_col, "Blocks", top="#F1F5F9", left="#CBD5E1", right="#94A3B8")
                for k in range(1, 8):                      # paving joints
                    sc.on_top(sw, 0.121, u + du * k / 8 - 0.01, v, u + du * k / 8 + 0.01, v + 0.3, "#E2E8F0", "Blocks")
                gr = sc.box(u + 0.32, v + 0.32, 0.12, du - 0.64, dv - 0.64, 0.06, grass, "Blocks", top=grass)
                z = 0.18
                if bi == park:
                    _park(sc, rng, u + 0.32, v + 0.32, du - 0.64, z, gr)
                    continue
                layout = rng.choice(["one", "two", "two", "corner"])
                spots = []
                if layout == "one":
                    s_ = rng.uniform(1.8, 2.4)
                    spots.append((u + du / 2 - s_ / 2, v + dv / 2 - s_ / 2, s_, s_))
                elif layout == "two":
                    spots.append((u + 0.6, v + 0.6, 1.4, rng.uniform(1.3, 1.6)))
                    spots.append((u + 2.2, v + 1.9, 1.3, 1.4))
                else:
                    spots.append((u + 0.6, v + 0.6, rng.uniform(1.8, 2.3), rng.uniform(1.6, 2.0)))
                for (a0, b0, w0, d0) in spots:
                    _building(sc, rng, a0, b0, w0, d0, z, rng.choice(cols))
                for k in range(rng.randint(2, 4)):            # street trees on the sidewalk
                    tu, tv = (u + 0.16, v + 0.6 + k * 1.0) if rng.random() < 0.5 else (u + 0.6 + k * 1.0, v + dv - 0.16)
                    sc.tree(tu, tv, 0.12, 0.75, rng.choice(["#4CAF50", "#43A047", "#66BB6A"]), trunk="#795548")
                for _ in range(rng.randint(4, 7)):
                    tu, tv = rng.uniform(u + 0.5, u + du - 0.5), rng.uniform(v + 0.5, v + dv - 0.5)
                    if any(a0 - 0.3 < tu < a0 + w0 + 0.3 and b0 - 0.3 < tv < b0 + d0 + 0.3 for a0, b0, w0, d0 in spots):
                        continue
                    sc.tree(tu, tv, z, rng.uniform(0.7, 0.95), rng.choice(["#4CAF50", "#43A047", "#66BB6A"]), trunk="#795548")
                continue
            rd = sc.box(u, v, -0.3, du, dv, 0.3, road, "Roads", top=road, left=road_side, right=shade(road_side, -0.2))
            if a % 2 == 0 and b % 2 == 1:                  # runs along v
                for k in range(5):
                    b0 = v + 0.3 + k * 0.8
                    sc.on_top(rd, 0.001, u + du / 2 - 0.05, b0, u + du / 2 + 0.05, b0 + 0.4, line, "Roads")
                for end in (v + 0.05, v + dv - 0.55):
                    if rng.random() < 0.5:
                        for k in range(6):
                            a0 = u + 0.15 + k * 0.23
                            sc.on_top(rd, 0.001, a0, end, a0 + 0.12, end + 0.5, line, "Roads")
                cars_spots.append(("v", u, v, du, dv))
            elif a % 2 == 1 and b % 2 == 0:                # runs along u
                for k in range(5):
                    a0 = u + 0.3 + k * 0.8
                    sc.on_top(rd, 0.001, a0, v + dv / 2 - 0.05, a0 + 0.4, v + dv / 2 + 0.05, line, "Roads")
                for end in (u + 0.05, u + du - 0.55):
                    if rng.random() < 0.5:
                        for k in range(6):
                            b0 = v + 0.15 + k * 0.23
                            sc.on_top(rd, 0.001, end, b0, end + 0.5, b0 + 0.12, line, "Roads")
                cars_spots.append(("u", u, v, du, dv))
    rng.shuffle(cars_spots)
    for (along, u, v, du, dv) in cars_spots[:rng.randint(3, 6)]:
        col = rng.choice(["#F97316", "#FACC15", "#3B82F6", "#A855F7", "#EF4444", "#22C55E", "#F8FAFC"])
        if along == "v":
            lane = rng.choice([0.2, 0.9])
            _car(sc, u + (0.15 if lane < 0.5 else 0.85), v + rng.uniform(0.5, 2.3), "v", col)
        else:
            lane = rng.choice([0.2, 0.9])
            _car(sc, u + rng.uniform(0.5, 2.3), v + (0.15 if lane < 0.5 else 0.85), "u", col)
    sc.render(doc, box, fill=0.95)
    return doc, _info("town_blocks", "Isometric City District with Buildings, Roads, Park and Cars", ["isometric city", "buildings", "roads",
                      "park", "cars", "trees", "fountain"], ["city", "town", "urban", "map", "real estate", "neighborhood", "street",
                      "architecture"], cols[:4], bg)


STYLES = {"tech_devices": "Isometric tech devices set (laptop, phone, router, server, mug)", "town_blocks": "Isometric city district with park and cars"}
GENERATORS = {"tech_devices": tech_devices, "town_blocks": town_blocks}
