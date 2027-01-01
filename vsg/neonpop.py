"""Two ways to color all of a bling design at once: neon rainbow, as on the stickers and school folders of the nineties (hot pink runs into orange, yellow, aqua and violet, with spots,
stripes and stars on it), and holographic foil. Fillings for the letters, a sky of their own, and the colours for all the other pages."""
import math
import random

import numpy as np

from . import params
from .core import Shape, circle, mix
from .overprint import SC

TAU = math.tau
COLORS = {"none": "As it is", "rainbow": "Neon rainbow (90s stickers)", "holo": "Holographic"}
RAINBOW = ("#FF2E9A", "#FF5A6A", "#FF9A2E", "#FFE23C", "#7CF25A", "#22E0D0", "#2EA0FF", "#7A4BFF", "#D63CF0")
FOIL = ("#FF8AC0", "#FFC08A", "#F8F09A", "#A8F0C0", "#7ADCF4", "#8AA8FA", "#C0A8F8", "#F0A8E0")
MIST = {"rainbow": (["#14043A", "#4A12B0", "#B81EC8", "#FF3C9A", "#FF9A3C", "#FFE85A", "#FFFFE8"], ["#06083A", "#1A2AB8", "#1E8CF0", "#22E0D0", "#8AF26A", "#FFF05A", "#FFFFF0"], ["#1A0438", "#6A14A8", "#F02EA8", "#FF6AC8", "#7ADCFF", "#C8FFF4", "#FFFFFF"]),
        "holo": (["#2A1448", "#7A3A9E", "#E070C0", "#FFB494", "#CFF2C0", "#9ADCFA", "#F4ECFF"], ["#14204A", "#4458B0", "#8A8CF0", "#E29CE8", "#FFC8C0", "#D4F8DC", "#F8FFFF"])}
METAL = ["#2A0E5A", "#8A28C8", "#FF4AB4", "#FFB45A", "#FFF07A", "#9AF6FF", "#FFFFFF"]                      # an edge that runs through the rainbow
FACES = {"neon": "Neon rainbow", "spots": "Rainbow leopard", "zebra": "Rainbow tiger stripes", "starry": "Rainbow with stars"}
WALLS = {"pop": "Neon rainbow sky"}
ON = {"pop": "in a Neon Rainbow Sky"}


def on():
    c = getattr(params.get(), "bl_color", "none")
    return c if c in MIST else None


def _along(C, v):
    """A colour of a row that comes round again."""
    v = (v % 1.0) * len(C)
    i = int(v)
    return mix(C[i % len(C)], C[(i + 1) % len(C)], v - i)


def dress(L, rng):
    """The look L in these colours: whatever the user has not picked himself."""
    how, p = on(), params.get()
    if not how:
        return
    from . import bling as B, japanart, japanese
    g = random.Random(f"{how}{L.font}{L.own}")
    free = lambda k: getattr(p, k) in ("auto", "")
    if free("bl_face"):
        L.face = g.choice(["neon", "neon", "starry", "starry", "spots", "spots", "zebra", "iced", "fine", "holo"] if how == "rainbow" else ["holo"] * 5 + ["oil", "iced", "fine", "starry"])
    if free("bl_stone") and L.stone != "own":
        L.stone, L.st = "rainbow", B.STONE["rainbow"] if "rainbow" in B.STONE else L.st
    if free("bl_metal") and L.metal != "own":
        L.metal = "holo"
        L.mt = METAL if how == "rainbow" else B.METAL["holo"]
    L.mist = L.mist or g.choice(MIST[how])
    if free("bl_back") and p.background not in ("white", "light", "dark") and not L.page:
        own = ["waves", "blossom", "signs"] if japanese.on() else []
        L.back = g.choice((["pop"] * 6 + ["silk", "liquid", "smoke", "waves"] if how == "rainbow" else ["hologram"] * 5 + ["pop", "silk", "waves", "liquid"]) + own * 2)
        params.note(bl_back=L.back)
    if free("bl_side"):
        L.side = [mix(c, "#1A0438", k) for c, k in zip(("#3A0A7A", "#7A1EC8", "#F02EA8", "#FF7A3C", "#FFD83C", "#3CE0E8", "#FFFFFF"), (0.5, 0.35, 0.2, 0.1, 0.0, 0.0, 0.0))]
    L.line = L.mt[0]


def _row():
    return FOIL if on() == "holo" else RAINBOW


def _ground(doc, layer, rng, U, box, h, much=1.0):
    """The run of colours, slantwise over the whole word, softly pushed about."""
    from .bling import _noise, _sheet
    x0, y0, x1, y1 = box
    k = h / 34 if (x1 - x0) / h < 9 else h / 26
    nx, ny = int((x1 - x0) / k) + 3, int((y1 - y0) / k) + 3
    g = np.random.default_rng(rng.getrandbits(32))
    Y, X = np.mgrid[0:ny, 0:nx].astype(np.float32) * (k / h)
    C, turn = _row(), rng.random()
    far = max(1.2, 0.85 * (x1 - x0) / h + 0.5)
    F = (X + 0.55 * Y) / far * 0.98 + 0.10 * much * (_noise(g, ny, nx, 0.5 * h / k)[:ny, :nx] - 0.5)
    F = (F - F.min()) / max(1e-6, float(F.max() - F.min())) * 0.998
    n = 4 * len(C)
    ramp = [_along(C, turn + 0.94 * (i / n)) for i in range(n + 1)]
    _sheet(doc, layer, F, k, x0 - k / 2, y0 - k / 2, ramp, U, 22)
    return lambda x, y: _along(C, turn + 0.94 * max(0.0, min(1.0, ((x - x0) / h + 0.55 * (y - y0) / h) / far)) ** 0.9)


def _finish(doc, layer, letters, L, U, h):
    from . import bling as B
    B._gloss(doc, layer, letters, h, "#FFFFFF", 0.40)


def _neon(doc, layer, rng, U, letters, L, h, box):
    _ground(doc, layer, rng, U, box, h)
    _finish(doc, layer, letters, L, U, h)
    return _glints(rng, U, box, h)


def _glints(rng, U, box, h, many=60):
    from .bling import _inside
    P = np.array([(rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])) for _ in range(4 * many)])
    return [(float(x), float(y), 0.02 * h) for x, y in P[_inside(P, U)]][:many]


def star(x, y, r, a=0.0, k=0.50, n=5):
    return [(x + r * (1 if i % 2 == 0 else k) * math.sin(a + math.pi * i / n), y - r * (1 if i % 2 == 0 else k) * math.cos(a + math.pi * i / n)) for i in range(2 * n)]


def spark(x, y, r):
    """A twinkle with four points."""
    out = []
    for i in range(16):
        q = (1.0, 0.34, 0.16, 0.34)[i % 4] if i % 4 else 1.0
        out.append((x + r * q * math.sin(TAU * i / 16), y - r * q * math.cos(TAU * i / 16)))
    return out


def _starry(doc, layer, rng, U, letters, L, h, box):
    """Stars of every size strewn over the colours, and twinkles between them."""
    from .bling import Tones
    at = _ground(doc, layer, rng, U, box, h)
    T, W, n = Tones(), Tones(), int(15 * (box[2] - box[0]) * (box[3] - box[1]) / h / h)
    for _ in range(n):
        x, y, q = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3]), rng.random()
        if q < 0.55:
            r, a = h * rng.uniform(0.035, 0.085), rng.uniform(0, TAU)
            T.put(mix(at(x, y), "#3A0A7A", 0.45), star(x + 0.10 * r, y + 0.16 * r, 1.25 * r, a))
            W.put(mix(at(x + 0.5 * h, y), "#FFFFFF", 0.45), star(x, y, r, a))
            W.put("#FFFFFF", star(x - 0.06 * r, y - 0.08 * r, 0.52 * r, a))
        else:
            W.put("#FFFFFF", spark(x, y, h * rng.uniform(0.02, 0.055)))
    T.lay(doc, layer, U)
    W.lay(doc, layer, U)
    _finish(doc, layer, letters, L, U, h)
    return _glints(rng, U, box, h)


def _spots(doc, layer, rng, U, letters, L, h, box):
    """The coat of a leopard in colours that no leopard has."""
    from .bling import Tones
    at = _ground(doc, layer, rng, U, box, h, 0.6)
    x0, y0, x1, y1 = box
    s, dark = 0.170 * h, "#2A0A5A" if on() != "holo" else "#5A3A9C"
    S, B_ = Tones(), Tones()
    for j in range(-1, int((y1 - y0) / s / 0.85) + 2):
        for i in range(-1, int((x1 - x0) / s) + 2):
            x, y = x0 + (i + 0.5 * (j % 2) + rng.uniform(-0.2, 0.2)) * s, y0 + (j + rng.uniform(-0.18, 0.18)) * s * 0.85
            r, a0, sq = s * rng.uniform(0.27, 0.38), rng.uniform(0, TAU), rng.uniform(0.75, 1.0)
            B_.put(mix(at(x + 0.9 * h, y), "#FF2EC8", 0.25), [(x + 0.8 * r * math.cos(TAU * k / 12), y + 0.8 * r * sq * math.sin(TAU * k / 12)) for k in range(12)])
            n = rng.choice([2, 2, 3, 3])
            for q in range(n):
                a, d = a0 + TAU * q / n, TAU / n * rng.uniform(0.55, 0.76)
                f = lambda e, k: (x + r * k * (1 + 0.10 * math.sin(5 * e + a0)) * math.cos(e), y + sq * r * k * (1 + 0.10 * math.sin(5 * e + a0)) * math.sin(e))
                S.put(dark, [f(a + d * z / 8, 1.14) for z in range(9)] + [f(a + d * z / 8, 0.68) for z in range(8, -1, -1)])
    B_.lay(doc, layer, U)
    S.lay(doc, layer, U)
    _finish(doc, layer, letters, L, U, h)
    return _glints(rng, U, box, h)


def _zebra(doc, layer, rng, U, letters, L, h, box):
    """Stripes that come from both sides and run out to a point."""
    from .bling import Tones
    _ground(doc, layer, rng, U, box, h, 0.6)
    x0, y0, x1, y1 = box
    dark, T, s = "#2A0A5A" if on() != "holo" else "#5A3A9C", Tones(), 0.20 * h
    for i in range(-2, int((x1 - x0) / s) + 3):
        for up in (0, 1):
            x, long = x0 + (i + 0.5 * up + rng.uniform(-0.12, 0.12)) * s, (y1 - y0) * rng.uniform(0.42, 0.72)
            w, ph, A, B_ = s * rng.uniform(0.17, 0.27), rng.uniform(0, TAU), [], []
            for z in range(15):
                t = z / 14
                y = y0 - 0.05 * h + long * t if up else y1 + 0.05 * h - long * t
                u = x + 0.30 * s * math.sin(3.6 * t + ph) + 0.5 * s * t * (1 if up else -1)
                k = w * (1 - t) ** 0.7 * (1 + 0.22 * math.sin(9 * t + ph))
                A.append((u - k, y))
                B_.append((u + k, y))
            T.put(dark, A + B_[::-1])
    T.lay(doc, layer, U)
    _finish(doc, layer, letters, L, U, h)
    return _glints(rng, U, box, h)


PAINTS = {"neon": _neon, "spots": _spots, "zebra": _zebra, "starry": _starry}


def told(stone, metal):
    return {"neon": "Neon Rainbow", "spots": "Rainbow Leopard Print", "zebra": "Rainbow Tiger Stripe", "starry": "Rainbow Star"}


# ---------------------------------------------------------------- the sky
def lay(doc, rng, kind, W, H, L):
    """A sky that runs through the rainbow, with a bow of light, puffs of cloud, glossy stars, hearts and bubbles."""
    from . import walls as Q
    G, m = random.Random(rng.getrandbits(32)), min(W, H)
    C = FOIL if on() == "holo" else RAINBOW
    doc.field, turn, lean = None, G.random(), G.choice([-1, 1]) * G.uniform(0.25, 0.6)
    doc.background = _along(C, turn)
    n, far = 64, 0.80
    for i in range(n):                                                        # bands that lie a little slanted
        y = H * (i / n * (1 + abs(lean)) - abs(lean) / 2)
        a, b = y + lean * H / 2, y - lean * H / 2
        doc.add("Wall", Shape(Q_path([[(0, max(-9, a)), (W, max(-9, b)), (W, H + 9), (0, H + 9)]]), fill=mix(_along(C, turn + far * i / n), "#3A0A8A", 0.10)))
    cx, cy, R = W * G.choice([0.12, 0.88]), H * G.uniform(0.95, 1.1), G.uniform(0.80, 0.95) * max(W, H)
    for i in range(18):                                                       # the bow
        r = R * (1 - 0.016 * i)
        doc.add("Wall", Shape(circle(cx, cy, r), fill=mix(_along(RAINBOW, i / 18 * 0.9), "#FFFFFF", 0.12 + 0.20 * (on() == "holo"))))
    for i in range(16):
        t = i / 15
        doc.add("Wall", Shape(circle(cx, cy, R * (0.712 - 0.040 * i)), fill=mix(_along(C, turn + 0.35 + 0.30 * t), "#5A1EC8", 0.22)))
    S = []
    for _ in range(round(5 * max(1, W * H / m / m))):                         # clouds, near the edges of the page
        x, y = G.choice([G.uniform(-0.05, 0.25), G.uniform(0.75, 1.05)]) * W, G.choice([G.uniform(0.02, 0.24), G.uniform(0.78, 0.98)]) * H
        S.append((x, y, m * G.uniform(0.10, 0.17), 0.0, "cloud", G.random()))
    spot = lambda: next(q for q in ((G.uniform(0, W), G.uniform(0, H)) for _ in range(99)) if math.hypot((q[0] / W - 0.5) / 0.47, (q[1] / H - 0.5) / 0.40) > 0.85 or G.random() < 0.06)
    for what, many, lo, hi in (("star", 15, 0.018, 0.055), ("heart", 9, 0.020, 0.050), ("bubble", 11, 0.016, 0.050), ("spark", 60, 0.006, 0.024)):
        for _ in range(round(many * max(1.0, W * H / m / m) ** 0.8)):
            S.append((*spot(), m * G.uniform(lo, hi), G.uniform(-0.5, 0.5), what, G.random()))

    def draw(q, put):
        x, y, r, a, what, v = q
        hue = _along(RAINBOW, v)
        if what == "cloud":
            P = [(-0.95, 0.10, 0.42), (-0.45, -0.20, 0.58), (0.12, -0.34, 0.66), (0.62, -0.08, 0.50), (1.02, 0.14, 0.36), (0.1, 0.16, 0.52), (-0.4, 0.20, 0.46), (0.6, 0.20, 0.42)]
            for k, dx, dy, c in ((1.10, 0.05, 0.10, mix(hue, "#5A1EC8", 0.35)), (1.0, 0, 0, mix(hue, "#FFFFFF", 0.72)), (0.80, -0.05, -0.08, mix(hue, "#FFFFFF", 0.88)), (0.56, -0.09, -0.15, "#FFFFFF")):
                for u, w, s in P:
                    put([[(x + r * (u + dx + s * k * math.cos(TAU * i / 28)), y + r * (w + dy + s * k * math.sin(TAU * i / 28))) for i in range(28)]], c)
        elif what == "spark":
            put([spark(x, y, 1.5 * r)], mix(hue, "#FFFFFF", 0.5))
            put([spark(x, y, r)], "#FFFFFF")
        elif what == "bubble":
            disc = lambda k, dx=0.0, dy=0.0: [(x + r * (dx + k * math.cos(TAU * i / 30)), y + r * (dy + k * math.sin(TAU * i / 30))) for i in range(30)]
            under = lambda e: mix(_along(C, turn + far * y / H + e), "#FFFFFF", 0.25)
            put([disc(1.0)], mix(hue, "#FFFFFF", 0.55))
            put([disc(0.92)], under(0.10))
            put([disc(0.74, -0.05, -0.06)], under(0.0))
            put([disc(0.17, -0.42, -0.46)], "#FFFFFF")
            put([disc(0.08, 0.46, 0.44)], "#FFFFFF")
        else:
            f = (lambda k, dx=0.0, dy=0.0: star(x + dx * r, y + dy * r, k * r, a, 0.56)) if what == "star" else (lambda k, dx=0.0, dy=0.0: heart(x + dx * r, y + dy * r, k * r, a))
            put([f(1.20, 0.10, 0.16)], mix(hue, "#2A0A6A", 0.62))
            put([f(1.16)], "#FFFFFF")
            for i in range(6):                                                # glossy, as a sticker
                put([f(1.0 - 0.13 * i, -0.03 * i, -0.045 * i)], mix(mix(hue, "#B0148A", 0.18), "#FFFFFF", 0.13 * i))
            put([[(x + r * (-0.24 + 0.13 * math.cos(TAU * i / 12)), y + r * (-0.30 + 0.08 * math.sin(TAU * i / 12))) for i in range(12)]], "#FFFFFF")
    return Q._scatter(doc, S, W, H, draw, 0.0)


def heart(x, y, r, a=0.0):
    c, s, out = math.cos(a), math.sin(a), []
    for i in range(36):
        t = TAU * i / 36
        u, v = math.sin(t) ** 3, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 15.5
        out.append((x + r * (u * c - v * s), y + r * (u * s + v * c)))
    return out


def Q_path(R):
    from .japanart import _path
    return _path(R)
