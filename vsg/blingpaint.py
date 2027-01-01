"""More that bling letters can be made of: iron that still burns, paper money, tread plate, and black marble with gold in its veins."""
import math
import random

import numpy as np
import pyclipper as pc

from .core import Shape, mix
from .overprint import SC, _to_path

TAU = math.tau
HEAT = ["#060304", "#170605", "#4A0D05", "#A82206", "#F0560C", "#FF9A1C", "#FFD95A", "#FFF8D8", "#FFFFFF"]
COLD = {"sapphire": ["#030509", "#05101F", "#0A2C66", "#1250C0", "#2C8CFF", "#6CC4FF", "#BDEBFF", "#F2FCFF", "#FFFFFF"], "emerald": ["#030604", "#06170A", "#0C4A1A", "#179A2E", "#3CE04A", "#90FF5C", "#D6FFA0", "#FBFFE8", "#FFFFFF"],
        "purple": ["#050308", "#12061F", "#36105E", "#6E1EBE", "#A64CFF", "#D08CFF", "#EBC8FF", "#FBF2FF", "#FFFFFF"], "pink": ["#080306", "#200614", "#5E0C3A", "#BE1C78", "#FF4CA8", "#FF8CCA", "#FFC8E6", "#FFF2FA", "#FFFFFF"]}


def heat(L):
    return COLD.get(L.stone, HEAT)


def depth(U, k, x0, y0, nx, ny):
    """How far each place of a grid lies inside the letters U (0 outside), in page measures."""
    from .bling import _inside
    X, Y = np.meshgrid(x0 + np.arange(nx) * k, y0 + np.arange(ny) * k)
    P = np.column_stack([X.ravel(), Y.ravel()])
    E = []
    for r in U:
        for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / SC / (1.5 * k)))
            E += [((ax + (bx - ax) * i / n) / SC, (ay + (by - ay) * i / n) / SC) for i in range(n)]
    E, D = np.array(E, np.float32), np.zeros(len(P), np.float32)
    I = np.nonzero(_inside(P, U))[0]
    for i in range(0, len(I), 600):
        q = P[I[i:i + 600]].astype(np.float32)
        D[I[i:i + 600]] = np.sqrt(((q[:, None, 0] - E[None, :, 0]) ** 2 + (q[:, None, 1] - E[None, :, 1]) ** 2).min(1))
    return D.reshape(ny, nx)


def _grid(h, box, fine=46):
    x0, y0, x1, y1 = box
    k = h / fine if (x1 - x0) / h < 8 else h / (0.72 * fine)
    return k, int((x1 - x0) / k) + 3, int((y1 - y0) / k) + 3


def ember(doc, layer, rng, U, letters, L, h, box):
    """Iron out of the fire: charred black, its edges still white hot, and the glow eats its way in through cracks."""
    from .bling import Tones, _flakes, _inside, _noise, _sheet
    x0, y0, x1, y1 = box
    k, nx, ny = _grid(h, box)
    g, H = np.random.default_rng(rng.getrandbits(32)), heat(L)
    a, b, c = (_noise(g, ny, nx, q * h / k)[:ny, :nx] for q in (0.34, 0.13, 0.05))
    D = depth(U, k, x0, y0, nx, ny) / h
    edge = np.exp(-np.clip(D - 0.010, 0, 1) / (0.010 + 0.022 * np.clip(1.5 * a - 0.25, 0, 1) + 0.012 * b))
    crack = np.clip(1 - np.abs((0.6 * a + 0.4 * b) * 2 - 1) * 9, 0, 1) ** 1.5 * np.clip(2.2 * b - 0.55, 0, 1)
    low = np.linspace(0, 1, ny)[:, None]                                      # (it burns more below)
    F = np.clip(np.maximum(edge * (0.74 + 0.40 * c), 0.66 * crack) * (0.86 + 0.24 * low) + 0.07 * b + 0.05 * low, 0, 0.995)
    _sheet(doc, layer, F, k, x0, y0, H, U, 22)
    m = min(doc.width, doc.height)
    P = np.column_stack([g.uniform(x0, x1, 9000), g.uniform(y0, y1, 9000)])      # ash, and sparks in it
    P = P[_inside(P, U)]
    j, i = np.clip(((P[:, 1] - y0) / k).astype(int), 0, ny - 1), np.clip(((P[:, 0] - x0) / k).astype(int), 0, nx - 1)
    v, n = F[j, i], len(P)
    v = np.where(g.random(n) < 0.86, v * g.uniform(0.35, 1.15, n) + 0.05 * g.random(n), np.clip(v + g.uniform(0.15, 0.5, n), 0, 0.9) * (v > 0.12))
    T = Tones()
    s = 0.0011 * m * g.lognormal(0, 0.5, n)
    _flakes(T, H[:-1], P[:, 0], P[:, 1], v, s * 1.7, s, g.uniform(0, 3.1, n), g, 0.2)
    T.lay(doc, layer, U)
    return [(float(x), float(y), 0.02 * h) for x, y in P[(F[j, i] > 0.75)][:160]]


_BILL = {}


def _bill():
    """One side of a banknote nobody has printed: [(shade, rings)], 2.3 wide and 1 high, its middle at 0."""
    if _BILL:
        return _BILL["it"]
    from .bling import _glyphs
    rect = lambda a, b: [(-a, -b), (a, -b), (a, b), (-a, b)]
    oval = lambda a, b, n=40, x=0.0: [(x + a * math.cos(TAU * i / n), b * math.sin(TAU * i / n)) for i in range(n)]
    out = [(5, [rect(1.15, 0.5)]), (1, [rect(1.10, 0.45), rect(1.075, 0.425)[::-1]]), (2, [rect(1.055, 0.405), rect(1.045, 0.395)[::-1]])]
    fine = []                                                                 # engraved waves
    for i in range(13):
        y = -0.36 + 0.06 * i
        wave = [(x / 20, y + 0.018 * math.sin(x * 0.62 + i * 1.3)) for x in range(-20, 21)]
        fine.append(wave + [(x, q + 0.016) for x, q in wave[::-1]])
    out.append((4, fine))
    ros = []                                                                  # a rosette on each side
    for x in (-0.72, 0.72):
        for q in range(3):
            r = lambda t, e: 0.20 - 0.055 * q + 0.022 * math.cos(12 * t + q) + e
            ros += [[(x + r(TAU * i / 72, 0.008) * math.cos(TAU * i / 72), r(TAU * i / 72, 0.008) * math.sin(TAU * i / 72)) for i in range(72)], [(x + r(TAU * i / 72, -0.008) * math.cos(TAU * i / 72), r(TAU * i / 72, -0.008) * math.sin(TAU * i / 72)) for i in range(72)][::-1]]
    out += [(2, ros), (1, [oval(0.34, 0.375)]), (4, [oval(0.315, 0.35)]), (2, [oval(0.285, 0.32), oval(0.275, 0.31)[::-1]])]

    def text(s, x, y, tall):
        G, w = _glyphs(s, "abril", 0.01)
        return [[(x + (a - w / 2) * tall, y + (b - 0.5) * tall) for a, b in r] for g in G for r in g]
    out.append((0, text("$", 0, 0, 0.50)))
    out.append((1, text("50", -0.93, -0.30, 0.15) + text("50", 0.93, -0.30, 0.15) + text("50", -0.93, 0.30, 0.15) + text("50", 0.93, 0.30, 0.15)))
    _BILL["it"] = out
    return out


def cash(doc, layer, rng, U, letters, L, h, box):
    """Filled with banknotes, thrown in one over the other."""
    from .bling import _chamfer, _clip, _join
    x0, y0, x1, y1 = box
    C = ["#0A2A18", "#17492C", "#3A7550", "#6FA37A", "#A9C9A2", "#DCE8C6"]
    s = min(0.30 * h, 0.17 * min(doc.width, doc.height))                      # how high a note is
    P, step = [], 0.62 * s
    for j in range(int((y1 - y0) / step) + 2):
        for i in range(int((x1 - x0) / (2.2 * step)) + 2):
            P.append((x0 + (i + rng.uniform(-0.4, 0.4) + 0.5 * (j % 2)) * 2.2 * step, y0 + (j + rng.uniform(-0.3, 0.3)) * step, rng.choice([-0.5, 0.25, 0.1, 2.8, 0.7, -0.2]) + rng.gauss(0, 0.25), rng.uniform(0.72, 1.06)))
    rng.shuffle(P)
    for x, y, a, lit in P:
        c, q = math.cos(a) * s, math.sin(a) * s
        at = lambda r, dx=0.0, dy=0.0: [(int((x + dx + u * c - v * q) * SC), int((y + dy + u * q + v * c) * SC)) for u, v in r]
        body = at([(-1.17, -0.52), (1.17, -0.52), (1.17, 0.52), (-1.17, 0.52)], 0.05 * s, 0.07 * s)
        R = _clip([body], U, pc.CT_INTERSECTION)                              # its shadow on the others
        if not R:
            continue
        doc.add(layer, Shape(_to_path(R), fill="#0B2014", evenodd=True))
        for shade, rings in _bill():
            Q = pc.SimplifyPolygons([at(r) for r in rings], pc.PFT_EVENODD)
            Q = _clip(Q, U, pc.CT_INTERSECTION) if Q else Q
            if Q:
                doc.add(layer, Shape(_to_path(Q), fill=mix("#04120A", C[shade], min(1, lit)), evenodd=True))
    _chamfer(doc, layer, U, ["#06180E", "#123A22", "#2E6844", "#78AE80", "#D0E8BC", "#FAFFEC"], h, 0.022 * h)
    return [(x, y, 0.03 * h) for x, y, _a, lit in P if lit > 1.0]


def tread(doc, layer, rng, U, letters, L, h, box):
    """Tread plate, as on the bed of a truck: brushed metal with raised bars, set crosswise by turns."""
    from .bling import Tones, _chamfer, _steel, _tone
    _steel(doc, layer, rng, U, letters, L, h, box)
    x0, y0, x1, y1 = box
    s = 0.150 * h * max(0.6, min(1.5, L.gem))
    M = L.mt[:6] + ["#FFFFFF"]
    T = [Tones() for _ in range(4)]
    for j in range(int((y1 - y0) / s) + 3):
        for i in range(int((x1 - x0) / s) + 3):
            x, y, a = x0 + (i - 0.5) * s, y0 + (j - 0.5) * s, 0.785 if (i + j) % 2 else -0.785
            u, v = math.cos(a), math.sin(a)
            bar = lambda l, w, dx=0.0, dy=0.0: [(x + dx + l * math.cos(t) * abs(math.cos(t)) ** 0.15 * u - w * math.sin(t) * v, y + dy + l * math.cos(t) * abs(math.cos(t)) ** 0.15 * v + w * math.sin(t) * u) for t in (TAU * q / 22 for q in range(22))]
            k = 0.52 + 0.20 * math.sin(x / h * 2.1 + y / h * 3.0)
            T[0].put(M[0], bar(0.57 * s, 0.155 * s, 0.030 * s, 0.055 * s))
            T[1].put(_tone(M, k - 0.20), bar(0.55 * s, 0.135 * s))
            T[2].put(_tone(M, k + 0.10), bar(0.52 * s, 0.100 * s, -0.012 * s, -0.022 * s))
            T[3].put(_tone(M, min(0.99, k + 0.42)), bar(0.46 * s, 0.036 * s, -0.030 * s, -0.050 * s))
    for t in T:
        t.lay(doc, layer, U)
    _chamfer(doc, layer, U, L.mt, h, 0.024 * h)
    return [(x0 + q * (x1 - x0), y0 + 0.4 * (y1 - y0), 0.04 * h) for q in (0.2, 0.5, 0.8)]


def marble(doc, layer, rng, U, letters, L, h, box):
    """Dark marble, polished, with metal in its veins."""
    from .bling import Tones, _chamfer, _gloss, _noise, _sheet
    x0, y0, x1, y1 = box
    k, nx, ny = _grid(h, box, 58)
    g = np.random.default_rng(rng.getrandbits(32))
    dark = {"ruby": "#4A0A14", "sapphire": "#0C2456", "emerald": "#0A4028", "purple": "#34145C", "pink": "#5C1640"}.get(L.stone, "#2C2E34")
    a, b, c, d = (_noise(g, ny, nx, q * h / k)[:ny, :nx] for q in (0.60, 0.30, 0.12, 0.05))
    base = np.clip(0.55 * a + 0.30 * b + 0.15 * c - 0.06, 0, 0.99) ** 1.7
    _sheet(doc, layer, base, k, x0, y0, ["#050506", mix(dark, "#000000", 0.72), mix(dark, "#000000", 0.45), dark, mix(dark, "#FFFFFF", 0.20), mix(dark, "#FFFFFF", 0.42)], U, 12)
    s, M = rng.choice([-1, 1]), L.mt
    faint, wide, mid, top = Tones(), Tones(), Tones(), Tones()

    def vein(x, y, a, long, w, twig, T):
        """A crack that wanders, thin and thick by turns, and sends out twigs."""
        P, turn = [], 0.0
        for q in range(max(4, int(long / (0.035 * h)))):
            turn = 0.72 * turn + rng.gauss(0, 0.20)
            b_ = a + turn + (rng.gauss(0, 0.55) if rng.random() < 0.10 else 0)
            x, y = x + 0.035 * h * math.cos(b_), y + 0.035 * h * math.sin(b_)
            P.append((x, y, b_))
            if twig and rng.random() < 0.075:
                vein(x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), long * rng.uniform(0.15, 0.4), 0.5 * w, twig - 1, T)
        n = len(P)
        W = [w * (0.35 + 0.65 * math.sin(math.pi * min(1, (q + 0.6) / n)) ** 0.5) * rng.uniform(0.55, 1.45) for q in range(n)]
        W = [(W[max(0, q - 1)] + 2 * W[q] + W[min(n - 1, q + 1)]) / 4 for q in range(n)]
        for t, c, e, d_ in T:
            ring = [(u - math.sin(b_) * W[q] * e, v + math.cos(b_) * W[q] * e - d_ * W[q]) for q, (u, v, b_) in enumerate(P)]
            ring += [(u + math.sin(b_) * W[q] * e, v - math.cos(b_) * W[q] * e - d_ * W[q]) for q, (u, v, b_) in reversed(list(enumerate(P)))]
            for r in pc.SimplifyPolygon([(int(u * SC), int(v * SC)) for u, v in ring], pc.PFT_NONZERO):
                t.put(c, [(u / SC, v / SC) for u, v in r])
    grey = [(faint, mix(dark, "#FFFFFF", 0.34), 1.0, 0.0)]
    gold = [(wide, M[1], 1.35, -0.1), (mid, M[3], 0.95, 0.0), (top, M[5], 0.30, 0.25)]
    many = (x1 - x0) / h
    for _ in range(int(2.6 * many) + 2):
        vein(rng.uniform(x0 - 0.3 * h, x1), rng.uniform(y0, y1), s * rng.uniform(0.4, 1.0) + rng.choice([0, math.pi]), rng.uniform(0.6, 1.8) * h, 0.0035 * h, 1, grey)
    for _ in range(int(1.9 * many) + 2):
        vein(rng.uniform(x0 - 0.5 * h, x1), rng.choice([y0 - 0.05 * h, rng.uniform(y0, y1)]), (s * rng.uniform(0.55, 1.05)) % math.pi, rng.uniform(0.8, 2.0) * h, rng.choice([0.006, 0.008, 0.013]) * h, 2, gold)
    for t in (faint, wide, mid, top):
        t.lay(doc, layer, U)
    _gloss(doc, layer, letters, h, "#FFFFFF", 0.35)
    _chamfer(doc, layer, U, L.mt, h, 0.018 * h)
    return [(x0 + q * (x1 - x0), y0 + 0.3 * (y1 - y0), 0.03 * h) for q in (0.2, 0.5, 0.8)]


PAINTS = {"ember": ember, "cash": cash, "tread": tread, "marble": marble}
FACES = {"ember": "Burning iron", "cash": "Banknotes", "tread": "Tread plate", "marble": "Dark marble with metal veins"}


def told(stone, metal):
    return {"ember": "Burning Iron", "cash": f"Cash Money and {metal}", "tread": f"{metal} Tread Plate", "marble": f"Dark Marble and {metal}"}


def blaze(doc, rng, U, H, h, up=1.0):
    """Flames that lick up round the lettering U, and sparks over them."""
    from .bling import SOLID, Tones, _noise, bounds
    from .flames import area
    W_, H_ = doc.width, doc.height
    k = max(W_, H_) / 230
    nx, ny = int(W_ / k) + 9, int(H_ / k) + 9
    g = np.random.default_rng(rng.getrandbits(32))
    x0, y0 = -4 * k, -4 * k
    from .bling import _inside, off
    X, Y = np.meshgrid(x0 + np.arange(nx) * k, y0 + np.arange(ny) * k)
    M = _inside(np.column_stack([X.ravel(), Y.ravel()]), off(U, 0.03 * h)).reshape(ny, nx).astype(np.float32)
    n1, n2 = _noise(g, ny + 260, nx, 11), _noise(g, ny + 260, nx, 5)
    F = M.copy()
    many = int(max(24, min(120, 1.5 * up * h / k)))
    jj, ii = np.mgrid[0:ny, 0:nx]
    for i in range(many):                                                     # what burns rises, sways and cools
        q = np.roll(F, -1, 0)
        q[-1] = 0
        q = 0.50 * q + 0.25 * np.roll(q, 1, 1) + 0.25 * np.roll(q, -1, 1)
        q = 0.72 * q + 0.28 * np.take_along_axis(q, np.clip(ii + np.round((n1[i:i + ny] - 0.5) * 5).astype(int), 0, nx - 1), 1)
        cool = 0.835 + 0.165 * n2[i // 2:i // 2 + ny] + 0.13 * (n1[(i + 40):(i + 40) + ny] - 0.25)
        F = np.maximum(M, q * np.minimum(cool, 0.995))
    for _ in range(2):
        F = (4 * F + np.roll(F, 1, 0) + np.roll(F, -1, 0) + np.roll(F, 1, 1) + np.roll(F, -1, 1)) / 8
    F = np.clip(F, 0, 0.999)
    layer = "Glow" if SOLID.get() else "Wall"
    n = 60
    from .geoart11 import _steps
    cols = _steps(["#000000", *H[1:7]], n)
    from .bling import move
    for i in range(1, n):
        P = move(area(F, 0.05 + 0.93 * i / n, k), x0, y0)
        if P:
            doc.add(layer, Shape(_to_path(P), fill=cols[i], evenodd=True))
    a, b, c, d = [q / SC for q in bounds(U)]
    T, m = Tones(), min(W_, H_)
    for _ in range(210):                                                      # sparks
        x, y = rng.uniform(a - 0.1 * m, c + 0.1 * m), d - (d - b + 0.9 * h) * rng.random() ** 0.8
        r, t = m * rng.uniform(0.0008, 0.0030), rng.gauss(-math.pi / 2, 0.5)
        l = r * rng.uniform(1.0, 4.5)
        u, v = math.cos(t), math.sin(t)
        T.put(rng.choice(H[4:8]), [(x - u * l, y - v * l), (x - v * r * 0.5, y + u * r * 0.5), (x + u * l, y + v * l), (x + v * r * 0.5, y - u * r * 0.5)])
    T.lay(doc, layer)
