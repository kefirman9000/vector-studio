"""Japanese things for the bling lettering: signs that can be cast in metal and set with stones (a cherry blossom, a gate, a fan, a lucky cat, a daruma, a name seal, a wave), an oval
gold coin, three pages (waves of gold, cherry blossom at night, a street of signs), and a style: the word before a great gate."""
import functools
import math
import random

import numpy as np

from . import params
from .core import Path, Shape, circle, mix
from .overprint import SC

TAU = math.tau
SIGNS = {"sakura": "Cherry blossom", "torii": "Torii gate", "fan": "Folding fan", "cat": "Lucky cat", "daruma": "Daruma", "seal": "Name seal", "wave": "Great wave"}
TITLES = {"sakura": "Cherry Blossom", "torii": "Torii Gate", "fan": "Folding Fan", "cat": "Lucky Cat", "daruma": "Daruma Doll", "seal": "Japanese Seal", "wave": "Wave"}
WALLS = {"waves": "Japanese waves", "blossom": "Cherry blossom at night", "signs": "Street of Japanese signs"}
ON = {"waves": "on Japanese Waves", "blossom": "Among Cherry Blossoms at Night", "signs": "in a Japanese Street at Night"}
OBJECTS = ["koban", "koban", "s_sakura", "s_sakura", "s_cat", "s_fan", "s_daruma", "diamond", "diamond", "s_torii"]


# ---------------------------------------------------------------- signs, in the way of emblems._MAKE
def _sakura():
    from . import emblems as E
    P = []
    for i in range(5):
        a = -math.pi / 2 + TAU * i / 5
        q = []
        for j in range(40):                                                   # a petal with a notch in its lip
            t = TAU * j / 40
            u, v = 0.335 * math.sin(t) * (1 + 0.22 * math.cos(t)), 0.57 + 0.43 * math.cos(t)
            v -= 0.16 * math.exp(-(u / 0.085) ** 2) * (v > 0.57)
            q.append((v * math.cos(a) - u * math.sin(a), v * math.sin(a) + u * math.cos(a)))
        P.append(E._poly(q))
    flower = E._off(E._less(E._or(*P), *[E._bar(0.20 * math.cos(b), 0.20 * math.sin(b), 1.1 * math.cos(b), 1.1 * math.sin(b), 0.055) for b in (-math.pi / 2 + TAU * (i + 0.5) / 5 for i in range(5))]), 0.0)
    thread = [E._bar(0.16 * math.cos(b), 0.16 * math.sin(b), 0.46 * math.cos(b), 0.46 * math.sin(b), 0.040) for b in (-math.pi / 2 + TAU * i / 5 for i in range(5))]
    dots = [E._oval(0.48 * math.cos(b), 0.48 * math.sin(b), 0.060) for b in (-math.pi / 2 + TAU * i / 5 for i in range(5))]
    return E._less(flower, E._less(E._oval(0, 0, 0.16), E._oval(0, 0, 0.085)), *thread, *dots)


def _torii():
    from . import emblems as E
    top = [(-1.0, -0.80), (-0.5, -0.705), (0, -0.675), (0.5, -0.705), (1.0, -0.80), (0.93, -0.575), (0.5, -0.50), (0, -0.475), (-0.5, -0.50), (-0.93, -0.575)]
    leg = lambda s: E._poly([(s * 0.50, -0.52), (s * 0.66, -0.52), (s * 0.76, 0.80), (s * 0.58, 0.80)])
    foot = lambda s: E._poly([(s * 0.53, 0.70), (s * 0.81, 0.70), (s * 0.81, 0.84), (s * 0.53, 0.84)])
    return E._or(E._poly(_smooth(top, (4, 5, 9, 0))), leg(-1), leg(1), foot(-1), foot(1), E._poly([(-0.86, -0.27), (0.86, -0.27), (0.86, -0.115), (-0.86, -0.115)]), E._poly([(-0.10, -0.52), (0.10, -0.52), (0.10, -0.2), (-0.10, -0.2)]))


def _smooth(P, sharp=()):
    """A soft line through the points; at the sharp ones it turns at once."""
    n, out = len(P), []
    for i in range(n):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        p0 = p1 if i in sharp else p0
        p3 = p2 if (i + 1) % n in sharp else p3
        for t in (q / 8 for q in range(8)):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def _fan():
    from . import emblems as E
    a0, a1, n, y = math.radians(198), math.radians(342), 9, 0.62
    at = lambda r, a: (r * math.cos(a), y + r * math.sin(a))
    P = []
    for i in range(n):                                                        # the folds of its paper, every other one a little shorter
        p, q = a0 + (a1 - a0) * (i + 0.035) / n, a0 + (a1 - a0) * (i + 0.965) / n
        P.append(E._poly([at(0.52, p), *[at(1.20, p + (q - p) * k / 5) for k in range(6)], at(0.52, q)]))
    ribs = [E._bar(*at(0.0, a), *at(0.56, a), 0.045) for a in (a0 + (a1 - a0) * (i + 0.5) / n for i in range(n))]
    return E._less(E._or(*P, *ribs, E._oval(0, y, 0.115)), E._oval(0, y, 0.045), E._less(E._oval(0, -0.28, 0.215), []))


def _cat():
    """It beckons with one paw and holds a coin in the other."""
    from . import emblems as E
    head = E._or(E._oval(0, -0.38, 0.50, 0.42), E._soft(E._poly([(-0.47, -0.50), (-0.43, -0.98), (-0.10, -0.74)]), 0.03), E._soft(E._poly([(0.47, -0.50), (0.43, -0.98), (0.10, -0.74)]), 0.03))
    body = E._or(E._oval(0, 0.46, 0.50, 0.50), E._oval(-0.25, 0.86, 0.20, 0.11), E._oval(0.25, 0.86, 0.20, 0.11))
    arm = E._or(E._bar(0.40, 0.34, 0.66, -0.22, 0.22), E._oval(0.665, -0.34, 0.155, 0.17))
    eye = lambda s: E._less(E._oval(s * 0.20, -0.36, 0.115, 0.115), E._oval(s * 0.20, -0.305, 0.135, 0.115))      # (shut, for joy)
    face = [eye(-1), eye(1), E._oval(0, -0.25, 0.042, 0.030), E._bar(-0.005, -0.235, -0.075, -0.165, 0.030), E._bar(0.005, -0.235, 0.075, -0.165, 0.030)]
    face += [E._bar(s * 0.27, -0.235 + 0.06 * k, s * 0.42, -0.255 + 0.085 * k, 0.022) for s in (-1, 1) for k in (0, 1)]
    ears = [E._poly([(s * 0.385, -0.66), (s * 0.375, -0.84), (s * 0.245, -0.745)]) for s in (-1, 1)]
    band = E._less(E._oval(0, -0.10, 0.44, 0.24), E._oval(0, -0.17, 0.50, 0.24))
    bell = E._less(E._oval(0, 0.155, 0.095), E._bar(-0.055, 0.175, 0.055, 0.175, 0.022))
    coin = E._oval(-0.06, 0.52, 0.20, 0.27)
    P = E._less(E._or(head, body), E._off(arm, 0.035), *face, *ears, E._off(band, 0.016), E._off(coin, 0.035))
    return E._or(P, arm, E._less(coin, E._bar(-0.06, 0.38, -0.06, 0.66, 0.040), E._bar(-0.14, 0.45, 0.02, 0.45, 0.034), E._bar(-0.14, 0.59, 0.02, 0.59, 0.034)), bell)


def _daruma():
    from . import emblems as E
    body = E._soft(E._poly(_smooth([(0, -0.98), (0.56, -0.80), (0.84, -0.26), (0.88, 0.30), (0.62, 0.84), (0, 0.96), (-0.62, 0.84), (-0.88, 0.30), (-0.84, -0.26), (-0.56, -0.80)])), 0.01)
    face = E._poly(_smooth([(0, -0.62), (0.46, -0.66), (0.62, -0.22), (0.44, 0.14), (0, 0.20), (-0.44, 0.14), (-0.62, -0.22), (-0.46, -0.66)]))
    brow = lambda s: E._poly(_smooth([(s * 0.07, -0.36), (s * 0.22, -0.55), (s * 0.45, -0.56), (s * 0.55, -0.36), (s * 0.40, -0.44), (s * 0.24, -0.40)][::s]))
    eye = lambda s: E._less(E._oval(s * 0.245, -0.23, 0.135), E._oval(s * 0.245, -0.23, 0.050))
    lip = E._poly(_smooth([(-0.34, 0.02), (-0.14, -0.05), (0, -0.01), (0.14, -0.05), (0.34, 0.02), (0.16, 0.05), (0, 0.04), (-0.16, 0.05)]))
    rim = E._less(E._off(face, 0.060), E._off(face, 0.018))
    lines = [E._less(E._less(E._oval(s * 0.98, 0.62, 0.52 - 0.17 * k, 0.60 - 0.17 * k), E._oval(s * 0.98, 0.62, 0.465 - 0.17 * k, 0.545 - 0.17 * k)), []) for s in (-1, 1) for k in (0, 1)]
    luck = _kanji("福", 0.0, 0.62, 0.25)
    return E._or(E._less(body, rim, face, *lines, luck), brow(-1), brow(1), eye(-1), eye(1), lip)


def _kanji(c, x, y, h, face="jp_heavy"):
    """A letter in the measures of the emblems, h: half its height."""
    from . import bling, emblems as E
    G, _w = bling._glyphs(c, face, 0.0) if not params.get().bl_jp_font.startswith("jp_") else bling._glyphs(c, "arvo", 0.0)
    P = [r for g in G for r in g]
    X, Y = [a for r in P for a, _b in r], [b for r in P for _a, b in r]
    k, cx, cy = 2 * h / max(max(X) - min(X), max(Y) - min(Y)), (max(X) + min(X)) / 2, (max(Y) + min(Y)) / 2
    return [[(int((x + (a - cx) * k) * E.K), int((y + (b - cy) * k) * E.K)) for a, b in r] for r in P]


def _seal():
    from . import emblems as E
    box = lambda d, e: E._off(E._poly([(-d, -d), (d, -d), (d, d), (-d, d)]), e)
    return E._or(E._less(box(0.80, 0.14), box(0.72, 0.06)), _kanji("極", 0, 0, 0.60))


def _wave():
    from . import emblems as E
    P = []
    for cx, cy, r in ((-0.5, 0.28, 0.5), (0.5, 0.28, 0.5), (0.0, -0.10, 0.5), (-1.0, 0.66, 0.5), (0.0, 0.66, 0.5), (1.0, 0.66, 0.5)):      # one row before the other
        D = E._oval(cx, cy, r)
        P = E._less(P, E._off(D, 0.030)) if P else P
        P = E._or(P, *[E._less(E._oval(cx, cy, r * a), E._oval(cx, cy, r * b)) for a, b in ((1.0, 0.80), (0.66, 0.46))], E._oval(cx, cy, r * 0.30)) if P else \
            E._or(*[E._less(E._oval(cx, cy, r * a), E._oval(cx, cy, r * b)) for a, b in ((1.0, 0.80), (0.66, 0.46))], E._oval(cx, cy, r * 0.30))
    return E._and(P, E._oval(0, 0.16, 0.98, 0.76))


MAKE = {"sakura": _sakura, "torii": _torii, "fan": _fan, "cat": _cat, "daruma": _daruma, "seal": _seal, "wave": _wave}


@functools.lru_cache(maxsize=2)
def _stamp():
    """What is struck in the oval coin."""
    from . import emblems as E
    f = lambda P: [[(a / E.K, b / E.K) for a, b in q] for q in P]
    return f(_kanji("千", 0, -0.30, 0.17)), f(_kanji("両", 0, 0.12, 0.17))


def koban(P, x, y, r, t, own, C, turns, finish=None):
    """An old gold piece: oval, scored all over, with what it is worth struck in it: a thousand ryo."""
    from . import things as T
    way = T._sway(own, t, turns, 0.80)
    M = T.HOLO[own % 2] if finish == "holo" else T.STEEL if finish == "chrome" else T.GOLD
    egg = lambda q, n=48: [(0.60 * q * math.cos(TAU * i / n), 0.97 * q * math.sin(TAU * i / n)) for i in range(n)]
    lie = 2 * way[0] + own % 5
    art = [([egg(1.0)], M[4]), ([egg(0.965)], M[2]), ([egg(0.94)], mix(M[3], M[4], 0.25))]
    for i in range(3):                                                        # light that runs over it
        v = math.sin(lie + i * 0.9) * 0.62
        hi = [(x_, y_) for x_, y_ in ((0.56 * math.sqrt(max(0, 1 - ((v + e) / 0.91) ** 2)) * s, v + e) for s, L in ((1, (-0.10, -0.05, 0, 0.05, 0.10)), (-1, (0.10, 0.05, 0, -0.05, -0.10))) for e in L)]
        art.append(([hi], mix(M[3], M[5], 0.55 - 0.12 * i)))
    for j in range(13):                                                       # the strokes of the hammer
        v = -0.84 + 0.14 * j
        w = 0.52 * math.sqrt(max(0.0, 1 - (v / 0.94) ** 2))
        if w > 0.1:
            art.append(([[(-w, v), (w, v - 0.012), (w, v + 0.010), (-w, v + 0.022)]], mix(M[2], M[3], 0.55)))
    for q in _stamp():
        for d, c in ((0.018, M[1]), (0.0, M[5])):
            art.append(([[(a + d, b + d) for a, b in z] for z in q], c))
    for v in (-0.70, 0.52):
        art.append(([[(0.15 * math.cos(TAU * i / 20), v + 0.10 * math.sin(TAU * i / 20)) for i in range(20)], [(0.105 * math.cos(TAU * i / 20), v + 0.062 * math.sin(TAU * i / 20)) for i in range(20)][::-1]], M[1]))
    T._plate(P, x, y, r, way, [egg(1.0)], art, 0.045, M[1:])


# ---------------------------------------------------------------- pages, in the way of walls.lay
def lay(doc, rng, kind, W, H, L):
    return {"waves": _waves, "blossom": _blossom, "signs": _street}[kind](doc, rng, W, H, L)


def _waves(doc, rng, W, H, L):
    """Waves as on old cloth: round upon round, each row before the last, of polished metal or lacquer."""
    from . import walls as Q
    from .bling import METAL, Field, _noise, _steps
    g, G = np.random.default_rng(rng.getrandbits(32)), random.Random(rng.getrandbits(32))
    X, Y, back = Q._grid(W, H, 420)
    ny, nx = X.shape
    m = min(nx, ny)
    x, y = (X - nx / 2) / m, (Y - ny / 2) / m
    u, v = X / (nx - 1) * 2 - 1, Y / (ny - 1) * 2 - 1
    edge = 1 - 0.55 * np.clip(np.hypot(u, v) - 0.35, 0, 1) ** 1.4
    r = 0.105
    row0 = np.floor(y / (r / 2)).astype(int)
    top, d = np.full(x.shape, -999), np.ones(x.shape, np.float32)
    for k in range(0, 4):                                                     # the lowest row that reaches here lies before the others
        row = row0 + k
        cx = (np.round(x / (2 * r) - 0.5 * (row % 2)) + 0.5 * (row % 2)) * 2 * r
        q = np.hypot(x - cx, y - row * r / 2 - r / 2) / r
        on = (q < 1) & (row > top)
        top, d = np.where(on, row, top), np.where(on, q, d)
    ridge = 0.5 - 0.5 * np.cos(TAU * np.clip(d, 0, 1) * 4)                    # four rounds
    Z = ridge ** 0.8 * 0.55 + 0.45 * np.sqrt(np.clip(1 - d * d, 0, 1))
    n1, n2, n3, _r = Q._relief(Z * 0.028 * m, 1.0, x, y)
    lit, shine = np.clip(-0.52 * n1 - 0.62 * n2 + 0.58 * n3, 0, 1), np.clip(-0.35 * n1 - 0.55 * n2 + 0.75 * n3, 0, 1) ** 14
    worn = _noise(g, ny, nx, 14) - 0.5
    metal = L.metal if L.metal in Q.UNDER else "gold"
    C = L.mist or (Q.CLOTH[G.choice(["blue", "blue", "red", "black", "teal", "purple"])] if metal in ("gold", "rose") or G.random() < 0.6 else METAL["gold"])

    def flame(t):
        lamp = 0.62 + 0.38 * np.sin(2.3 * (x - 0.6 * y) - TAU * t + 0.6)
        return np.clip(0.05 + 0.50 * lit ** 1.5 * (0.55 + 0.6 * lamp) + 0.42 * shine * lamp + 0.05 * worn, 0.01, 1) * edge
    return Q.of_field(doc, Field(None, None, flame=flame), back, _steps([mix(C[0], "#000000", 0.3), *C[:6]], 40), 80)


def _blossom(doc, rng, W, H, L):
    """Branches full of blossom before the night, and petals on the wind."""
    from . import walls as Q
    G, m = random.Random(rng.getrandbits(32)), min(W, H)
    doc.field = None
    night = L.mist or G.choice([["#05020E", "#150A34", "#3A1560", "#8A3A86"], ["#020612", "#081A40", "#1E3A78", "#7A5AA0"], ["#0A0208", "#2A0820", "#64163E", "#C04A6E"]])
    doc.background = night[0]
    cx, cy, R = W * G.uniform(0.35, 0.65), H * G.uniform(0.30, 0.42), 0.34 * m
    sky = [(None, i / 27) for i in range(28)]
    things, twigs = [], []

    def grow(x, y, a, w, n):                                                  # a branch, and what comes from it
        pts = [(x, y, w)]
        for _ in range(G.randint(4, 7)):
            a += G.uniform(-0.38, 0.38)
            x, y = x + 0.075 * m * math.cos(a), y + 0.075 * m * math.sin(a)
            w *= 0.84
            if math.hypot((x / W - 0.5) / 0.46, (y / H - 0.5) / 0.46) < 0.62:  # (not across the word)
                break
            pts.append((x, y, w))
            if n and G.random() < 0.55:
                grow(x, y, a + G.choice([-1, 1]) * G.uniform(0.5, 1.0), w * 0.7, n - 1)
            for _k in range(G.randint(2, 4)):
                things.append((x + G.gauss(0, 0.035) * m, y + G.gauss(0, 0.035) * m, m * G.uniform(0.026, 0.050), G.uniform(0, TAU), "flower", G.uniform(-0.12, 0.12)))
        twigs.append(pts)
    for sx, sy, a in ((-0.03, 0.10, 0.35), (1.03, 0.16, math.pi - 0.4), (-0.03, 0.88, -0.30), (1.03, 0.82, math.pi + 0.35)):
        grow(sx * W, sy * H, a + G.uniform(-0.2, 0.2), 0.020 * m, 2)
    fly = [(G.uniform(0, W), G.uniform(0, H), m * G.uniform(0.008, 0.019), G.uniform(0, TAU), "petal", G.uniform(-0.2, 0.2)) for _ in range(round(70 * W * H / m / m))]
    C = ("#7A1E48", "#D85A92", "#FF9CC4", "#FFD2E4", "#FFF4F8")

    def draw(q, put):
        x, y, r, a, what, tone = q
        if what == "sky":
            put(x, y)
            return
        if what == "twig":
            A, B = [], []
            for (x0, y0, w0), (x1, y1, _w) in zip(r, r[1:] + [r[-1]]):
                d = math.hypot(x1 - x0, y1 - y0) or 1
                u, v = ((y1 - y0) / d, -(x1 - x0) / d) if d > 1 else (B and (0, 0) or (0, 1))
                A.append((x0 + u * w0 / 2, y0 + v * w0 / 2))
                B.append((x0 - u * w0 / 2, y0 - v * w0 / 2))
            put([A + B[::-1]], "#1C0C12")
            put([A + [(p * 0.55 + s * 0.45, q_ * 0.55 + t * 0.45) for (p, q_), (s, t) in zip(A, B)][::-1]], "#5A3038")
            return
        for i in range(5 if what == "flower" else 1):
            b = a + TAU * i / 5
            px, py = (x + 0.56 * r * math.sin(b), y - 0.56 * r * math.cos(b)) if what == "flower" else (x, y)
            f = Q._petal(px, py, r * (0.50 if what == "flower" else 1.0), b, 0.4 * tone, 16)
            put([f(1.0)], Q._pick5(C, 0.80 + tone - 0.10 * math.cos(b)))
            put([f(0.70, 0, 0.26)], Q._pick5(C, 0.60 + tone))
            put([f(0.38, 0, 0.55)], Q._pick5(C, 0.38 + tone))
        if what == "flower":
            for i in range(7):
                b = a + TAU * i / 7
                put([circle_(x + 0.30 * r * math.cos(b), y + 0.30 * r * math.sin(b), 0.050 * r)], "#FFE08A")
            put([circle_(x, y, 0.11 * r)], "#A83A5E")
    circle_ = lambda x, y, r: [(x + r * math.cos(TAU * i / 8), y + r * math.sin(TAU * i / 8)) for i in range(8)]
    full = [[(0, 0), (W, 0), (W, H), (0, H)]]
    for _n, t in sky:                                                         # the night, lighter low down; and a moon with its ring of light
        y0 = H * t
        doc.add("Wall", Shape(_path([[(0, y0), (W, y0), (W, H), (0, H)]]), fill=_mixed(night, 0.62 * t)))
    for i in range(18):
        t = i / 17
        doc.add("Wall", Shape(circle(cx, cy, R * (1.55 - 0.55 * t)), fill=mix(_mixed(night, 0.62 * cy / H), "#FFE9D0", 0.34 * t ** 1.8)))
    for q, c in ((1.0, "#FFE2C0"), (0.96, "#FFF1DC"), (0.80, "#FFF8EC")):
        doc.add("Wall", Shape(circle(cx - (1 - q) * 0.3 * R, cy - (1 - q) * 0.3 * R, R * q * 0.98), fill=c))
    near = lambda q: math.hypot((q[0] / W - 0.5) / 0.46, (q[1] / H - 0.5) / 0.46)      # (the middle stays open for the word, and the night is to be seen)
    G.shuffle(things)
    things = [q for q in things if near(q) > 0.8 or G.random() < 0.22][:round(240 * max(1.0, W * H / m / m) ** 0.7)]
    things.sort(key=lambda q: q[2])
    some = [(p[len(p) // 2][0], p[len(p) // 2][1], p, 0.0, "twig", 0.0) for p in twigs] + things + fly
    return Q._scatter(doc, some, W, H, draw, 0.25)


def _path(R):
    p = Path()
    for r in R:
        p.M(*r[0])
        for q in r[1:]:
            p.L(*q)
        p.Z()
    return p


def _mixed(C, v):
    v = max(0.0, min(0.999, v)) * (len(C) - 1)
    return mix(C[int(v)], C[int(v) + 1], v - int(v))


SHOPS = ("焼肉", "寿司", "酒場", "カラオケ", "ラーメン", "質屋", "宝石", "ゲーム", "居酒屋", "喫茶", "二十四時間", "ホテル", "金券", "占い", "サウナ", "薬", "銭湯", "レコード", "中華", "うどん", "天ぷら", "時計", "麻雀", "写真")


def _street(doc, rng, W, H, L):
    """A narrow street at night: signs down the houses on both sides, one behind the other, and their light on the wet ground."""
    from . import bling, walls as Q
    G, m = random.Random(rng.getrandbits(32)), min(W, H)
    doc.field, doc.background = None, "#04030C"
    hx, hy = W * 0.5, H * 0.56                                                # where it all runs to
    for i in range(30):
        t = i / 29
        doc.add("Wall", Shape(circle(hx, hy, 0.75 * max(W, H) * (1 - t) + 0.02 * m), fill=_mixed(["#04030C", "#120A34", "#3C1466", "#A02A80", "#FF9A7A"], 0.92 * t ** 1.5)))
    NEON = (("#FF2E63", "#FFD0DC"), ("#00D1FF", "#D8FAFF"), ("#FFD23C", "#FFF8D8"), ("#8A4BFF", "#E8DAFF"), ("#22E08A", "#DAFFEA"), ("#FF7A1A", "#FFE6CC"), ("#FFFFFF", "#FFFFFF"))
    shops, S = list(SHOPS), []
    G.shuffle(shops)
    k = 0
    wide = W / H
    for depth in (0.20, 0.27, 0.36, 0.48, 0.64, 0.86):                        # from far to near
        for side in (-1, 1):
            edge = hx + side * (0.10 * W + 0.47 * W * depth ** 1.05)
            S.append((edge, hy, depth, side, None, None))
            for j in range(3 if depth > 0.3 else 2):
                w = 0.115 * m * depth * G.uniform(0.85, 1.2)
                text = shops[k % len(shops)]
                k += 1
                S.append((edge - side * w * 0.72, hy - H * depth * (0.78 - 0.42 * j + G.uniform(-0.07, 0.07)), depth, side, text, (w, G.choice(NEON), G.random() < 0.5)))
    cut = {}

    def glyph(c):
        if c not in cut:
            P = [r for g in bling._glyphs(c, "montserrat_bold", 0.0)[0] for r in g]
            xs, ys = [a for r in P for a, _b in r], [b for r in P for _a, b in r]
            cut[c] = [[(a - (min(xs) + max(xs)) / 2, b - (min(ys) + max(ys)) / 2) for a, b in r] for r in P]
        return cut[c]

    def draw(q, put):
        x, y, depth, side, text, more = q
        far = lambda c: mix("#2A1150", c, 0.30 + 0.70 * depth)
        if text is None:                                                      # a house: its wall, and lit windows
            out = W * 1.1 if side > 0 else -0.1 * W
            put([[(x, y - 1.3 * H * depth - 0.1 * H), (out, y - 2.2 * H * depth - 0.3 * H), (out, y + 0.9 * H), (x, y + 0.52 * H * depth)]], far("#0B0718"))
            g = random.Random(f"{x:.0f}")
            for i in range(14):
                v = y - H * depth * g.uniform(0.05, 1.3)
                s = 0.020 * m * depth
                u = x + side * s * g.choice([1.5, 3.4, 5.3])
                put([[(u - s * 0.7, v - s), (u + s * 0.7, v - s), (u + s * 0.7, v + s), (u - s * 0.7, v + s)]], far(g.choice(["#FFD88A", "#3A2A5A", "#3A2A5A", "#7AC8FF"])))
            return
        w, (c, pale), filled = more
        n = len(text)
        h = w * (n * 0.98 + 0.30)
        box = lambda d: [(x - w / 2 - d, y - d), (x + w / 2 + d, y - d), (x + w / 2 + d, y + h + d), (x - w / 2 - d, y + h + d)]
        for i in range(5):
            put([_rounded(box(w * (0.34 - 0.07 * i)), 0.3 * w)], mix(far("#0B0718"), c, 0.10 + 0.07 * i))
        put([box(w * 0.05)], far("#05040A"))
        put([box(0.0)], far(c if filled else "#120C20"))
        put([box(-0.02 * w), box(-0.06 * w)[::-1]], far(pale))
        for i, z in enumerate(text):
            if z == "ー":
                R = [[(x - 0.055 * w, y + w * (0.98 * i + 0.32)), (x + 0.055 * w, y + w * (0.98 * i + 0.32)), (x + 0.055 * w, y + w * (0.98 * i + 0.96)), (x - 0.055 * w, y + w * (0.98 * i + 0.96))]]
            else:
                R = [[(x + 0.80 * w * a, y + w * (0.98 * i + 0.64) + 0.80 * w * b) for a, b in r] for r in glyph(z)]
            put(R, far("#FFFFFF" if filled and c != "#FFFFFF" else "#1A0A14" if filled else c))
            if not filled and depth > 0.4:
                put([[(p + 0.0, q_) for p, q_ in r] for r in R], far(mix(c, pale, 0.55)))
        g = random.Random(f"{x:.0f}{y:.0f}")                                  # its light on the ground
        for i in range(5):
            v = hy + H * depth * (0.40 + 0.11 * i) + g.uniform(0, 0.02) * H
            a = w * (0.75 - 0.10 * i)
            put([[(x - a, v), (x - a * 0.3, v - 0.006 * H * depth), (x + a, v), (x + a * 0.3, v + 0.007 * H * depth)]], mix("#0A0618", c, 0.50 - 0.07 * i))
    return Q._scatter(doc, S, W, H, draw, 0.12)


def _rounded(B, r):
    (x0, y0), _b, (x1, y1), _d = B
    out = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        out += [(cx + r * math.cos(math.radians(a + 15 * i)), cy + r * math.sin(math.radians(a + 15 * i))) for i in range(7)]
    return out


# ---------------------------------------------------------------- the style
def bling_torii(rng, W, H, pal=None):
    """A great gate of lacquer and gold before the sun, and the word in front of it."""
    import copy
    from . import bling as B, emblems, japanese
    L = B._look(rng, ["diamonds", "diamonds", "iced", "leaf", "princess", "halves", "chrome"], ["gold"] * 6 + ["silver", "rose"], ["arvo", "montserrat_bold", "blackletter", "abril", "bebas"], ["straight", "straight", "bridge", "bulge"],
                ["down", "down", "deep"], ["waves", "waves", "blossom", "blossom", "signs", "silk", "night", "smoke"], ["diamond"] * 8 + ["ruby", "canary"])
    lines, typed = B._lines(rng, 2)
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    m, k, own = min(W, H), min(1.1, 0.5 + 0.5 * B.size()), B._own(rng)
    cx, R = W / 2, 0.455 * m * k
    gy = 0.465 * H
    M = copy.copy(L)
    M.face, M.open = "polished", True
    M.stone, M.st, M.rim, M.spark, M.lean, M.bend = "ruby", B.STONE["ruby"], 0.030, 0.4 * L.spark, tuple(0.55 * q for q in L.lean), "straight"
    layer = "Disc" if B.SOLID.get() else "Logo"
    sun = [(int((cx + 0.60 * R * math.cos(TAU * i / 160)) * SC), int((gy - 0.10 * R + 0.60 * R * math.sin(TAU * i / 160)) * SC)) for i in range(160)]
    N = copy.copy(M)
    N.face, N.stone, N.st = "fine", "ruby", B.STONE["ruby"]                   # a red sun
    if not B.SOLID.get():                                                     # (in a video the gate alone is a body: nothing flickers behind it)
        B._word(doc, rng, [[sun]], N, 0.30 * m, W, H, layer, plate=True)
    B._word(doc, rng, emblems.letter("torii", cx, gy, R), M, 0.30 * m, W, H, layer, plate=True)
    jp = japanese.has(lines[0])
    w = min(0.92 * W, 1.02 * m * k)
    box = (cx - w / 2, gy + 0.10 * R, cx + w / 2, gy + 1.02 * R)
    for letters, h in B._stack(rng, lines[0], L, box, lines if len(lines) > 1 else None):
        B._word(doc, rng, letters, L, h, W, H)
    B._light(doc, glow)
    B._orbs(doc, rng, W, H)
    B._sparkle(doc, L)
    B._rain(doc, rng, W, H)
    return B._tell("bling_torii", L, "Custom Logo" if own else " ".join(lines), "Letters Before a Japanese Torii Gate", W, H, doc, ["torii", "japan", "japanese", "temple gate"])


STYLES = {"bling_torii": "The word before a great Japanese gate"}
GENERATORS = {"bling_torii": bling_torii}
