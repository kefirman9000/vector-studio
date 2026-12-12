"""Neon isometric scenes on dark backgrounds, with glowing edges and circuit traces:
- holographic trading platform: stepped platform, a big glass chart screen with candles, moving averages and
  volume, side panels, glass cubes holding little charts, and glowing traces running off across the floor;
- neon data city: blocks of servers and towers on a circuit floor, lit edges and rows of lights;
- hacked chip: a red-lit circuit board with heat sinks, capacitors and chips, the centre chip under glass showing a
  warning sign and "NETWORK HACKED";
- glass bank: a bank building inside a glass cube on a glowing platform, chart panels on the cube walls and around
  it, coin stacks and rising bars.
Glass is drawn the way flat vector art does it: back walls tinted, contents inside, then only bright edges and a
few light reflection strips in front."""
import math
import zlib

from . import anim as _A

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, luminance
from .iso import Scene, P, _frame
from .finance import _info, _walk
from .finance7 import _chart_screen, updown
from .finance10 import _place_item, _panel_shapes, _glyph
from . import fonts as _F


def _set_view(a_deg, b_deg, kz):
    """Point the isometric projection at another viewing angle: u runs down-right at a_deg, v down-left at b_deg,
    heights scaled by kz. Returns the previous projection so it can be put back."""
    from . import iso as _iso_mod
    old = _iso_mod.P
    ca, sa = math.cos(math.radians(a_deg)), math.sin(math.radians(a_deg))
    cb, sb = math.cos(math.radians(b_deg)), math.sin(math.radians(b_deg))
    k = 1.0 / math.sqrt(0.75 / max(1e-6, (ca * ca + cb * cb) / 2))           # keep the overall size about the same

    def Pv(u, v, z):
        return ((u * ca - v * cb) * k, (u * sa + v * sb) * k - z * kz)
    _iso_mod.P = Pv
    globals()["P"] = Pv
    return old


def _reset_view(old):
    from . import iso as _iso_mod
    _iso_mod.P = old
    globals()["P"] = old


def _cyl_any(sc, u, v, z, r, h, col, layer, top):
    """A cylinder drawn from projected circle points, correct for any viewing angle."""
    it = sc.item(u - r, v - r, z, u + r, v + r, z + h)
    n = 36
    bot = [P(u + r * math.cos(t), v + r * math.sin(t), z) for t in [math.tau * i / n for i in range(n)]]
    tp = [P(u + r * math.cos(t), v + r * math.sin(t), z + h) for t in [math.tau * i / n for i in range(n)]]
    lo = min(range(n), key=lambda i: bot[i][0])
    hi = max(range(n), key=lambda i: bot[i][0])
    # the front half of the bottom rim runs from the leftmost to the rightmost point through the lowest side
    def run(i0, i1, step):
        out, i = [], i0
        while True:
            out.append(i)
            if i == i1:
                return out
            i = (i + step) % n
    r1, r2 = run(lo, hi, 1), run(lo, hi, -1)
    front = r1 if sum(bot[i][1] for i in r1) / len(r1) > sum(bot[i][1] for i in r2) / len(r2) else r2
    side = [tp[lo]] + [bot[i] for i in front] + [tp[hi]]
    it.add(layer, Shape(polygon(side), fill=shade(col, -0.2)))
    half = front[: len(front) // 2 + 1]
    it.add(layer, Shape(polygon([tp[lo]] + [bot[i] for i in half] + [tp[half[-1]]]), fill=shade(col, -0.05)))
    it.add(layer, Shape(polygon(tp), fill=top))
    return it


class _Extra(Shape):
    """A moving video extra (a data pulse): drawn, but left out when the scene's framing is worked out."""
    __slots__ = ()
    no_fit = True


def _breath(pts3):
    """Videos: 0..1, a slow smooth swell of light, each line at its own moment; 0 for still pictures."""
    if _A.t() is None:
        return 0.0
    if _A.variant(["breathe", "alarm"]) == "alarm":          # alarm videos: every line flashes together
        return _alarm()
    key = zlib.crc32(repr([(round(a, 2), round(b, 2)) for a, b, *_r in pts3[:3]]).encode())
    return 0.5 + 0.5 * _A.wave(1, (key % 1000) / 1000)


def _alarm():
    """0..1, a hard but smooth alarm blink, three times per loop."""
    return 0.5 + 0.5 * math.tanh(5 * _A.wave(3))


def _glow_line(it, layer, pts3, col, w, bg):
    pts = [P(*q) for q in pts3]
    br = _breath(pts3)                                   # videos: the glow around each line swells and fades
    it.add(layer, Shape(polygon(pts, closed=False), stroke=mix(col, bg, 0.75 - 0.25 * br), width=w * 4, cap="round", join="round"))
    it.add(layer, Shape(polygon(pts, closed=False), stroke=mix(col, bg, 0.45 - 0.15 * br), width=w * 2, cap="round", join="round"))
    it.add(layer, Shape(polygon(pts, closed=False), stroke=mix(col, "#FFFFFF", 0.35), width=w, cap="round", join="round"))


def _traces(sc, rng, u0, v0, u1, v1, z, cols, bg, n=14, w=0.025, layer="Traces", it=None):
    """Glowing right-angle circuit traces on a flat surface, with a node at each end. Pass the surface's own item
    so the traces are drawn with it, under everything standing on it."""
    it = it or sc.item(u0, v0, z - 0.01, u1, v1, z)
    for _ in range(n):
        col = rng.choice(cols)
        u, v = rng.uniform(u0, u1), rng.uniform(v0, v1)
        pts = [(u, v, z)]
        for k in range(rng.randint(2, 4)):
            if k % 2 == 0:
                u = min(u1, max(u0, u + rng.choice([-1, 1]) * rng.uniform(0.6, 2.5)))
            else:
                v = min(v1, max(v0, v + rng.choice([-1, 1]) * rng.uniform(0.6, 2.5)))
            pts.append((u, v, z))
        _glow_line(it, layer, pts, col, w, bg)
        for q in (pts[0], pts[-1]):
            x, y = P(*q)
            it.add(layer, Shape(circle(x, y, w * 2.4), fill=mix(col, "#FFFFFF", 0.4)))
        if _A.t() is not None:                               # videos: a pulse of data runs along the trace
            key = zlib.crc32(repr([(round(a, 2), round(b, 2)) for a, b, _z in pts]).encode())
            if key % 4:
                L = [0.0]
                for p0, p1 in zip(pts, pts[1:]):
                    L.append(L[-1] + abs(p1[0] - p0[0]) + abs(p1[1] - p0[1]))
                f_ = _A.frac(1 + key % 2, (key % 997) / 997)
                if key % 3 == 0:
                    f_ = 1 - f_
                d_ = f_ * L[-1]
                for k in range(len(pts) - 1):
                    if L[k] <= d_ <= L[k + 1]:
                        g = (d_ - L[k]) / ((L[k + 1] - L[k]) or 1)
                        q = tuple(pts[k][m] + (pts[k + 1][m] - pts[k][m]) * g for m in range(3))
                        x, y = P(*q)
                        fade = math.sin(math.pi * f_) ** 0.5
                        for rk, a in ((9.0, 0.2), (5.0, 0.45), (2.4, 1.0)):
                            it.add(layer, _Extra(circle(x, y, w * rk), fill=mix(bg, mix(col, "#FFFFFF", 0.6), a * fade)))
                        break
    return it


def _glass_box(sc, u, v, z, du, dv, dz, glow, bg, inside=None, layer="Glass"):
    """A glass box: tinted back walls and floor, contents drawn by inside(it), then bright edges and reflections."""
    it = sc.item(u, v, z, u + du, v + dv, z + dz)
    back = mix(glow, bg, 0.86)
    it.add(layer, Shape(polygon([P(u, v, z), P(u + du, v, z), P(u + du, v, z + dz), P(u, v, z + dz)]), fill=back))
    it.add(layer, Shape(polygon([P(u, v, z), P(u, v + dv, z), P(u, v + dv, z + dz), P(u, v, z + dz)]), fill=shade(back, -0.08)))
    it.add(layer, Shape(polygon([P(u, v, z), P(u + du, v, z), P(u + du, v + dv, z), P(u, v + dv, z)]), fill=mix(glow, bg, 0.6)))
    if inside:
        inside(it)
    # reflections on the two front faces and a faint top
    it.add(layer, Shape(polygon([P(u, v, z + dz), P(u + du, v, z + dz), P(u + du, v + dv, z + dz), P(u, v + dv, z + dz)]), fill=mix(glow, bg, 0.9)))
    for f0, f1 in ((0.15, 0.3), (0.42, 0.5)):
        it.add(layer, Shape(polygon([P(u + du * f0, v + dv, z + dz), P(u + du * f1, v + dv, z + dz), P(u + du * (f1 - 0.15), v + dv, z),
                                      P(u + du * (f0 - 0.15), v + dv, z)]), fill=mix(glow, bg, 0.92)))
    w = max(0.012, min(du, dv, dz) * 0.012)
    edges = [[(u, v + dv, z), (u + du, v + dv, z), (u + du, v, z)], [(u, v + dv, z), (u, v + dv, z + dz)], [(u + du, v + dv, z), (u + du, v + dv, z + dz)],
             [(u + du, v, z), (u + du, v, z + dz)], [(u, v, z + dz), (u + du, v, z + dz), (u + du, v + dv, z + dz), (u, v + dv, z + dz), (u, v, z + dz)]]
    for e in edges:
        _glow_line(it, layer, e, glow, w, bg)
    x, y = P(u + du, v + dv, z + dz)
    it.add(layer, Shape(circle(x, y, w * 2.5), fill=mix(glow, "#FFFFFF", 0.6)))
    return it


def _stepped_platform(sc, u, v, du, dv, steps, col, glow, bg):
    it = None
    for k in range(steps):
        d = k * 0.35
        h = 0.22
        it = sc.box(u + d, v + d, k * h, du - 2 * d, dv - 2 * d, h, shade(col, 0.03 * k), "Platform", top=shade(col, 0.08 + 0.03 * k),
                    left=shade(col, -0.2), right=shade(col, -0.35), it=it)
        z = (k + 1) * h
        _glow_line(it, "Platform", [(u + d, v + dv - d, z), (u + du - d, v + dv - d, z), (u + du - d, v + d, z)], glow, 0.02, bg)
    return it, steps * 0.22


def _bg_glow(doc, W, H, glow, bg, cy=0.48, n=36):
    s = min(W, H)
    for k in range(n, 0, -1):
        doc.add("Background", Shape(ellipse(W / 2, H * cy, s * 0.03 * k * 1.4, s * 0.03 * k), fill=mix(mix(glow, bg, 0.86), bg, (k / n) ** 0.8)))


def _sparks(doc, rng, W, H, cols, n=40):
    s = min(W, H)
    for _ in range(n):
        x, y = rng.uniform(0.05, 0.95) * W, rng.uniform(0.03, 0.5) * H
        if rng.random() < 0.3:
            L = s * rng.uniform(0.05, 0.2)
            doc.add("Sparks", Shape(Path().M(x, y).L(x, y + L), stroke=mix(rng.choice(cols), "#000000", 0.4), width=s * 0.0012))
        doc.add("Sparks", Shape(circle(x, y, s * rng.uniform(0.0012, 0.0032)), fill=mix(rng.choice(cols), "#FFFFFF", 0.3)))


# ======================================================================== holographic trading platform
def holo_trading(rng, W, H, pal):
    bg = rng.choice(["#05080F", "#070B14", "#060912", "#0A0A12"])
    glow = rng.choice(["#38BDF8", "#22D3EE", "#60A5FA"])
    warm = rng.choice(["#F59E0B", "#FB923C", "#F472B6", "#A78BFA"])
    doc, box = _frame(W, H, bg)
    _bg_glow(doc, W, H, glow, bg, 0.5)
    sc = Scene()
    floor = sc.box(-3.5, -3.5, -0.05, 15, 15, 0.05, shade(bg, 0.05), "Floor", top=shade(bg, 0.06))
    _traces(sc, rng, -3.4, -3.4, 11.4, 11.4, 0.002, [glow, warm, glow], bg, n=26, w=0.03, it=floor)
    plat, ztop = _stepped_platform(sc, 0, 0, 8, 7, 3, "#1B2433", glow, bg)
    up, down = (glow, warm) if rng.random() < 0.6 else updown(rng, pal)
    scr = mix(glow, bg, 0.88)
    # big screen standing near the back, along u, facing +v
    sw, sh = 6.0, 3.6
    q = [P(1.0, 2.4, ztop + 0.4 + sh), P(1.0 + sw, 2.4, ztop + 0.4 + sh), P(1.0 + sw, 2.4, ztop + 0.4), P(1.0, 2.4, ztop + 0.4)]
    it = sc.item(1.0, 2.3, ztop, 1.0 + sw, 2.4, ztop + 0.4 + sh)
    shapes = _chart_screen(rng, 1600.0, 960.0, up, down, scr, warm, kind="candles", ui=True)
    _place_item(it, "Screens", shapes, 1600.0, 960.0, q)
    _glow_line(it, "Screens", [(1.0, 2.4, ztop + 0.4), (1.0 + sw, 2.4, ztop + 0.4), (1.0 + sw, 2.4, ztop + 0.4 + sh), (1.0, 2.4, ztop + 0.4 + sh),
                                (1.0, 2.4, ztop + 0.4)], glow, 0.025, bg)
    # a smaller panel behind and one in front low down
    for (a, b, z, w, h, kind) in ((2.2, 1.2, ztop + 2.2, 3.2, 2.2, rng.choice(["area", "bars"])), (1.6, 5.2, ztop + 0.3, 3.0, 1.4, rng.choice(["area", "candles"]))):
        qq = [P(a, b, z + h), P(a + w, b, z + h), P(a + w, b, z), P(a, b, z)]
        it2 = sc.item(a, b - 0.02, z, a + w, b, z + h)
        _place_item(it2, "Screens", _panel_shapes(rng, kind, 400.0, 400.0 * h / w, glow, warm, scr), 400.0, 400.0 * h / w, qq)
    # side panels standing along v
    for (a, b, z, w, h) in ((-0.6, 1.0, ztop + 0.8, 2.6, 2.4), (8.6, 3.0, ztop + 0.2, 2.4, 2.0)):
        qq = [P(a, b, z + h), P(a, b + w, z + h), P(a, b + w, z), P(a, b, z)]
        it3 = sc.item(a, b, z, a + 0.02, b + w, z + h)
        _place_item(it3, "Screens", _panel_shapes(rng, rng.choice(["candles", "area", "bars", "donut"]), 400.0, 400.0 * h / w, glow, warm, scr),
                    400.0, 400.0 * h / w, qq)
    # glass cubes on pedestals with a little chart line inside
    for (u, v) in rng.sample([(-2.6, 3.0), (9.6, 7.0), (-1.5, 8.2), (10.0, -0.5)], 2):
        sc.box(u - 0.15, v - 0.15, 0, 1.6, 1.6, 0.25, "#1B2433", "Pedestal", top="#263244")
        def inside(it_, u=u, v=v):
            vv = _walk(rng, 6, 0.3)
            lo, hi = min(vv), max(vv)
            pts = [(u + 0.2 + 0.9 * i / 5, v + 0.65, 0.4 + 1.2 * (q_ - lo) / (hi - lo + 1e-9)) for i, q_ in enumerate(vv)]
            _glow_line(it_, "Glass", pts, warm, 0.03, bg)
        _glass_box(sc, u, v, 0.25, 1.3, 1.3, 1.9, glow, bg, inside)
    for _ in range(3):                                     # small glowing chips on the floor
        u, v = rng.uniform(-3, 2), rng.uniform(7.5, 11)
        sc.box(u, v, 0, 0.4, 0.4, 0.12, mix(rng.choice([glow, warm]), bg, 0.6), "Chips", top=mix(rng.choice([glow, warm]), bg, 0.3))
    sc.render(doc, box, fill=1.28)
    _sparks(doc, rng, W, H, [glow, warm])
    return doc, _info("holo_trading", "Isometric Holographic Trading Platform with Glass Chart Screens", ["holographic screen", "candlestick chart",
                      "isometric platform", "glass cubes", "circuit lines"], ["stock market", "trading", "fintech", "investment", "data analytics",
                      "futuristic", "technology", "cryptocurrency"], [glow, warm], bg, tech=True)


# ======================================================================== neon data city
def data_city(rng, W, H, pal):
    bg = rng.choice(["#120A2E", "#0B0B2A", "#0E0726", "#071028"])
    c1 = rng.choice(["#22D3EE", "#38BDF8", "#2DD4BF"])
    c2 = rng.choice(["#F472B6", "#E879F9", "#FB7185", "#A78BFA"])
    doc, box = _frame(W, H, bg)
    _bg_glow(doc, W, H, c1, bg, 0.45)
    sc = Scene()
    n = 14
    fl = sc.box(-1, -1, -0.05, n + 2, n + 2, 0.05, mix(bg, c1, 0.08), "Floor", top=mix(bg, c1, 0.1))
    for k in range(0, n + 1, 2):                         # faint grid
        fl.add("Floor", Shape(Path().M(*P(k, -1, 0.001)).L(*P(k, n + 1, 0.001)), stroke=mix(c1, bg, 0.82), width=0.012))
        fl.add("Floor", Shape(Path().M(*P(-1, k, 0.001)).L(*P(n + 1, k, 0.001)), stroke=mix(c1, bg, 0.82), width=0.012))
    _traces(sc, rng, -1, -1, n + 1, n + 1, 0.003, [c2, c2, c1], bg, n=40, w=0.03, it=fl)
    body = rng.choice(["#1B1F3B", "#1A1D33", "#20163A"])
    taken = set()
    for _ in range(40):
        i, j = rng.randint(0, n // 2 - 1) * 2, rng.randint(0, n // 2 - 1) * 2
        if (i, j) in taken:
            continue
        taken.add((i, j))
        h = rng.choice([0.8, 1.2, 1.6, 2.2, 2.8])
        it = sc.box(i + 0.2, j + 0.2, 0, 1.6, 1.6, h, body, "Blocks", top=mix(c1, body, 0.55), left=shade(body, 0.05), right=shade(body, -0.2))
        for k in range(int(h / 0.18) - 1):               # rows of lights on both faces
            z = 0.12 + k * 0.18
            for m in range(rng.randint(2, 6)):
                if rng.random() < 0.7:
                    a = i + 0.35 + m * 0.22
                    sc.on_left(it, j + 1.8, a, z, a + 0.14, z + 0.05, rng.choice([c1, c1, c2, mix(c1, "#FFFFFF", 0.5)]))
            for m in range(rng.randint(1, 5)):
                if rng.random() < 0.6:
                    b = j + 0.35 + m * 0.22
                    sc.on_right(it, i + 1.8, b, z, b + 0.14, z + 0.05, mix(rng.choice([c1, c2]), body, 0.3))
        top = h
        _glow_line(it, "Blocks", [(i + 0.2, j + 1.8, top), (i + 1.8, j + 1.8, top), (i + 1.8, j + 0.2, top)], c1, 0.02, bg)
        if rng.random() < 0.35:                          # a glass crown or an antenna
            _glass_box(sc, i + 0.45, j + 0.45, top, 1.1, 1.1, 0.6, c1, bg)
        elif rng.random() < 0.3:
            an = sc.item(i + 0.9, j + 0.9, top, i + 1.1, j + 1.1, top + 1.2)
            _glow_line(an, "Antenna", [(i + 1.0, j + 1.0, top), (i + 1.0, j + 1.0, top + 1.0)], c2, 0.015, bg)
            x, y = P(i + 1.0, j + 1.0, top + 1.0)
            an.add("Antenna", Shape(circle(x, y, 0.05), fill="#FFFFFF"))
        if len(taken) > 16:
            break
    sc.render(doc, box, fill=1.05)
    _sparks(doc, rng, W, H, [c1, c2], 30)
    return doc, _info("data_city", "Isometric Neon Data City with Server Blocks and Circuit Lines", ["isometric blocks", "server towers",
                      "circuit lines", "neon lights", "data center"], ["big data", "cloud computing", "network", "blockchain", "cyberpunk",
                      "technology", "smart city", "futuristic"], [c1, c2], bg)


# ======================================================================== hacked chip
CHIP_THEMES = {
    "hacked": {"cols": ["#FF2D2D", "#FF3B30", "#FF4D2E", "#FF8A00", "#F43F5E", "#E11D48"], "ink": "#FFD166",
               "words": ["NETWORK HACKED", "SYSTEM HACKED", "ACCESS DENIED", "BREACH DETECTED", "MALWARE FOUND"],
               "lines": ["[PROCESSING]", "//SCAN 0x2348", "SEARCH... TAR/01"]},
    "bitcoin": {"cols": ["#F7931A", "#FF9F1C", "#F59E0B", "#FBBF24"], "ink": "#FFF4D6",
                "words": ["BITCOIN MINING", "CRYPTO MINING", "BLOCKCHAIN", "BITCOIN", "MINING RIG"],
                "lines": ["HASHRATE 210 TH/S", "BLOCK #841203", "REWARD 3.125 BTC"]},
    "finance": {"cols": ["#22C55E", "#10B981", "#34D399", "#16A34A"], "ink": "#ECFDF5",
                "words": ["PROFIT +24.8%", "TRADING ALGORITHM", "FINTECH", "STOCK MARKET", "INVESTMENT"],
                "lines": ["BUY SIGNAL", "ROI +18.2%", "PORTFOLIO 1.24M"]},
    "ai": {"cols": ["#3B82F6", "#6366F1", "#8B5CF6", "#06B6D4"], "ink": "#E0F2FE",
           "words": ["NEURAL ENGINE", "AI PROCESSOR", "MACHINE LEARNING", "DEEP LEARNING", "AI CHIP"],
           "lines": ["TRAINING 98.6%", "LAYERS 128", "TOKENS 4096"]},
    "secure": {"cols": ["#22D3EE", "#14B8A6", "#22C55E", "#38BDF8"], "ink": "#ECFEFF",
               "words": ["SYSTEM SECURE", "ACCESS GRANTED", "ENCRYPTED", "PROTECTED", "FIREWALL ACTIVE"],
               "lines": ["AES-256", "SCAN COMPLETE", "0 THREATS FOUND"]},
}


def _chip_sign(d, theme, col, ink, rng):
    """The picture on the chip's glass, drawn in a 1000 x 1000 box (the text goes below y = 500)."""
    add = lambda sh: d.add("S", sh)          # noqa: E731
    dark = shade(col, -0.6)
    if theme == "hacked":
        add(Shape(polygon([(480, 120), (680, 430), (280, 430)]), fill=dark, stroke=ink, width=34, join="round"))
        add(Shape(rounded_rect(462, 210, 36, 130, 16), fill=ink))
        add(Shape(circle(480, 380, 22), fill=ink))
    elif theme == "bitcoin":                  # a coin with the bitcoin B
        add(Shape(circle(500, 280, 170), fill=dark, stroke=ink, width=26))
        add(Shape(circle(500, 280, 130), stroke=mix(ink, col, 0.5), width=10))
        for sh in _F.text("montserrat_bold", "B", 505, 282, 150, 300, ink, keep_case=True)[0]:
            add(sh)
        for x in (478, 522):
            add(Shape(rect(x - 9, 160, 18, 40), fill=ink))
            add(Shape(rect(x - 9, 362, 18, 40), fill=ink))
    elif theme == "finance":                  # rising bars and an arrow
        for k, h in enumerate((90, 150, 210, 290)):
            add(Shape(rect(300 + k * 105, 430 - h, 70, h), fill=mix(col, ink, 0.2 + 0.15 * k)))
        add(Shape(polygon([(290, 330), (420, 250), (520, 290), (690, 140)], closed=False), stroke=ink, width=26, join="round"))
        add(Shape(polygon([(720, 110), (705, 205), (625, 140)]), fill=ink))
    elif theme == "ai":
        for sh in _F.text("montserrat_bold", "AI", 500, 280, 210, 600, ink, keep_case=True)[0]:
            add(sh)
        add(Shape(rounded_rect(270, 110, 460, 350, 40), stroke=ink, width=20))
        for k in range(5):
            for y in (110, 460):
                x = 320 + k * 90
                add(Shape(rect(x - 8, y - 50 if y == 110 else y, 16, 50), fill=mix(ink, col, 0.3)))
    else:                                     # secure: a shield with a check
        sh_ = Path().M(500, 110).C(580, 150, 640, 160, 690, 160).C(690, 330, 610, 410, 500, 450).C(390, 410, 310, 330, 310, 160).C(360, 160, 420, 150, 500, 110).Z()
        add(Shape(sh_, fill=dark, stroke=ink, width=26))
        add(Shape(polygon([(410, 285), (475, 350), (600, 220)], closed=False), stroke=ink, width=40, join="round"))


def chip_bitcoin(rng, W, H, pal):
    return hacked_chip(rng, W, H, pal, theme="bitcoin")


def chip_finance(rng, W, H, pal):
    return hacked_chip(rng, W, H, pal, theme="finance")


def chip_ai(rng, W, H, pal):
    return hacked_chip(rng, W, H, pal, theme="ai")


def chip_secure(rng, W, H, pal):
    return hacked_chip(rng, W, H, pal, theme="secure")


def hacked_chip(rng, W, H, pal, theme="hacked"):
    """Picks a viewing angle (classic isometric, turned left or right, lower or higher), a zoom (whole board to
    a close-up of the chip) and a framing, then draws the scene."""
    view = rng.choice([(30, 30, 1.0), (20, 40, 1.0), (40, 20, 1.0), (15, 50, 0.9), (50, 15, 0.9), (25, 25, 0.75), (35, 35, 1.15)])
    old = _set_view(*view)
    try:
        return _hacked_chip(rng, W, H, pal, theme)
    finally:
        _reset_view(old)


def _hacked_chip(rng, W, H, pal, theme="hacked"):
    th = CHIP_THEMES[theme]
    cs = th["cols"]
    red = rng.choice(cs[:3]) if rng.random() < 0.75 else rng.choice(cs)
    bg = shade(red, -0.88)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    board = mix(rng.choice(["#2A1F22", "#241B1E", "#2B2426", "#22252B"]) if theme == "hacked" else rng.choice(["#22252B", "#1F2329", "#26282E"]),
                red, 0.06)
    n = 14
    bd = sc.box(-1, -1, -0.4, n + 2, n + 2, 0.4, board, "Board", top=shade(board, 0.06))
    _traces(sc, rng, -1, -1, n + 1, n + 1, 0.002, [red, mix(red, "#FFFFFF", 0.3)], bg, n=45, w=0.022, it=bd)
    met = rng.choice(["#3A3A40", "#45454C", "#38343A"])
    # heat sinks, memory, capacitors, connectors and small chips around the board
    rng_spots = [(0.5, 0.5), (9.5, 0.5), (0.5, 9.5), (10.5, 10.5), (4.5, 11.5), (11.5, 4.5), (0.5, 5.0), (6.0, 0.4)]
    rng.shuffle(rng_spots)
    for k, (u, v) in enumerate(rng_spots):
        kind = k % 4
        if kind == 0:                                     # heat sink: a block with fins
            it = sc.box(u, v, 0, 2.4, 2.0, 0.3, met, "Parts", top=shade(met, 0.1))
            for f in range(9):
                sc.box(u + 0.1 + f * 0.25, v + 0.1, 0.3, 0.1, 1.8, 0.7, shade(met, 0.15), "Parts", top=mix(red, met, 0.5), it=it)
        elif kind == 1:                                   # memory sticks
            for f in range(3):
                it = sc.box(u + f * 0.6, v, 0, 0.3, 2.6, 0.7, shade(met, -0.1), "Parts", top=shade(met, 0.1))
                for m in range(5):
                    sc.on_left(it, v + 2.6, u + f * 0.6 + 0.04, 0.2, u + f * 0.6 + 0.26, 0.5, mix(red, met, 0.4)) if m == 0 else None
                    sc.on_right(it, u + f * 0.6 + 0.3, v + 0.2 + m * 0.48, 0.25, v + 0.5 + m * 0.48, 0.5, mix(red, met, 0.3))
        elif kind == 2:                                   # capacitors
            for f in range(4):
                _cyl_any(sc, u + (f % 2) * 0.8 + 0.4, v + (f // 2) * 0.8 + 0.4, 0, 0.32, rng.uniform(0.5, 0.9), met, "Parts", mix(red, met, 0.6))
        else:                                             # a chip with legs
            it = sc.box(u, v, 0, 1.6, 1.6, 0.2, "#1A1416", "Parts", top="#231B1E")
            for f in range(6):
                sc.on_left(it, v + 1.6, u + 0.15 + f * 0.24, 0.0, u + 0.25 + f * 0.24, 0.1, mix(red, "#FFFFFF", 0.4))
            sc.on_top(it, 0.201, u + 0.4, v + 0.4, u + 1.2, v + 1.2, mix(red, "#1A1416", 0.5))
    # the main chip under glass
    cu, cv, cw = 4.5, 4.5, 4.0
    chip = sc.box(cu, cv, 0, cw, cw, 0.35, "#1C1416", "Chip", top="#2A1A1E")
    for f in range(14):
        sc.on_left(chip, cv + cw, cu + 0.15 + f * 0.27, 0.05, cu + 0.27 + f * 0.27, 0.2, mix(red, "#FFFFFF", 0.3))
        sc.on_right(chip, cu + cw, cv + 0.15 + f * 0.27, 0.05, cv + 0.27 + f * 0.27, 0.2, mix(red, "#000000", 0.2))
    gl = sc.item(cu + 0.2, cv + 0.2, 0.35, cu + cw - 0.2, cv + cw - 0.2, 0.6)
    z = 0.6
    top = [P(cu + 0.3, cv + 0.3, z), P(cu + cw - 0.3, cv + 0.3, z), P(cu + cw - 0.3, cv + cw - 0.3, z), P(cu + 0.3, cv + cw - 0.3, z)]
    gl.add("Glass", Shape(polygon(top), fill=mix(red, bg, 0.55)))
    live = _A.t() is not None
    steps = 24 if live else 6                            # videos: a smooth glow (no visible steps) that slowly pulses
    pulse = ((_alarm() if _A.variant(["breathe", "alarm"]) == "alarm" else 0.5 + 0.5 * _A.wave(1))) if live else 0.0
    hot = mix(red, "#FFFFFF", 0.3 * pulse)                # brighter at the peak; the glow keeps its size (no zooming look)
    for k in range(steps, 0, -1):
        f = 0.5 - k * 0.36 / steps
        qq = [P(cu + cw * f, cv + cw * f, z), P(cu + cw * (1 - f), cv + cw * f, z), P(cu + cw * (1 - f), cv + cw * (1 - f), z), P(cu + cw * f, cv + cw * (1 - f), z)]
        gl.add("Glass", Shape(polygon(qq), fill=mix(hot, mix(red, bg, 0.55), k / steps)))
    _glow_line(gl, "Glass", [(cu + 0.3, cv + 0.3, z), (cu + cw - 0.3, cv + 0.3, z), (cu + cw - 0.3, cv + cw - 0.3, z), (cu + 0.3, cv + cw - 0.3, z),
                             (cu + 0.3, cv + 0.3, z)], mix(red, "#FFFFFF", 0.4), 0.03, bg)
    # sign and text lying on the glass, drawn flat and mapped onto the top face
    d = Doc(1000, 1000, "#000000")
    gold = mix(th["ink"], red, 0.25)
    _chip_sign(d, theme, red, gold, rng)
    word = rng.choice(th["words"])
    for sh in _F.text("montserrat_bold", word, 500, 560, 70, 900, gold, keep_case=True)[0]:
        d.add("S", sh)
    for k, ln in enumerate(th["lines"]):
        for sh in _F.text("montserrat", ln, 500, 660 + k * 60, 34, 700, mix(gold, red, 0.3), keep_case=True)[0]:
            d.add("S", sh)
    shapes = [sh for _, ss in d.layers for sh in ss]
    tilt = rng.choice([0, 0, 0, -10, 10, -20, 20, -32, 32])          # a turned camera (dutch angle)
    rots = [[top[(k + i) % 4] for i in range(4)] for k in range(4)]   # the text goes the way that reads most level

    def lean(q):
        a = math.degrees(math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0])) + tilt
        return abs((a + 180) % 360 - 180)
    corners = min(rots, key=lean)
    _place_item(gl, "Glass", shapes, 1000.0, 1000.0, corners)
    # a raised frame of light lines above the chip
    fr = sc.item(cu - 0.4, cv - 0.4, 0, cu + cw + 0.4, cv + cw + 0.4, 1.4)
    for k in range(3):
        o = 0.4 + k * 0.15
        _glow_line(fr, "Frame", [(cu - o, cv + cw + o, 0.9 + k * 0.05), (cu - o, cv - o, 0.9 + k * 0.05), (cu + cw + o, cv - o, 0.9 + k * 0.05)],
                   mix(red, "#FFFFFF", 0.5), 0.015, bg)
    # framing: render to a scratch document, then zoom in on a point near the chip
    tmp = Doc(W, H, bg)
    k, tx, ty = sc.render(tmp, box, fill=1.0)
    zoom = rng.choice([1.0, 1.4, 1.75, 1.75, 2.3, 3.0])
    if tilt and zoom < 1.4:
        zoom = 1.4
    fx, fy = P(cu + cw / 2, cv + cw / 2, 0.6)
    fx, fy = fx * k + tx, fy * k + ty
    if zoom > 1.0:
        ox, oy = W * rng.uniform(-0.18, 0.18), H * rng.uniform(-0.12, 0.12)
        if zoom >= 2.3:
            ox, oy = ox * 0.4, oy * 0.4
        cxw, cyw = W / 2 + ox, H / 2 + oy
    else:
        cxw, cyw = fx, fy
    for name, shapes in tmp.layers:
        if name == "Background":
            continue
        for sh in shapes:
            ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            m = (lambda x, y: (cxw + ((x - fx) * ct - (y - fy) * st) * zoom, cyw + ((x - fx) * st + (y - fy) * ct) * zoom))
            doc.add(name, Shape(sh.path.map(m), sh.fill, sh.stroke, sh.width * zoom, sh.cap, sh.join, sh.evenodd))
    meta = {
        "hacked": ("hacked_chip", f"Isometric Circuit Board with Hacked Chip Warning: {word.title()}", ["warning sign", "hacker attack"],
                   ["cyber security", "cyber attack", "malware", "virus", "data breach", "hacking", "vulnerability", "technology"]),
        "bitcoin": ("chip_bitcoin", f"Isometric Bitcoin Mining Chip on Circuit Board: {word.title()}", ["bitcoin", "crypto coin", "mining"],
                    ["bitcoin", "cryptocurrency", "crypto mining", "blockchain", "digital currency", "btc", "fintech", "technology"]),
        "finance": ("chip_finance", f"Isometric Fintech Chip with Growth Chart on Circuit Board: {word.title()}", ["growth chart", "rising bars"],
                    ["fintech", "finance", "stock market", "trading", "investment", "profit", "algorithmic trading", "technology"]),
        "ai": ("chip_ai", f"Isometric AI Processor Chip on Circuit Board: {word.title()}", ["ai chip", "processor", "neural engine"],
               ["artificial intelligence", "ai", "machine learning", "deep learning", "processor", "computing", "neural network", "technology"]),
        "secure": ("chip_secure", f"Isometric Secure Chip with Shield on Circuit Board: {word.title()}", ["shield", "check mark", "protection"],
                   ["cyber security", "data protection", "encryption", "secure", "firewall", "privacy", "safety", "technology"]),
    }[theme]
    return doc, _info(meta[0], meta[1], ["circuit board", "computer chip", word.lower()] + meta[2], meta[3], [red, board], bg, tech=True)


# ======================================================================== glass bank
def glass_bank(rng, W, H, pal):
    bg = rng.choice(["#050A24", "#060B2A", "#070726", "#04102A"])
    glow = rng.choice(["#3B82F6", "#2563EB", "#6366F1", "#06B6D4", "#8B5CF6"])
    g2 = rng.choice(["#22D3EE", "#A78BFA", "#60A5FA", "#F472B6"])
    doc, box = _frame(W, H, bg)
    _bg_glow(doc, W, H, glow, bg, 0.5)
    sc = Scene()
    plat, ztop = _stepped_platform(sc, 0, 0, 6.4, 6.4, 3, shade(glow, -0.55), mix(g2, "#FFFFFF", 0.2), bg)
    cu, cv, cw = 1.0, 1.0, 4.4
    bank_col = mix(glow, "#FFFFFF", 0.25)

    def inside(it):
        z0 = ztop
        # chart cards on the back walls
        for (a, b, w, h, kind) in ((cu + 0.4, cv, 1.6, 1.4, "donut"), (cu + 2.3, cv, 1.6, 1.4, "bars")):
            qq = [P(a, b + 0.01, z0 + 1.6 + h), P(a + w, b + 0.01, z0 + 1.6 + h), P(a + w, b + 0.01, z0 + 1.6), P(a, b + 0.01, z0 + 1.6)]
            _place_item(it, "Glass", _panel_shapes(rng, kind, 400.0, 400.0 * h / w, g2, glow, mix(glow, bg, 0.8)), 400.0, 400.0 * h / w, qq)
        for (a, b, w, h, kind) in ((cu + 0.01, cv + 0.4, 1.6, 1.4, "area"), (cu + 0.01, cv + 2.3, 1.6, 1.4, "candles")):
            qq = [P(a, b, z0 + 1.6 + h), P(a, b + w, z0 + 1.6 + h), P(a, b + w, z0 + 1.6), P(a, b, z0 + 1.6)]
            _place_item(it, "Glass", _panel_shapes(rng, kind, 400.0, 400.0 * h / w, g2, glow, mix(glow, bg, 0.8)), 400.0, 400.0 * h / w, qq)
        # the bank building: steps, columns, a beam and a pediment with a coin
        bu, bv, bw = cu + 1.0, cv + 1.0, 2.4
        for k in range(2):
            d = k * 0.15
            for face in ("top", "left", "right"):
                pass
            q_top = [P(bu + d, bv + d, z0 + 0.12 * (k + 1)), P(bu + bw - d, bv + d, z0 + 0.12 * (k + 1)), P(bu + bw - d, bv + bw - d, z0 + 0.12 * (k + 1)),
                     P(bu + d, bv + bw - d, z0 + 0.12 * (k + 1))]
            q_l = [P(bu + d, bv + bw - d, z0 + 0.12 * k), P(bu + bw - d, bv + bw - d, z0 + 0.12 * k), P(bu + bw - d, bv + bw - d, z0 + 0.12 * (k + 1)),
                   P(bu + d, bv + bw - d, z0 + 0.12 * (k + 1))]
            q_r = [P(bu + bw - d, bv + d, z0 + 0.12 * k), P(bu + bw - d, bv + bw - d, z0 + 0.12 * k), P(bu + bw - d, bv + bw - d, z0 + 0.12 * (k + 1)),
                   P(bu + bw - d, bv + d, z0 + 0.12 * (k + 1))]
            it.add("Bank", Shape(polygon(q_l), fill=shade(bank_col, -0.15)))
            it.add("Bank", Shape(polygon(q_r), fill=shade(bank_col, -0.3)))
            it.add("Bank", Shape(polygon(q_top), fill=mix(g2, "#FFFFFF", 0.4)))
        zb = z0 + 0.24
        colh = 1.1
        cols = [(bu + 0.45 + i * 0.5, bv + bw - 0.5) for i in range(4)] + [(bu + bw - 0.5, bv + 0.45 + i * 0.5) for i in range(3)]
        for (x, y) in sorted(cols, key=lambda c: c[0] + c[1]):
            a, b = P(x, y, zb), P(x, y, zb + colh)
            it.add("Bank", Shape(Path().M(*a).L(*b), stroke=shade(bank_col, -0.1), width=0.2))
            it.add("Bank", Shape(Path().M(a[0] - 0.04, a[1]).L(b[0] - 0.04, b[1]), stroke=mix(bank_col, "#FFFFFF", 0.3), width=0.06))
        zt = zb + colh
        beam_top = [P(bu, bv, zt + 0.2), P(bu + bw, bv, zt + 0.2), P(bu + bw, bv + bw, zt + 0.2), P(bu, bv + bw, zt + 0.2)]
        it.add("Bank", Shape(polygon([P(bu, bv + bw, zt), P(bu + bw, bv + bw, zt), P(bu + bw, bv + bw, zt + 0.2), P(bu, bv + bw, zt + 0.2)]), fill=shade(bank_col, -0.1)))
        it.add("Bank", Shape(polygon([P(bu + bw, bv, zt), P(bu + bw, bv + bw, zt), P(bu + bw, bv + bw, zt + 0.2), P(bu + bw, bv, zt + 0.2)]), fill=shade(bank_col, -0.28)))
        it.add("Bank", Shape(polygon(beam_top), fill=mix(bank_col, "#FFFFFF", 0.2)))
        ridge = (bu + bw / 2, zt + 0.95)
        it.add("Bank", Shape(polygon([P(bu, bv + bw, zt + 0.2), P(bu + bw, bv + bw, zt + 0.2), P(bu + bw, bv + bw / 2, ridge[1]), P(bu, bv + bw / 2, ridge[1])]),
                             fill=mix(bank_col, "#FFFFFF", 0.1)))
        it.add("Bank", Shape(polygon([P(bu + bw, bv, zt + 0.2), P(bu + bw, bv + bw, zt + 0.2), P(bu + bw, bv + bw / 2, ridge[1])]), fill=shade(bank_col, -0.2)))
        x, y = P(bu + bw, bv + bw / 2, zt + 0.48)
        it.add("Bank", Shape(ellipse(x, y, 0.16, 0.2), fill=bg))
        _glyph(lambda sh: it.add("Bank", sh), "$", x, y, 0.18, mix(g2, "#FFFFFF", 0.3))

    _glass_box(sc, cu, cv, ztop, cw, cw, 4.0, mix(glow, g2, 0.3), bg, inside)
    # coin stacks and bars on small plates in front
    for (u, v, n) in ((-1.6, 7.0, 6), (-0.7, 8.0, 4)):
        it = None
        for k in range(n):
            it = sc.cyl(u, v, k * 0.1, 0.55, 0.1, shade(glow, -0.2 + 0.04 * (k % 2)), "Coins", top=mix(glow, "#FFFFFF", 0.2), it=it)
    bp = sc.box(7.0, 5.0, 0, 3.0, 1.6, 0.1, shade(glow, -0.6), "Bars")
    del bp
    for k, h in enumerate((0.6, 1.3, 2.0, 2.8)):
        sc.box(7.2 + k * 0.7, 5.4, 0.1, 0.55, 0.8, h, mix(glow, g2, k / 3), "Bars", top=mix(mix(glow, g2, k / 3), "#FFFFFF", 0.4))
    # floating panels on both sides
    scr = mix(glow, bg, 0.82)
    for (a, b, z, w, h) in ((-2.2, -1.0, 3.8, 3.2, 2.0), (-2.6, 1.6, 1.0, 3.2, 2.0)):
        qq = [P(a, b, z + h), P(a + w, b, z + h), P(a + w, b, z), P(a, b, z)]
        it = sc.item(a, b - 0.02, z, a + w, b, z + h)
        _place_item(it, "Panels", _panel_shapes(rng, rng.choice(["donut", "area", "bars"]), 400.0, 400.0 * h / w, g2, glow, scr), 400.0, 400.0 * h / w, qq)
    for (a, b, z, w, h) in ((8.0, -1.4, 3.6, 3.2, 2.0), (8.4, 1.6, 1.4, 3.0, 2.0)):
        qq = [P(a, b, z + h), P(a, b + w, z + h), P(a, b + w, z), P(a, b, z)]
        it = sc.item(a, b, z, a + 0.02, b + w, z + h)
        _place_item(it, "Panels", _panel_shapes(rng, rng.choice(["candles", "donut", "area"]), 400.0, 400.0 * h / w, g2, glow, scr), 400.0, 400.0 * h / w, qq)
    sc.render(doc, box, fill=0.92)
    return doc, _info("glass_bank", "Isometric Digital Bank in a Glass Cube with Financial Charts", ["digital bank", "glass cube", "bank building",
                      "chart panels", "coin stacks", "bar chart"], ["online banking", "fintech", "finance", "investment", "data analytics",
                      "technology", "banking", "money"], [glow, g2], bg, tech=True)


STYLES = {"holo_trading": "Holographic trading platform (isometric)", "glass_bank": "Bank in a glass cube (isometric)",
          "chip_bitcoin": "Bitcoin mining chip on circuit board (isometric)", "chip_finance": "Fintech chip with growth chart (isometric)"}
GENERATORS = {"holo_trading": holo_trading, "glass_bank": glass_bank, "chip_bitcoin": chip_bitcoin, "chip_finance": chip_finance}
TECH = {"data_city": data_city}
CYBER = {"hacked_chip": hacked_chip}
