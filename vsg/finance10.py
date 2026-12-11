"""Finance, batch three:
- an isometric AI trading scene on a dark platform: a glass cube with a glowing wireframe core sends arrows down to
  coin stacks on a balance beam, with floating glass chart panels around it;
- an isometric blockchain: rounded cubes in a hexagon ring joined by links, flat icon style;
- a flat outlined finance illustration: a monitor with a bar chart and a zigzag arrow, a person with a magnifying
  glass, coins, a donut chart, clouds and a potted plant, all with dark outlines."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc, shade, mix, luminance, star
from .iso import Scene, P, _frame, _colors
from .finance import _info, _walk
from .finance7 import homography, _chart_screen, updown
from . import fonts as _F

CUR = ["$", "€", "¥", "£"]
COIN_COLS = [("#F2C94C", "#C99A2E"), ("#C9D3E0", "#8E9BB0"), ("#4FD1A5", "#23946F"), ("#A78BFA", "#6D4FD8"), ("#F59E0B", "#B45309"),
             ("#60A5FA", "#2563EB")]


def _glyph(layer_add, ch, cx, cy, h, col):
    shapes, w, _c, _d = _F.text("montserrat_bold", ch, cx, cy, h, None, col, keep_case=True)
    for sh in shapes:
        layer_add(sh)


def _place_item(it, layer, shapes, w, h, quad):
    """Map shapes drawn in a w x h box onto a quad (in scene units) inside a scene item."""
    T = homography(quad)
    F = lambda x, y: T(x / w, y / h)                 # noqa: E731
    for sh in shapes:
        x0, y0, x1, y1 = sh.path.bbox()
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        e = max(w, h) * 0.01
        a, b_, c = F(cx, cy), F(cx + e, cy), F(cx, cy + e)
        k = math.sqrt(abs((b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0]))) / e
        it.add(layer, Shape(sh.path.map(lambda x, y: F(x, y)), sh.fill, sh.stroke, sh.width * k, sh.cap, sh.join, sh.evenodd))


def _panel_shapes(rng, kind, w, h, glow, glow2, scr):
    """Contents for a floating glass panel: candles, bars with a line, a donut with lines, or an area chart."""
    d = Doc(w, h, scr)
    add = lambda sh: d.add("P", sh)                 # noqa: E731
    add(Shape(rounded_rect(0, 0, w, h, h * 0.05), fill=scr, stroke=mix(glow, scr, 0.3), width=h * 0.012))
    add(Shape(rounded_rect(w * 0.78, h * 0.07, w * 0.14, h * 0.025, h * 0.012), fill=mix(glow, scr, 0.5)))
    add(Shape(rounded_rect(w * 0.82, h * 0.12, w * 0.1, h * 0.025, h * 0.012), fill=mix(glow, scr, 0.6)))
    for i in range(5):
        add(Shape(rect(w * 0.08, h * (0.25 + i * 0.15), w * 0.84, h * 0.004), fill=mix(glow, scr, 0.85)))
    if kind == "candles":
        v = _walk(rng, 26, 0.3)
        lo, hi = min(v) - 0.5, max(v) + 0.5
        Y = lambda q: h * 0.88 - (q - lo) / (hi - lo) * h * 0.66      # noqa: E731
        for i in range(25):
            o, c = v[i], v[i + 1]
            x = w * (0.1 + 0.8 * i / 24)
            col = glow if c >= o else glow2
            add(Shape(rect(x - w * 0.002, Y(max(o, c) + 0.4), w * 0.004, Y(min(o, c) - 0.4) - Y(max(o, c) + 0.4)), fill=col))
            add(Shape(rect(x - w * 0.01, Y(max(o, c)), w * 0.02, max(h * 0.01, Y(min(o, c)) - Y(max(o, c)))), fill=col))
    elif kind == "bars":
        n = 6
        hs = sorted(rng.uniform(0.2, 0.9) for _ in range(n))
        pts = []
        for i, q in enumerate(hs):
            x = w * (0.12 + 0.13 * i)
            add(Shape(rect(x, h * 0.9 - q * h * 0.6, w * 0.08, q * h * 0.6), fill=mix(glow, glow2, i / (n - 1))))
            pts.append((x + w * 0.04, h * 0.9 - q * h * 0.6 - h * 0.12))
        add(Shape(polygon(pts, closed=False), stroke=mix(glow2, "#FFFFFF", 0.3), width=h * 0.01))
        for p in pts:
            add(Shape(circle(*p, h * 0.018), fill=glow2))
    elif kind == "donut":
        cx, cy, r = w * 0.27, h * 0.55, min(w, h) * 0.24
        a = -math.pi / 2
        for k, f in enumerate((0.45, 0.25, 0.3)):
            b = a + f * math.tau
            add(Shape(arc(cx, cy, r, a + 0.05, b - 0.05), stroke=[glow, glow2, mix(glow, glow2, 0.5)][k], width=r * 0.4, cap="butt"))
            a = b
        for i in range(4):
            add(Shape(rounded_rect(w * 0.55, h * (0.35 + i * 0.12), w * 0.32, h * 0.04, h * 0.02), fill=mix(glow, scr, 0.4)))
    else:
        v = _walk(rng, 14, 0.4)
        lo, hi = min(v), max(v)
        pts = [(w * (0.08 + 0.84 * i / 13), h * 0.88 - (q - lo) / (hi - lo + 1e-9) * h * 0.55) for i, q in enumerate(v)]
        add(Shape(polygon(pts + [(w * 0.92, h * 0.9), (w * 0.08, h * 0.9)]), fill=mix(glow2, scr, 0.6)))
        add(Shape(smooth_open(pts), stroke=glow, width=h * 0.012))
    return [sh for _, shapes in d.layers for sh in shapes]


def _coin_stack(sc, u, v, z, n, r, cols, sym, layer="Coins"):
    face, edge = cols
    it = None
    for k in range(n):
        it = sc.cyl(u, v, z + k * 0.075, r, 0.075, edge if k % 2 else shade(edge, 0.08), layer, top=face, it=it)
    x, y = P(u, v, z + n * 0.075)
    it.add(layer, Shape(ellipse(x, y, r * 0.866 * 0.8, r * 0.5 * 0.8), stroke=shade(face, -0.15), width=0.025))
    _glyph(lambda sh: it.add(layer, sh), sym, x, y, r * 0.5, shade(face, -0.35))
    return it


def ai_trading_iso(rng, W, H, pal):
    bg = rng.choice(["#070B24", "#0A0F2C", "#0B1030", "#0D0A26"])
    glow = rng.choice(["#22D3EE", "#38BDF8", "#60A5FA", "#A78BFA", "#34D399"])
    glow2 = rng.choice([c for c in ["#A78BFA", "#C084FC", "#22D3EE", "#F472B6", "#60A5FA"] if c != glow])
    doc, box = _frame(W, H, bg)
    s = min(W, H)
    for k in range(40, 0, -1):                          # soft glow behind the middle
        doc.add("Background", Shape(ellipse(W / 2, H * 0.45, s * 0.027 * k * 1.3, s * 0.027 * k), fill=mix(mix(glow, bg, 0.85), bg, (k / 40) ** 0.8)))
    sc = Scene()
    plat = rng.choice(["#2B3A7A", "#26346B", "#2E2A6E", "#1F3A6B"])
    base = sc.box(0, 0, -0.5, 8, 6, 0.5, plat, "Platform", top=shade(plat, 0.12), left=shade(plat, -0.25), right=shade(plat, -0.4))
    sc.on_top(base, 0.001, 0.15, 0.15, 7.85, 5.85, shade(plat, 0.18), "Platform")
    # balance: a pyramid pivot on a plinth and a beam across with four pans
    cu, cv = 4.0, 3.2
    sc.box(cu - 0.9, cv - 0.7, 0, 1.8, 1.4, 0.15, shade(plat, 0.05), "Balance")
    piv = sc.item(cu - 0.5, cv - 0.4, 0.15, cu + 0.5, cv + 0.4, 1.6)
    apex = P(cu, cv, 1.55)
    for (a, b), col in ((((cu - 0.5, cv + 0.4), (cu + 0.5, cv + 0.4)), shade(plat, 0.25)), (((cu + 0.5, cv + 0.4), (cu + 0.5, cv - 0.4)), shade(plat, 0.05))):
        piv.add("Balance", Shape(polygon([P(*a, 0.15), P(*b, 0.15), apex]), fill=col))
    tilt = rng.uniform(-0.12, 0.12)
    beam_z = lambda u: 1.6 + (u - cu) * tilt                  # noqa: E731
    bm = sc.item(0.7, cv - 0.12, 1.4, 7.3, cv + 0.12, 1.9)
    q = [P(0.9, cv + 0.12, beam_z(0.9)), P(7.1, cv + 0.12, beam_z(7.1)), P(7.1, cv + 0.12, beam_z(7.1) - 0.12), P(0.9, cv + 0.12, beam_z(0.9) - 0.12)]
    bm.add("Balance", Shape(polygon(q), fill=shade(plat, 0.3)))
    bm.add("Balance", Shape(polygon([P(0.9, cv - 0.12, beam_z(0.9)), P(7.1, cv - 0.12, beam_z(7.1)), P(7.1, cv + 0.12, beam_z(7.1)), P(0.9, cv + 0.12, beam_z(0.9))]),
                            fill=shade(plat, 0.45)))
    pans = [1.2, 3.0, 5.0, 6.8]
    rng.shuffle(cc := COIN_COLS[:])
    for i, u in enumerate(pans):
        z = beam_z(u)
        sc.cyl(u, cv, z, 0.55, 0.08, shade(plat, 0.2), "Pans", top=shade(plat, 0.4))
        _coin_stack(sc, u, cv, z + 0.08, rng.randint(4, 8), 0.36, cc[i % len(cc)], CUR[i % 4] if rng.random() < 0.85 else "%")
    # glass cube with a glowing wireframe core, on a dark plinth, above the balance
    ku, kv, kz = 4.0, 3.2, 3.4
    cube = sc.box(ku - 0.8, kv - 0.8, kz - 0.25, 1.6, 1.6, 0.25, "#141B3C", "Core", top=shade(glow, -0.55))
    sc.box(ku - 0.7, kv - 0.7, kz, 1.4, 1.4, 1.4, mix(glow, bg, 0.6), "Core", top=mix(glow, bg, 0.45), left=mix(glow, bg, 0.6), right=mix(glow, bg, 0.72), it=cube)
    sc.on_top(cube, kz + 1.401, ku - 0.62, kv - 0.62, ku + 0.62, kv + 0.62, mix(glow, bg, 0.35), "Core")
    cx, cy = P(ku, kv, kz + 0.75)
    t = (1 + 5 ** 0.5) / 2
    vs = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    a0 = rng.uniform(0, 1)
    pr = []
    for (x, y, z) in vs:
        x, z = x * math.cos(a0) + z * math.sin(a0), -x * math.sin(a0) + z * math.cos(a0)
        pr.append((cx + x * 0.32, cy + y * 0.32 - z * 0.05))
    for i in range(12):
        for j in range(i + 1, 12):
            if abs(math.dist(vs[i], vs[j]) - 2) < 0.01:
                cube.add("Core", Shape(Path().M(*pr[i]).L(*pr[j]), stroke=mix(glow, "#FFFFFF", 0.6), width=0.025))
    for p in pr:
        cube.add("Core", Shape(circle(*p, 0.06), fill=mix(glow, "#FFFFFF", 0.3)))
        cube.add("Core", Shape(circle(*p, 0.035), fill="#FFFFFF"))
    # arrows from the plinth down to each pan
    for i, u in enumerate(pans):
        z = beam_z(u) + 1.0
        a = sc.item(u - 0.1, cv - 0.1, z, min(u, ku) + 0.1, cv + 0.9, kz)
        start = (ku + (u - ku) * 0.25, kv + 0.8, kz - 0.12)
        pts = [P(*start), P(start[0], kv + 0.8, z + 0.6), P(u, kv + 0.8, z + 0.6), P(u, kv + 0.8, z)]
        a.add("Arrows", Shape(polygon(pts, closed=False), stroke=mix(glow, bg, 0.5), width=0.09, cap="round", join="round"))
        a.add("Arrows", Shape(polygon(pts, closed=False), stroke="#E0F2FE", width=0.03, cap="round", join="round"))
        ex, ey = pts[-1]
        a.add("Arrows", Shape(polygon([(ex - 0.08, ey - 0.12), (ex + 0.08, ey - 0.12), (ex, ey + 0.02)]), fill="#E0F2FE"))
        a.add("Arrows", Shape(circle(*pts[0], 0.06), fill=mix(glow, "#FFFFFF", 0.5)))
    # floating glass chart panels around the scene, standing in the +v planes (facing the viewer's left) and +u planes
    scr = mix(glow, bg, 0.9)
    kinds = ["candles", "bars", "donut", "area", "candles"]
    rng.shuffle(kinds)
    spots = [("v", -0.4, -1.0, 2.4, 3.2, 1.9), ("v", 4.6, -1.0, 2.6, 3.4, 1.9), ("u", 8.6, 0.2, 2.2, 2.4, 1.5), ("u", 8.4, 2.6, 0.6, 2.2, 1.4), ("v", -1.6, 0.8, 1.2, 1.8, 1.1)]
    for (face, a, b, z, w, h), kind in zip(spots, kinds):
        if face == "v":                       # a panel along u at v = b
            quad = [P(a, b, z + h), P(a + w, b, z + h), P(a + w, b, z), P(a, b, z)]
            it = sc.item(a, b - 0.02, z, a + w, b, z + h)
        else:                                 # a panel along v at u = a
            quad = [P(a, b, z + h), P(a, b + w, z + h), P(a, b + w, z), P(a, b, z)]
            it = sc.item(a, b, z, a + 0.02, b + w, z + h)
        _place_item(it, "Panels", _panel_shapes(rng, kind, 400.0, 400.0 * h / w, glow, glow2, scr), 400.0, 400.0 * h / w, quad)
    # rising 3D bars at the front corner
    if rng.random() < 0.7:
        for k, hh in enumerate((1.6, 1.0)):
            sc.box(6.6 + k * 0.6, 4.6, 0, 0.45, 0.45, hh, mix(glow, plat, 0.5), "Bars")
    sc.render(doc, box, fill=0.9)
    for _ in range(40):                                  # glowing dots rising like data
        x, y = rng.uniform(0.25, 0.75) * W, rng.uniform(0.05, 0.4) * H
        doc.add("Sparks", Shape(circle(x, y, s * rng.uniform(0.001, 0.003)), fill=mix(glow, "#FFFFFF", 0.4)))
    return doc, _info("ai_trading_iso", "Isometric AI Trading and Currency Balance with Chart Panels", ["ai trading", "balance scale",
                      "coin stacks", "currency", "glass cube", "chart panels"], ["fintech", "artificial intelligence", "investment", "portfolio",
                      "forex", "cryptocurrency", "algorithmic trading", "finance", "technology"], [glow, glow2], bg, tech=True)


def _cube2d(add, x, y, s, top, left, right, inner, hl):
    """A rounded-looking isometric cube drawn in screen space at (x, y) with size s, and a darker small cube set in
    its front corner."""
    h = s * 0.5
    T = [(x, y - s), (x + s * 0.866, y - h), (x, y), (x - s * 0.866, y - h)]
    L = [(x - s * 0.866, y - h), (x, y), (x, y + s), (x - s * 0.866, y + h)]
    R = [(x, y), (x + s * 0.866, y - h), (x + s * 0.866, y + h), (x, y + s)]
    for pts, c in ((L, left), (R, right), (T, top)):
        add(Shape(smooth_closed(pts, tension=0.08), fill=c))
    k = 0.43
    cy = y + s * 0.18
    t2 = [(x, cy - s * k), (x + s * k * 0.866, cy - s * k * 0.5), (x, cy), (x - s * k * 0.866, cy - s * k * 0.5)]
    l2 = [(x - s * k * 0.866, cy - s * k * 0.5), (x, cy), (x, cy + s * k), (x - s * k * 0.866, cy + s * k * 0.5)]
    r2 = [(x, cy), (x + s * k * 0.866, cy - s * k * 0.5), (x + s * k * 0.866, cy + s * k * 0.5), (x, cy + s * k)]
    add(Shape(polygon(t2), fill=shade(inner, 0.15)))
    add(Shape(polygon(l2), fill=inner))
    add(Shape(polygon(r2), fill=shade(inner, -0.2)))
    add(Shape(Path().M(x - s * 0.5, y - s * 0.62).L(x - s * 0.15, y - s * 0.82), stroke=hl, width=s * 0.07, cap="round"))


def blockchain_iso(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#F7FAFC", "#EEF6FB", "#0F172A", "#111827"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    add = lambda sh: doc.add("Blocks", sh)               # noqa: E731
    sets = [("#5EDCEB", "#1E8FAE"), ("#7DD3FC", "#0369A1"), ("#A5B4FC", "#4338CA"), ("#6EE7B7", "#047857"), ("#FDBA74", "#C2410C"),
            ("#F9A8D4", "#BE185D")]
    if pal.colors and rng.random() < 0.4:
        c = max(pal.colors, key=lambda q: luminance(q) * 0.2 + 0.8 * (max(int(q[1:3], 16), int(q[3:5], 16), int(q[5:7], 16)) - min(int(q[1:3], 16), int(q[3:5], 16), int(q[5:7], 16))) / 255)
        sets.append((mix(c, "#FFFFFF", 0.35), shade(c, -0.35)))
    light, dark = rng.choice(sets)
    link = rng.choice([("#F4B556", "#EE8A5A"), ("#94A3B8", "#64748B"), ("#F472B6", "#DB2777"), ("#FCD34D", "#F59E0B")])
    layout = rng.choice(["hex", "hex", "chain", "grid"])
    R = s * 0.3
    if layout == "hex":
        pos = [(0, -R), (R * 0.866, -R / 2), (R * 0.866, R / 2), (0, R), (-R * 0.866, R / 2), (-R * 0.866, -R / 2)]
        edges = [(i, (i + 1) % 6) for i in range(6)] + [(6, i) for i in (1, 3, 5)]
        pos.append((0, 0))
        size = s * 0.095
    elif layout == "chain":
        n = rng.randint(4, 6)
        pos = [((i - (n - 1) / 2) * s * 0.3 * 0.866 * min(1.0, W / H), (i - (n - 1) / 2) * s * 0.3 * 0.5 * (1 if rng.random() < 0.5 else -1) * 0 + ((-1) ** i) * s * 0.06) for i in range(n)]
        edges = [(i, i + 1) for i in range(n - 1)]
        size = s * 0.1
    else:
        pos = [((i - j) * s * 0.21, (i + j) * s * 0.12 - s * 0.24) for i in range(3) for j in range(3)]
        edges = [(a, b) for a in range(9) for b in range(9) if a < b and math.dist(pos[a], pos[b]) < s * 0.25]
        size = s * 0.075
    cx, cy = W / 2, H / 2 + size * 0.2
    pts = [(cx + x, cy + y) for x, y in pos]
    lw = size * 0.16
    for a, b in edges:
        (x0, y0), (x1, y1) = pts[a], pts[b]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        f0, f1 = size * 1.0 / L, 1 - size * 1.0 / L
        if f1 <= f0:
            continue
        p0 = (x0 + dx * f0, y0 + dy * f0)
        p1 = (x0 + dx * f1, y0 + dy * f1)
        add(Shape(Path().M(*p0).L(*p1), stroke=link[0], width=lw, cap="round"))
        for f in (0.12, 0.88):
            q0 = (p0[0] + (p1[0] - p0[0]) * (f - 0.05), p0[1] + (p1[1] - p0[1]) * (f - 0.05))
            q1 = (p0[0] + (p1[0] - p0[0]) * (f + 0.05), p0[1] + (p1[1] - p0[1]) * (f + 0.05))
            add(Shape(Path().M(*q0).L(*q1), stroke=link[1], width=lw, cap="butt"))
    for (x, y) in sorted(pts, key=lambda p: p[1]):
        _cube2d(add, x, y - size * 0.5, size, light, shade(light, -0.12), shade(light, -0.25), dark, mix(light, "#FFFFFF", 0.55))
    word = {"hex": "Network", "chain": "Chain", "grid": "Grid"}[layout]
    return doc, _info("blockchain_iso", f"Isometric Blockchain {word} of Connected Cubes", ["blockchain", "connected blocks", "cubes",
                      "network", "isometric"], ["cryptocurrency", "decentralized", "web3", "distributed ledger", "technology", "fintech",
                      "data", "security"], [light, link[0]], bg, tech=True)


INK = "#1A1A1A"


def _o(add, shape, fill, w):
    add(Shape(shape, fill=fill, stroke=INK, width=w, join="round"))


def outline_finance(rng, W, H, pal):
    """Flat illustration with dark outlines: a monitor showing bars and a zigzag growth arrow, a person holding a big
    magnifying glass over a pie chart, dollar coins, a coin stack, a donut chart, a check badge, clouds and a plant."""
    bg = "#FFFFFF"
    doc = Doc(W, H, bg)
    add = lambda sh: doc.add("Art", sh)                 # noqa: E731
    s = min(W, H)
    lw = s * 0.004
    base_cols = ["#F2C14E", "#4A7DFF", "#E8604C", "#1F9D9A", "#45C4A0", "#7C5CFF"]
    cols = base_cols if rng.random() < 0.5 or not pal.colors else (pal.colors[:4] + base_cols)[:6]
    yel, blu, red, teal = cols[0], cols[1], cols[2], cols[3]
    blob = rng.choice(["#FDEFE7", "#EAF2FF", "#EAF7F1", "#FFF4DA"])
    gy = H * 0.86
    cx = W / 2
    mw, mh = min(W * 0.62, s * 1.15), s * 0.52
    mx, my = cx - mw / 2, gy - mh - s * 0.15
    add(Shape(circle(mx + mw * 0.2, my + mh * 0.35, s * 0.24), fill=blob))
    add(Shape(circle(mx - s * 0.05, gy - s * 0.15, s * 0.2), fill=blob))
    # clouds
    def cloud(x, y, r):
        p = smooth_closed([(x - r * 1.4, y), (x - r * 1.3, y - r * 0.6), (x - r * 0.6, y - r * 0.7), (x - r * 0.2, y - r * 1.3), (x + r * 0.6, y - r * 1.2),
                           (x + r * 0.9, y - r * 0.6), (x + r * 1.5, y - r * 0.5), (x + r * 1.6, y)], tension=0.6)
        _o(add, Path().M(x - r * 1.5, y).L(x + r * 1.6, y).Z() if False else p, "#FFFFFF", lw)
    for _ in range(rng.randint(2, 4)):
        cloud(rng.uniform(0.1, 0.9) * W, rng.uniform(0.15, 0.4) * H, s * rng.uniform(0.04, 0.06))
    # monitor
    _o(add, rect(mx, my, mw, mh), "#FFFFFF", lw)
    _o(add, rect(mx, my + mh * 0.82, mw, mh * 0.18), "#5B5B7E", lw)
    _o(add, circle(mx + mw / 2, my + mh * 0.91, mh * 0.035), "#FFFFFF", lw)
    _o(add, polygon([(mx + mw * 0.44, my + mh), (mx + mw * 0.56, my + mh), (mx + mw * 0.6, gy), (mx + mw * 0.4, gy)]), "#46466A", lw)
    # bars along the bottom of the screen
    n = rng.randint(8, 11)
    bx0, bx1 = mx + mw * 0.32, mx + mw * 0.95
    base_y = my + mh * 0.82
    v = _walk(rng, n, 0.35)
    lo, hi = min(v), max(v)
    tops = []
    for i in range(n):
        bw = (bx1 - bx0) / n * 0.62
        x = bx0 + (bx1 - bx0) * i / n
        h = mh * (0.12 + 0.5 * (v[i] - lo) / (hi - lo + 1e-9))
        _o(add, rect(x, base_y - h, bw, h), [yel, blu, teal][i % 3], lw)
        tops.append((x + bw / 2, base_y - h - mh * 0.12))
    # zigzag arrow: a thick outlined band through the bar tops ending in a big head
    path = [(bx0 - mw * 0.12, base_y)] + tops[::2] + [tops[-1]]
    path[-1] = (path[-1][0] + mw * 0.06, path[-1][1] - mh * 0.15)
    band = mh * 0.07
    add(Shape(polygon(path, closed=False), stroke=INK, width=band + lw * 2, join="round", cap="butt"))
    add(Shape(polygon(path, closed=False), stroke=red, width=band, join="round", cap="butt"))
    (ax, ay), (bx, by) = path[-2], path[-1]
    d = math.hypot(bx - ax, by - ay) or 1
    ux, uy = (bx - ax) / d, (by - ay) / d
    hs = band * 2.2
    head = [(bx + ux * hs * 1.3, by + uy * hs * 1.3), (bx - uy * hs, by + ux * hs), (bx + uy * hs, by - ux * hs)]
    _o(add, polygon(head), red, lw)
    # magnifying glass over a pie, held by a person
    gx, gyy, gr = mx + mw * 0.22, my + mh * 0.28, s * 0.13
    px = mx - s * 0.02
    _o(add, Path().M(gx - gr * 0.6, gyy + gr * 0.6).L(px + s * 0.03, gy - s * 0.28), "#FFFFFF", lw)
    add(Shape(Path().M(gx - gr * 0.6, gyy + gr * 0.6).L(px + s * 0.03, gy - s * 0.28), stroke=INK, width=gr * 0.32 + lw * 2, cap="round"))
    add(Shape(Path().M(gx - gr * 0.6, gyy + gr * 0.6).L(px + s * 0.03, gy - s * 0.28), stroke=blu, width=gr * 0.32, cap="round"))
    _o(add, circle(gx, gyy, gr), blu, lw)
    _o(add, circle(gx, gyy, gr * 0.72), "#FFFFFF", lw)
    a = -math.pi / 2
    for f, c in ((0.42, red), (0.2, blu), (0.08, "#FFFFFF"), (0.3, yel)):
        b = a + f * math.tau
        p = Path().M(gx, gyy).L(gx + gr * 0.5 * math.cos(a), gyy + gr * 0.5 * math.sin(a))
        arc(gx, gyy, gr * 0.5, a, b, path=p, move=False)
        _o(add, p.Z(), c, lw)
        a = b
    # the person: hair, head, neck, sweater, trousers, shoes
    skin = rng.choice(["#FDE3CF", "#F1C27D", "#C68642", "#8D5524"])
    top_c = rng.choice([teal, "#45C4A0", blu, red, yel])
    leg = rng.choice(["#4A4A68", "#2F3B52", "#5C4033"])
    hx, hy = px - s * 0.02, gy - s * 0.47
    _o(add, rect(hx - s * 0.06, gy - s * 0.26, s * 0.05, s * 0.26), leg, lw)
    _o(add, rect(hx + s * 0.0, gy - s * 0.26, s * 0.05, s * 0.26), leg, lw)
    _o(add, rounded_rect(hx - s * 0.07, gy - s * 0.022, s * 0.06, s * 0.022, s * 0.008), "#FFFFFF", lw)
    _o(add, rounded_rect(hx + s * 0.0, gy - s * 0.022, s * 0.065, s * 0.022, s * 0.008), "#FFFFFF", lw)
    _o(add, rounded_rect(hx - s * 0.075, gy - s * 0.42, s * 0.14, s * 0.18, s * 0.03), top_c, lw)
    _o(add, rect(hx - s * 0.008, gy - s * 0.45, s * 0.016, s * 0.03), skin, lw)
    _o(add, ellipse(hx, gy - s * 0.48, s * 0.03, s * 0.036), skin, lw)
    for k in range(6):
        a = math.pi + k * math.pi / 5
        _o(add, circle(hx + s * 0.026 * math.cos(a), gy - s * 0.5 + s * 0.022 * math.sin(a), s * 0.014), "#1A1A1A", lw * 0.5)
    _o(add, Path().M(hx + s * 0.05, gy - s * 0.38).L(px + s * 0.03, gy - s * 0.3), top_c, lw)
    add(Shape(Path().M(hx + s * 0.05, gy - s * 0.38).L(px + s * 0.03, gy - s * 0.3), stroke=INK, width=s * 0.034, cap="round"))
    add(Shape(Path().M(hx + s * 0.05, gy - s * 0.38).L(px + s * 0.03, gy - s * 0.3), stroke=top_c, width=s * 0.026, cap="round"))
    _o(add, circle(px + s * 0.035, gy - s * 0.3, s * 0.014), skin, lw)
    # coins with dollar signs, a coin stack, a donut chart and a check badge
    def coin(x, y, r):
        _o(add, circle(x, y, r), yel, lw)
        _o(add, circle(x, y, r * 0.78), yel, lw)
        for k in range(16):
            a = k * math.tau / 16
            add(Shape(Path().M(x + r * 0.88 * math.cos(a), y + r * 0.88 * math.sin(a)).L(x + r * 0.96 * math.cos(a), y + r * 0.96 * math.sin(a)),
                      stroke=INK, width=lw * 0.7))
        shapes, w, _c, _d = _F.text("montserrat_bold", "$", x, y, r * 0.75, None, "#FFFFFF", keep_case=True)
        for sh in shapes:
            sh.stroke, sh.width = INK, lw * 0.8
            add(sh)
    coin(mx + mw * 0.5, my - s * 0.02, s * 0.075)
    coin(mx + mw * 0.6, my + mh * 0.18, s * 0.04)
    sx = mx + mw * 0.98
    for k in range(rng.randint(6, 9)):
        _o(add, rect(sx + (k % 2) * s * 0.008, gy - (k + 1) * s * 0.03, s * 0.16, s * 0.03), yel, lw)
    coin(sx + s * 0.02, gy - s * 0.09, s * 0.085)
    dx, dyy, dr = min(W - s * 0.12, mx + mw + s * 0.06), my + mh * 0.12, s * 0.08
    a = -math.pi / 2
    for f, c in ((0.42, yel), (0.22, blu), (0.08, "#FFFFFF"), (0.28, red)):
        b = a + f * math.tau
        p = arc(dx, dyy, dr, a, b)
        arc(dx, dyy, dr * 0.6, b, a, path=p, move=False)
        _o(add, p.Z(), c, lw)
        a = b
    _o(add, circle(mx + mw * 0.98, my + mh * 0.45, s * 0.05), "#FFFFFF", lw)
    add(Shape(polygon([(mx + mw * 0.98 - s * 0.02, my + mh * 0.45), (mx + mw * 0.98 - s * 0.005, my + mh * 0.45 + s * 0.015),
                       (mx + mw * 0.98 + s * 0.022, my + mh * 0.45 - s * 0.015)], closed=False), stroke=red, width=s * 0.008, cap="round"))
    # plant
    pxp = sx + s * 0.22
    for k, (dx_, h, c) in enumerate(((-0.02, 0.3, teal), (0.03, 0.26, yel), (-0.05, 0.22, blu))):
        x = pxp + dx_ * s
        _o(add, smooth_closed([(x, gy - s * 0.12), (x - s * 0.04, gy - s * (0.12 + h * 0.5)), (x + s * 0.005, gy - s * (0.12 + h)),
                               (x + s * 0.04, gy - s * (0.12 + h * 0.5))], tension=0.8), c, lw)
        add(Shape(Path().M(x, gy - s * 0.12).L(x + s * 0.003, gy - s * (0.12 + h * 0.85)), stroke=INK, width=lw * 0.7))
    _o(add, polygon([(pxp - s * 0.07, gy - s * 0.13), (pxp + s * 0.07, gy - s * 0.13), (pxp + s * 0.055, gy), (pxp - s * 0.055, gy)]), "#FFFFFF", lw)
    _o(add, polygon([(pxp - s * 0.064, gy - s * 0.07), (pxp + s * 0.064, gy - s * 0.07), (pxp + s * 0.055, gy), (pxp - s * 0.055, gy)]), red, lw)
    for _ in range(4):                                    # sparkles
        x, y, r = rng.uniform(0.2, 0.8) * W, rng.uniform(0.15, 0.7) * H, s * 0.02
        for a in range(4):
            t = a * math.pi / 2
            add(Shape(Path().M(x + r * 0.35 * math.cos(t), y + r * 0.35 * math.sin(t)).L(x + r * math.cos(t), y + r * math.sin(t)), stroke=INK, width=lw * 0.8))
    add(Shape(Path().M(W * 0.08, gy).L(W * 0.92, gy), stroke=INK, width=lw))
    return doc, _info("outline_finance", "Financial Growth Analysis Flat Outline Illustration", ["growth chart", "magnifying glass", "dollar coins",
                      "person", "monitor", "arrow up"], ["business analysis", "finance", "investment", "profit", "data analysis", "marketing",
                      "statistics", "economy", "flat design"], [yel, blu, red], bg)


STYLES = {"ai_trading_iso": "AI trading balance scene (isometric)", "blockchain_iso": "Blockchain cubes network (isometric)",
          "outline_finance": "Flat outline finance illustration"}
GENERATORS = {"ai_trading_iso": ai_trading_iso, "blockchain_iso": blockchain_iso, "outline_finance": outline_finance}
