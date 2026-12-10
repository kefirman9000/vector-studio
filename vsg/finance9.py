"""More finance, isometric and 3D: a business growth concept (rising isometric bars with a 3D arrow and coins), a
money scene (cash stacks, coin towers, gold bars, a safe and a chart board), and shaded 3D crypto coins floating in
perspective with glowing circuit lines. All coins carry generic symbols, never a real currency's logo."""
import math

from .core import Doc, Shape, Path, rect, circle, ellipse, polygon, smooth_open, shade, mix, luminance, contrast, star
from .iso import Scene, P, _frame, _colors, _info as _iso_info
from .finance import _info, _walk

GOLD = ("#F2C94C", "#D4A017", "#A67C00")
CASH = ("#7BC67E", "#4E9F52", "#E8F5E9")


def _coin_stack(sc, u, v, n, r=0.32, gold=GOLD):
    it = None
    for k in range(n):
        it = sc.cyl(u, v, k * 0.09, r, 0.09, gold[1] if k % 2 else shade(gold[1], -0.08), "Coins", top=gold[0], it=it)
    x, y = P(u, v, n * 0.09)
    it.add("Coins", Shape(ellipse(x, y, r * 0.75, r * 0.38), stroke=gold[2], width=0.03))
    return it


def _cash_stack(sc, u, v, n, along="u"):
    it = None
    du, dv = (1.0, 0.5) if along == "u" else (0.5, 1.0)
    for k in range(n):
        it = sc.box(u, v, k * 0.07, du, dv, 0.07, CASH[1], "Cash", top=CASH[0], it=it)
    z = n * 0.07
    if along == "u":
        sc.on_top(it, z + 0.001, u + 0.42, v, u + 0.58, v + dv, "#F5F5F5", "Cash")
    else:
        sc.on_top(it, z + 0.001, u, v + 0.42, u + du, v + 0.58, "#F5F5F5", "Cash")
    x, y = P(u + du / 2, v + dv / 2, z)
    it.add("Cash", Shape(ellipse(x, y, 0.12, 0.07), stroke=CASH[1], width=0.02))
    return it


def growth_iso(rng, W, H, pal):
    """Business growth: a row of isometric bars rising step by step, a thick 3D arrow climbing over them, coins and
    cash on the steps, and an optional little figure at the top with a flag."""
    bg, acc = _colors(rng, pal, 0.3)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    n = rng.randint(5, 7)
    base = rng.choice(["#ECEFF1", "#E3F2FD", "#F3E5F5", mix(acc[0], "#FFFFFF", 0.8)])
    step = 1.3
    # the bars march away to the upper right (along -v), so rising reads left to right on screen
    sc.box(-0.7, -n * step - 0.2, -0.3, 2.9, n * step + 1.0, 0.3, base, "Base")
    tops = []
    scheme = rng.choice(["one", "grad", "mixed"])
    for i in range(n):
        h = 0.5 + i * rng.uniform(0.45, 0.6)
        if scheme == "one":
            c = acc[0]
        elif scheme == "grad":
            c = mix(acc[0], acc[1] if len(acc) > 1 else shade(acc[0], 0.3), i / (n - 1))
        else:
            c = acc[i % min(3, len(acc))]
        v0 = -(i + 1) * step + 0.4
        sc.box(0, v0, 0, 0.9, 0.9, h, c, "Bars")
        tops.append((0.45, v0 + 0.45, h))
    col = rng.choice(["#E53935", "#FB8C00", "#43A047", "#1E88E5", "#8E24AA"])
    # the arrow: a thick ribbon running over the bar tops (on their front side), then a head
    path = [(1.05, v, z + 0.45) for _, v, z in tops]
    path = [(1.05, path[0][1] + 1.0, path[0][2] - 0.35)] + path
    arr = sc.item(0.9, -n * step - 1.5, 0, 1.3, 1.5, tops[-1][2] + 1.6)
    th, dep = 0.32, 0.28
    for (a, b) in zip(path, path[1:]):
        arr.add("Arrow", Shape(polygon([P(a[0], a[1], a[2] - th / 2), P(b[0], b[1], b[2] - th / 2), P(b[0], b[1], b[2] + th / 2),
                                         P(a[0], a[1], a[2] + th / 2)]), fill=shade(col, -0.2)))
        arr.add("Arrow", Shape(polygon([P(a[0], a[1], a[2] + th / 2), P(b[0], b[1], b[2] + th / 2), P(b[0] - dep, b[1], b[2] + th / 2),
                                         P(a[0] - dep, a[1], a[2] + th / 2)]), fill=mix(col, "#FFFFFF", 0.3)))
    # the head widens across the ribbon's top face (the face you see), with a darker front edge for its thickness
    e, pr = path[-1], path[-2]
    dv, dz = e[1] - pr[1], e[2] - pr[2]
    L = math.hypot(dv, dz) or 1
    uv, uz = dv / L, dz / L
    uc = e[0] - dep / 2
    tip = (uc, e[1] + uv * 0.85, e[2] + uz * 0.85)
    w = dep * 1.5
    top = th / 2
    b1, b2 = (uc + w, e[1], e[2]), (uc - w, e[1], e[2])
    arr.add("Arrow", Shape(polygon([P(b1[0], b1[1], b1[2] - top), P(b1[0], b1[1], b1[2] + top), P(tip[0], tip[1], tip[2] + top),
                                     P(tip[0], tip[1], tip[2] - top)]), fill=shade(col, -0.2)))
    arr.add("Arrow", Shape(polygon([P(b1[0], b1[1], b1[2] + top), P(tip[0], tip[1], tip[2] + top), P(b2[0], b2[1], b2[2] + top)]),
                           fill=mix(col, "#FFFFFF", 0.3)))
    # coins and cash in front
    for i in range(n):
        if rng.random() < 0.6:
            _coin_stack(sc, 1.75, tops[i][1], rng.randint(2, 2 + i), 0.28)
    if rng.random() < 0.6:
        _cash_stack(sc, 1.1, 0.1, rng.randint(3, 6), "v")
    sc.render(doc, box, fill=0.86)
    return doc, _iso_info("growth_iso", "Isometric Business Growth Chart with Arrow and Coins", ["growth chart", "rising arrow", "bar chart",
                          "gold coins", "profit"], ["business growth", "success", "investment", "finance", "progress", "revenue", "economy",
                          "strategy"], [col, acc[0]], bg, ss=("Business/Finance", "Signs/Symbols"))


def money_iso(rng, W, H, pal):
    """An isometric money scene: stacks of banknotes, coin towers, gold bars, an open safe and a board with a chart."""
    bg, acc = _colors(rng, pal, 0.3)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    pl = rng.choice(["#ECEFF1", "#E8EAF6", "#FFF8E1", mix(acc[0], "#FFFFFF", 0.8)])
    sc.box(0, 0, -0.35, 7, 6, 0.35, pl, "Base")
    # chart board standing at the back
    bd = sc.box(0.8, 0.4, 0, 3.4, 0.15, 2.6, "#37474F", "Board")
    sc.on_left(bd, 0.55, 0.95, 0.15, 4.05, 2.45, "#FFFFFF")
    v = _walk(rng, 10, 0.35)
    lo, hi = min(v), max(v)
    pts = [(1.1 + 2.8 * i / 9, 0.56, 0.4 + 1.8 * (q - lo) / (hi - lo + 1e-9)) for i, q in enumerate(v)]
    for i in range(9):
        a, b = pts[i], pts[i + 1]
        sc.quad(bd, [(a[0], 0.56, 0.35), (a[0] + 0.22, 0.56, 0.35), (a[0] + 0.22, 0.56, a[2]), (a[0], 0.56, a[2])], mix(acc[0], "#FFFFFF", 0.4), "Board")
    _flat = lambda q: [P(*p) for p in q]                                       # noqa: E731
    bd.add("Board", Shape(polygon(_flat(pts), closed=False), stroke="#E53935" if v[-1] < v[0] else "#2E7D32", width=0.06))
    # safe
    sf = sc.box(4.8, 0.6, 0, 1.6, 1.4, 1.7, "#78909C", "Safe")
    sc.on_left(sf, 2.0, 4.95, 0.15, 6.25, 1.55, "#607D8B")
    x, y = P(5.6, 2.0, 0.85)
    sf.add("Safe", Shape(circle(x, y, 0.28), fill="#ECEFF1"))
    sf.add("Safe", Shape(circle(x, y, 0.18), fill="#455A64"))
    for k in range(4):
        a = k * math.pi / 2
        sf.add("Safe", Shape(Path().M(x, y).L(x + 0.26 * math.cos(a), y + 0.26 * math.sin(a)), stroke="#ECEFF1", width=0.04))
    # gold bars pyramid
    gu, gv = rng.uniform(4.6, 5.0), 3.2
    for row, cnt in enumerate((3, 2, 1)):
        for k in range(cnt):
            b = sc.box(gu + k * 0.55 + row * 0.27, gv, row * 0.22, 0.5, 0.9, 0.22, GOLD[1], "Gold", top=GOLD[0])
            del b
    for (u, vv, nn) in ((1.0, 2.4, 5), (2.3, 2.6, 8), (1.6, 3.8, 3), (3.2, 4.2, 6)):
        _cash_stack(sc, u, vv, nn + rng.randint(-1, 2), rng.choice(["u", "v"]))
    for (u, vv) in ((3.9, 2.4), (4.3, 4.9), (0.9, 5.1), (2.6, 5.2)):
        _coin_stack(sc, u, vv, rng.randint(3, 9), 0.3)
    sc.render(doc, box, fill=0.86)
    return doc, _iso_info("money_iso", "Isometric Money with Cash Stacks, Coins, Gold Bars and Safe", ["banknotes", "cash stacks", "gold coins",
                          "gold bars", "safe", "chart board"], ["money", "wealth", "savings", "investment", "banking", "finance", "profit",
                          "deposit"], [CASH[1], GOLD[1]], bg, ss=("Business/Finance", "Objects"))


SYMBOLS = ["hex", "diamond", "triangle", "ring", "bolt", "c"]


def _coin3d(doc, x, y, r, tilt, spin, col, rim, sym, glow, bg):
    """A coin seen at an angle: an ellipse face with a thick rim on its far side."""
    rx, ry = r * abs(math.cos(spin)) * 0.95 + r * 0.05, r
    ca, sa = math.cos(tilt), math.sin(tilt)
    th = r * 0.18
    ox, oy = th * math.copysign(1, math.cos(spin)) * ca, th * math.copysign(1, math.cos(spin)) * sa
    doc.add("Coins", Shape(ellipse(x + ox, y + oy, rx, ry, rot=tilt), fill=shade(rim, -0.25)))
    for k in range(6):
        f = k / 5
        doc.add("Coins", Shape(ellipse(x + ox * (1 - f), y + oy * (1 - f), rx, ry, rot=tilt), fill=rim))
    doc.add("Coins", Shape(ellipse(x, y, rx, ry, rot=tilt), fill=col))
    doc.add("Coins", Shape(ellipse(x, y, rx * 0.82, ry * 0.82, rot=tilt), stroke=shade(col, -0.2), width=r * 0.05))
    T = lambda u, v: (x + u * rx / r * ca - v * sa, y + u * rx / r * sa + v * ca)      # noqa: E731
    sc = r * 0.42
    ink = shade(col, -0.35)
    if sym == "hex":
        doc.add("Coins", Shape(polygon([T(sc * math.cos(a), sc * math.sin(a)) for a in [math.pi / 6 + k * math.pi / 3 for k in range(6)]]), stroke=ink, width=r * 0.07))
        doc.add("Coins", Shape(circle(*T(0, 0), r * 0.07), fill=ink))
    elif sym == "diamond":
        doc.add("Coins", Shape(polygon([T(0, -sc * 1.1), T(sc * 0.7, 0), T(0, sc * 1.1), T(-sc * 0.7, 0)]), fill=ink))
        doc.add("Coins", Shape(polygon([T(0, -sc * 1.1), T(sc * 0.7, 0), T(0, sc * 0.25), T(-sc * 0.7, 0)]), fill=shade(ink, 0.2)))
    elif sym == "triangle":
        doc.add("Coins", Shape(polygon([T(0, -sc), T(sc * 0.9, sc * 0.65), T(-sc * 0.9, sc * 0.65)]), stroke=ink, width=r * 0.08))
    elif sym == "ring":
        doc.add("Coins", Shape(ellipse(*T(0, 0), sc * rx / r, sc, rot=tilt), stroke=ink, width=r * 0.1))
    elif sym == "bolt":
        doc.add("Coins", Shape(polygon([T(sc * 0.2, -sc), T(-sc * 0.5, sc * 0.1), T(0, sc * 0.1), T(-sc * 0.2, sc), T(sc * 0.5, -sc * 0.1), T(0, -sc * 0.1)]), fill=ink))
    else:
        doc.add("Coins", Shape(smooth_open([T(sc * 0.6, -sc * 0.6), T(0, -sc * 0.85), T(-sc * 0.7, 0), T(0, sc * 0.85), T(sc * 0.6, sc * 0.6)]),
                               stroke=ink, width=r * 0.11, cap="round"))
    doc.add("Coins", Shape(ellipse(*T(-r * 0.35, -r * 0.45), r * 0.18 * rx / r, r * 0.09, rot=tilt - 0.6), fill=mix(col, "#FFFFFF", 0.55)))


def crypto_3d(rng, W, H, pal):
    """Shaded 3D crypto coins floating at different depths and angles over a dark glowing background with circuit
    traces; generic coin symbols only."""
    from .finance7 import _scene_colors, _space_bg
    bg0, bg1, glow = _scene_colors(rng, pal)
    doc = Doc(W, H, bg0)
    _space_bg(doc, rng, W, H, bg0, bg1, glow)
    s = min(W, H)
    lw = s * 0.0016
    g = s * 0.04
    for _ in range(70):                               # circuit traces in the background
        x, y = round(rng.uniform(0, W) / g) * g, round(rng.uniform(0, H) / g) * g
        pts = [(x, y)]
        for _ in range(rng.randint(2, 5)):
            d = rng.choice([(1, 0), (0, 1), (-1, 0), (1, 1), (1, -1)])
            pts.append((pts[-1][0] + d[0] * g, pts[-1][1] + d[1] * g))
        doc.add("Circuit", Shape(polygon(pts, closed=False), stroke=mix(glow, bg0, 0.7), width=lw))
        doc.add("Circuit", Shape(circle(*pts[-1], lw * 2.5), fill=mix(glow, bg0, 0.5)))
    metals = [("#F2C94C", "#C99A2E"), ("#E0E4EA", "#9AA4B1"), ("#F2994A", "#B9692A"), (mix(glow, "#FFFFFF", 0.3), shade(glow, -0.3))]
    n = rng.randint(5, 9)
    coins = []
    for _ in range(n):
        depth = rng.uniform(0.4, 1.0)
        coins.append((depth, rng.uniform(0.08, 0.92) * W, rng.uniform(0.12, 0.88) * H))
    coins.sort()
    for depth, x, y in coins:
        r = s * 0.13 * depth
        col, rim = rng.choice(metals)
        if depth < 0.6:
            col, rim = mix(col, bg0, 0.35), mix(rim, bg0, 0.35)
        _coin3d(doc, x, y, r, rng.uniform(-0.5, 0.5), rng.uniform(-1.1, 1.1), col, rim, rng.choice(SYMBOLS), glow, bg0)
    return doc, _info("crypto_3d", "3D Cryptocurrency Coins with Circuit Background", ["3d coins", "crypto coins", "digital currency",
                      "circuit lines", "tokens"], ["cryptocurrency", "blockchain", "fintech", "investment", "digital money", "web3", "trading",
                      "technology"], [glow, "#F2C94C"], bg0, tech=True)


STYLES = {"growth_iso": "Isometric growth chart with arrow", "money_iso": "Isometric money, coins and gold",
          "crypto_3d": "3D crypto coins (generic)"}
GENERATORS = {"growth_iso": growth_iso, "money_iso": money_iso, "crypto_3d": crypto_3d}
