"""Liquid figures (own designs): mirrored, flowing colour in many finishes.
  liquid_grid  - a grid of tiles, arches, pills, blobs, flowers or discs, a different figure in each
  liquid_page  - one flowing figure over the whole page
  liquid_silk  - glossy folds of liquid silk
  liquid_lava  - a mirrored lava lamp: the wax rises and sinks, bands of colour ripple round it
The finishes: flat bands, candy, liquid chrome, foil, smooth gradient, dots, printed inks, neon lines."""
import math

import numpy as np

from . import anim, params
from .core import Doc, luminance, mix
from .geoart import AND, _out, _put
from .geoart67 import LOOPS, _loop, _mixed, _turn
from .geoart68 import INKS3, LIGHTS, _page
from .geoart69 import BLOTS, FOILS, _areas, _blur, _dots, _puff, _ramp, _rgb
from .overprint import SC, _clip, _polys
from .wax import lamp

TAU = math.tau
INKS = BLOTS + [("Lagoon", "#04222A", ["#0A5A6A", "#12A0A0", "#7AE8C8", "#F6FFE8", "#FFB04A"]), ("Sorbet", "#FFF1E0", ["#FF8A7A", "#FFC27A", "#FF5F9A", "#8A5BD8", "#FFE9B0"]), ("Cobalt", "#EEF2FF", ["#1F3BFF", "#0A1050", "#FF6A3C", "#FFD8C0", "#7A9CFF"]),
                ("Magma", "#120304", ["#7A0A12", "#E0281E", "#FF8A1E", "#FFE04A", "#FFF8D8"]), ("Grape", "#160A2A", ["#4A1F9A", "#9A4DFF", "#FF7AD8", "#FFE0F4", "#28D8D0"]), ("Olive", "#F4EFD8", ["#6A7A2A", "#C8B43C", "#E8743C", "#8A2A3A", "#2A3A2A"]), ("Mono", "#0A0A0C", ["#F6F2E8", "#0A0A0C"]), ("Cream", "#F6EDE0", ["#14100E", "#F6EDE0"])]
PINKS = [("Pink", "#FFE3EC", ["#FF5FA8", "#C81F5A", "#FFFFFF", "#FF8A9A", "#8A0F3A"]), ("Red", "#2A0410", ["#C4163A", "#FF4A6A", "#FFC2D0", "#FFF4F0", "#FF8AB4"]), ("Candy", "#FFF4F0", ["#FF2A5A", "#FFB0C8", "#FF7A4A", "#FFE0A8", "#C81F9A"]), ("Rose", "#1A0612", ["#7A0F3A", "#E83A7A", "#FF9AC0", "#FFE8D8", "#D8A03C"])]
GREENS = [("Clover", "#04200F", ["#0F7A3A", "#3CC85A", "#C8F08A", "#FFF8D8", "#E8B43C"]), ("Lucky", "#EFFAE0", ["#1FA64A", "#0A4A2A", "#8AE07A", "#FFD24A", "#FFFFFF"]), ("Emerald", "#02140C", ["#0A5A3A", "#19B878", "#A8F4D0", "#FFFFFF", "#D8B04A"])]
FINISH = {"flat": "Flat Bands", "candy": "Glossy Candy", "chrome": "Liquid Chrome", "foil": "Puffed Foil", "smooth": "Smooth Gradient", "dots": "Dithered Dots", "inks": "Overprinted Ink", "neon": "Neon Lines"}
# chrome in several baths
BATHS = [FOILS[0], FOILS[2], FOILS[2], FOILS[3], ("Oil", ["#0A0418", "#3A1A8A", "#1F8AB0", "#5AE0A0", "#FFE89A", "#FFFFFF"]), ("Sunset", ["#14041E", "#6A0F5A", "#E0285A", "#FF9A3C", "#FFE8A8", "#FFFFFF"]), ("Ice", ["#04102A", "#14408A", "#3C9AD8", "#A8E4F4", "#F0FCFF", "#FFFFFF"]), ("Acid", ["#06140A", "#0F5A2A", "#4AC83C", "#D8F45A", "#FBFFD8", "#FFFFFF"]),
         ("Violet", ["#0E0424", "#40148A", "#8A4AF0", "#D8A0FF", "#FBE8FF", "#FFFFFF"])]


# silk in many dyes: the last ones change their colour from fold to fold
SILKS = [("Silver", ["#0E1018", "#343A48", "#7C8494", "#B4BCC8", "#E4E8EE", "#FFFFFF"]), ("Violet", ["#14043A", "#3A128A", "#7A3AE8", "#A878FF", "#E0C4FF", "#FFF4FF"]), ("Champagne", ["#2A1A10", "#7A5A40", "#C4A07A", "#E8CCA8", "#FBEEDC", "#FFFFFF"]), ("Rose", ["#2E0818", "#8A2A50", "#D8688E", "#F4A4BC", "#FFDCE6", "#FFFFFF"]),
         ("Midnight", ["#02040E", "#0C1640", "#1E3A8A", "#4A74D0", "#A8C8FA", "#F4FAFF"]), ("Emerald", ["#02140E", "#064A34", "#128A62", "#4AC898", "#B4F4D8", "#F8FFFC"]), ("Ruby", ["#1C0206", "#6A0818", "#C01830", "#EE5462", "#FFB4B4", "#FFF6F2"]), ("Gold", ["#241002", "#6E4008", "#B87C1C", "#E4B450", "#FCE8AC", "#FFFFF4"]),
         ("Black", ["#000000", "#08080C", "#1A1A22", "#3C3C4A", "#8A8A9C", "#F0F0F8"]), ("Pearl", ["#6E6A78", "#A8A2B0", "#D0CAD4", "#E8E4EA", "#F8F6F8", "#FFFFFF"]), ("Aqua", ["#02202A", "#0A5A6E", "#1E9CB0", "#6CD4DC", "#C8F6F4", "#FFFFFF"]), ("Copper", ["#200A04", "#6A2A14", "#B8562E", "#E48C5C", "#FCD0AE", "#FFF8F0"]),
         ("Sunset Shot", ["#2A0A4A", "#8A1A7A", "#E83A6A", "#FF8A4A", "#FFD08A", "#FFF8E8"]), ("Peacock Shot", ["#0A0A3A", "#14408A", "#0E8A9A", "#3CC88A", "#C4F08A", "#FFFFF0"]), ("Orchid Shot", ["#0C1450", "#4A2AB8", "#B03CD8", "#FF7AC0", "#FFC8D0", "#FFFFFF"]), ("Pearl Rainbow", ["#4A3A8A", "#8A7AE0", "#8AC8F0", "#C8F0E0", "#FFE8D0", "#FFFFFF"]),
         ("Ember Shot", ["#12020A", "#5A0A2A", "#C42A1E", "#FF8A1E", "#FFE07A", "#FFFFF0"]), ("Lilac Mint", ["#2A2A5A", "#6A6AC0", "#B0A0F0", "#B8E8E0", "#E8FFF0", "#FFFFFF"])]


# ---------------------------------------------------------------- the liquid: heights over a plane
def _fold(how, X, Y):
    """The plane, mirrored. How: none two four five eight ten tiles."""
    s = lambda a: np.sqrt(a * a + 0.0012)                                     # soft where the halves meet
    if how == "none":
        return X, Y
    if how == "two":
        return s(X), Y
    if how == "four":
        return s(X), s(Y)
    if how == "tiles":
        k = 0.5
        return s((X + k / 2) % k - k / 2), s((Y + k / 2) % k - k / 2)
    n = {"five": 5, "eight": 8, "ten": 10}[how]
    r, a = np.hypot(X, Y), np.arctan2(-X, Y)
    b = np.abs((a + math.pi / n) % (TAU / n) - math.pi / n)
    return s(r * np.cos(b)), s(r * np.sin(b))


def _flow(rng, fine=1.0, n=7):
    """The numbers of a flowing figure."""
    v, ch = rng.uniform, rng.choice
    return [(v(6, 15) * fine * ch([-1, 1]), v(6, 15) * fine * ch([-1, 1]), v(0, TAU), ch([-1, 1]) * ch([0, 0, 1])) for _ in range(n)]


def _stir(rng, w, h, n, hard=1.0):
    """The numbers of a few whirls that pull the liquid round, somewhere on a page w by h."""
    v = rng.uniform
    return [(v(-0.5, 0.5) * w, v(-0.5, 0.5) * h, v(0.20, 0.42), v(1.1, 2.6) * hard * rng.choice([-1, 1]), v(0, TAU)) for _ in range(n)]


def _whirl(Q, X, Y, t):
    """The plane, stirred: every whirl turns what lies near it, back and forth in one loop, and wanders a little."""
    for cx, cy, r, turn, p in Q:
        cx, cy = cx + 0.05 * math.sin(t + p), cy + 0.05 * math.cos(t + p)
        x, y = X - cx, Y - cy
        a = turn * (0.72 + 0.28 * math.sin(t + p)) * np.exp(-(x * x + y * y) / (r * r))
        c, s = np.cos(a), np.sin(a)
        X, Y = cx + x * c - y * s, cy + x * s + y * c
    return X, Y


def _wash(S, U, V, t):
    """Its heights (about -2 .. 2) at the time t (once round = one loop)."""
    F = np.zeros_like(U)
    for fx, fy, p, w in S:
        F += np.sin(U * fx + V * fy + p + w * t + (0.0 if w else 0.75 * math.sin(t + p * 3)) + 0.9 * np.sin(U * fy * 0.6 - V * fx * 0.6 + p * 1.7 + 0.6 * math.sin(t + p)))
    return F / len(S) * 1.6 / 0.42


# ---------------------------------------------------------------- the finishes
def _light(F, steep, a, swing=5.2):
    """Liquid metal: what a room looks like in the slopes of F."""
    gy, gx = np.gradient(F)
    gx, gy = gx * steep, gy * steep
    n = np.sqrt(gx * gx + gy * gy + 1)
    nx, ny, nz = -gx / n, -gy / n, 1 / n
    ca, sa = math.cos(a), math.sin(a)
    up, across = -(ny * ca - nx * sa), nx * ca + ny * sa
    s = np.clip(0.40 * up + 0.92 * nz, 0, 1)
    t = 0.46 + 0.20 * up + 0.34 * np.sin(up * swing + across * 2.2 + 0.7) * (0.30 + 0.70 * (1 - nz) ** 0.5)
    return t + 0.46 * s ** 40 - 0.34 * np.exp(-((up + 0.30) / 0.12) ** 2) + 0.12 * np.sin(across * 4.0) - 0.20 * (1 - nz) ** 4


def _sheen(F, steep, a, swing=5.2):
    """_light, worked out on a net of three times the fineness and drawn together again: thin gleams stay whole lines."""
    k = 3
    G = np.repeat(np.repeat(F, k, 0), k, 1)
    for ax in (0, 1):                                                         # running means turn the steps into slopes, then into curves
        for _ in range(3):
            G = (np.roll(G, 1, ax) + G + np.roll(G, -1, ax)) / 3
    T = _light(G, steep * k, a, swing)
    T = np.clip(T, -0.1, 1.15)
    return T.reshape(F.shape[0], k, F.shape[1], k).mean((1, 3))


class Finish:
    """One finish with its colours, for as many figures as wanted."""

    def __init__(self, rng, look, colours=None, page=None):
        ch, v = rng.choice, rng.uniform
        self.look = look
        want = params.get().background
        self.a = v(-0.5, 0.5) + 0.6 * math.sin(TAU * _turn(12))
        P = colours or INKS
        if look == "candy":
            P = [q for q in P if len(q[2]) > 2]
        P = [q for q in P if (luminance(q[1]) < 0.05 if want == "dark" else luminance(q[1]) > 0.5 if want in ("white", "light") else True)] or P
        self.nm, self.bg, self.C = ch(P)
        if want == "white":
            self.bg = "#FFFFFF"
        self.pinned = colours
        if look in ("chrome", "foil"):
            self.nm, self.ramp = ch(BATHS if colours is None else [FOILS[0], FOILS[3], FOILS[4], FOILS[7]] if colours is PINKS else [FOILS[0], FOILS[6]])
        if look in ("smooth", "dots", "neon"):
            self.nm, self.loop = ch(LOOPS) if colours is None else (self.nm, self.C)
            self.turn = v(0.16, 0.30)
        if look == "neon":
            self.bg = ch(["#05050C", "#0A0416", "#02100E", "#120308"])
        if look == "inks":
            dark = colours is None and (want == "dark" or (want == "palette" and rng.random() < 0.4))
            self.nm, self.mode = "CMYK" if not dark else "RGB", "screen" if dark else "multiply"
            self.bg, self.inks = ("#050508", LIGHTS[0]) if dark else ("#FFFFFF" if want == "white" else "#F8F2E6", INKS3)
            if colours is not None and not dark:
                self.nm, self.inks = "Two Tone", ["#FF8AB4", "#FF2A4A", "#FFD84A"] if colours is PINKS else ["#8AE07A", "#0FA05A", "#FFD84A"]
            self.plates = [[], [], []]
        self.seed = v(0, 1)
        self.first = 0

    def another(self, i):
        """Other colours of the same kind for the next figure."""
        P = [q for q in (self.pinned or INKS) if len(q[2]) > 2]
        self.nm2, _b, self.C = P[(i * 5 + int(self.seed * 97)) % len(P)]
        self.first = i % len(self.C)
        if self.look in ("chrome", "foil"):
            B = BATHS[2:] + BATHS[:1] if self.pinned is None else [FOILS[0], FOILS[4], FOILS[7], FOILS[3]] if self.pinned is PINKS else [FOILS[0], FOILS[6], FOILS[2]]
            self.ramp = B[(i * 2 + int(self.seed * 97)) % len(B)][1]
        if self.look in ("smooth", "dots", "neon"):
            L = LOOPS if self.pinned is None else self.pinned
            self.loop = L[(i * 3 + int(self.seed * 97)) % len(L)][-1]

    def image(self, F):
        """The finish as a picture (only "dots")."""
        f = F * self.turn + self.seed + 0.5
        n = len(self.loop)
        K = np.stack([_rgb(c) for c in self.loop])
        q = (f % 1.0) * n
        i = q.astype(int) % n
        t = (q - np.floor(q))
        t = (t * t * (3 - 2 * t))[..., None]
        I = K[i] * (1 - t) + K[(i + 1) % n] * t
        T = _light(F, 9.0, self.a, 3.4)[..., None]
        I = I * (0.62 + 0.62 * np.clip(T, 0, 1))
        k = np.clip((T - 0.74) * 1.6, 0, 0.8)
        return np.clip(I * (1 - k) + k, 0, 1)

    def lay(self, doc, F, step, x0, y0, area, m, low=-0.8, high=1.5, u=1.0):
        """Paint the heights F (one place every step, from x0, y0) inside area. u: how large the figure is, 1 = the page."""
        look, C = self.look, self.C
        doc.fine = anim.t() is not None and look not in ("flat", "inks")
        n = len(C)
        cut = lambda R: _clip(R, area, AND) if R else []
        at = lambda A, f: [r for r in _areas(A, float(f), step, x0, y0) if len(r) > 5]
        if look in ("flat", "candy"):
            rounds = max(1, round(10 / n))
            lv = np.linspace(low, high, n * rounds)
            if look == "flat":
                _put(doc, "Liquid", area, C[(self.first - 1) % n])
                for i, f in enumerate(lv):
                    _put(doc, "Liquid", cut(at(F, f)), C[(i + self.first) % n])
                return
            # every band a cushion of its own, held down where two meet
            lv = np.linspace(low, high, 7)
            self._cushions(doc, F, step, lv, area, at, cut, [[mix(c, "#0A0418", 0.80), mix(c, "#1A0A2A", 0.42), c, mix(c, "#FFFFFF", 0.22), mix(c, "#FFFFFF", 0.72), "#FFFFFF"] for c in (C[(i + self.first) % n] for i in range(8))], False, u)
        elif look == "foil":
            lv = np.linspace(low, high, 6)
            self._cushions(doc, F, step, lv, area, at, cut, [self.ramp], True, u)
        elif look == "chrome":
            T = _blur(_sheen(_blur(F, 3), 0.19 * m / step * u, self.a), 2)
            _put(doc, "Liquid", area, _ramp(self.ramp, 0.02))
            N = 58 if u == 0.40 else int(max(26, min(58, 90 * u)))
            N = N if anim.t() is None else max(24, N * 3 // 4)
            fine = _shades(T, lambda q: _ramp(self.ramp, q), step * 3840 / max(doc.width, doc.height), 0.012, 0.995, 220 if anim.t() is None else 190) if u >= 0.9 else [(q / N, _ramp(self.ramp, (q + 0.5) / N)) for q in range(1, N)]
            for f, c in fine:
                R = cut(at(T, f))
                if R:
                    _put(doc, "Liquid", R, c)
        elif look == "smooth":
            N = int(max(44, min(110, 150 * u)))
            N = N if anim.t() is None else N * 2 // 3
            a, b = float(F.min()), float(F.max())
            col = lambda f: _loop(self.loop, f * self.turn + self.seed)
            _put(doc, "Liquid", area, col(a))
            fine = _shades(F, col, step * 3840 / max(doc.width, doc.height), a, b, 300 if anim.t() is None else 240) if u >= 0.9 else [(a + (b - a) * q / N, col(a + (b - a) * (q + 0.5) / N)) for q in range(1, N)]
            for f, c in fine:
                _put(doc, "Liquid", cut(at(F, f)), c)
        elif look == "neon":
            _put(doc, "Liquid", area, self.bg)
            gy, gx = np.gradient(F)
            slope = np.sqrt(gx * gx + gy * gy) / step + 0.35 / m
            lv = np.linspace(low, high, 9 if u > 0.6 else 5)
            for k in range(7):                                                # the glow wide and dim, the line thin and bright
                g = k / 6
                w = m * max(0.6, u) * (0.024 * (1 - g) ** 1.7 + 0.0034)
                for i, f in enumerate(lv):
                    c = _loop(self.loop, self.seed + i * 0.11)
                    c = mix(c, "#FFFFFF", max(0.0, 0.40 - luminance(c)) * 0.8)
                    c = mix(self.bg, c, 0.12 + 0.88 * g ** 1.6) if k < 6 else mix(c, "#FFFFFF", 0.5)
                    _put(doc, "Liquid", cut(at(w - np.abs(F - f) / slope, 0.0)), c)
        elif look == "inks":
            for k in range(3):                                                # three printings of the same figure, each a little further on
                G = np.sin((F + (k - 1) * 0.34) * 2.7 + self.seed * 6)
                self.plates[k] += cut(at(G, 0.05))

    def _cushions(self, doc, F, step, lv, area, at, cut, ramps, shiny, u):
        gy, gx = np.gradient(F)
        slope = np.sqrt(gx * gx + gy * gy) + 1e-4
        D = np.min([np.abs(F - f) / slope for f in lv], 0)                    # how far to the next seam, in squares of the net
        U = np.sqrt(_puff(np.clip((D - 0.25) / 2.4, 0, 1)) + 0.05)
        from .geoart69 import _tone
        T = _blur(_tone(_blur(U, 3 if shiny else 1), 2.1 if shiny else 1.3, shiny, 0.9, self.a), 2 if shiny else 1)
        if not shiny:
            T = T * 0.86 + 0.06
        N = int(max(18, min(40, 50 * u))) if shiny else int(max(16, min(36, 36 * u)))
        Q = [(q, at(T, q / N)) for q in range(1, N)]
        for i in range(len(lv) + 1 if len(ramps) > 1 else 1):
            R = area if i == 0 else cut(at(F, lv[i - 1]))
            if not R:
                break
            C = ramps[i % len(ramps)]
            _put(doc, "Liquid", R, _ramp(C, 0.02))
            for q, Z in Q:
                Z = _clip(Z, R, AND) if Z else []
                if Z:
                    _put(doc, "Liquid", Z, _ramp(C, (q + 0.5) / N))

    def end(self, doc, W, H):
        if self.look == "inks":
            from .overprint import _union
            _mixed(doc, W, H, [_union(p) for p in self.plates], self.inks, self.bg, self.mode)


def _finish(rng, looks):
    """The finish asked for, else one of these."""
    want = getattr(params.get(), "finish", "auto")
    got = rng.choice(looks)
    return want if want in FINISH else got


RIM = 6                                                                      # places beyond the page, so that its edge looks like the rest


def _shades(T, col, wide, lo=0.0, hi=1.0, most=300):
    """[(level, colour)] for shading the heights T so finely that no band can be told from the next: one step for every colour a
    screen can show, fewer where the slope is so steep that they would be thinner than a pixel. col(f) = the colour at f;
    wide: how many pixels of a 4K picture one square of the net takes."""
    n = 2400
    f = np.linspace(lo, hi, n + 1)
    C = np.array([_rgb(col(q)) for q in f]) * 255.0
    far = np.abs(np.diff(C, axis=0)).max(1)                                   # how much the colour changes from one to the next
    gy, gx = np.gradient(T)
    slope = np.hypot(gx, gy).ravel() / wide
    bins = 60
    at = np.clip(((T.ravel() - lo) / (hi - lo) * bins).astype(int), 0, bins - 1)
    calm = np.array([np.percentile(slope[at == q], 8) if (at == q).sum() > 12 else 1.0 for q in range(bins)])
    step = (hi - lo) / n
    for unit in (1.0, 1.25, 1.6, 2.0, 2.6, 3.4):
        out, seen, run, last = [], 0.0, 0.0, 0
        for q in range(n):
            seen, run = seen + far[q], run + step
            if seen >= unit * 0.98 and (run / (calm[q * bins // n] + 1e-9) > 1.6 or seen >= 5):
                if out:
                    out[-1] = (out[-1][0], col((f[last] + f[q + 1]) / 2))
                out.append((float(f[q + 1]), None))
                seen, run, last = 0.0, 0.0, q + 1
        if len(out) <= most:
            break
    if out:
        out[-1] = (out[-1][0], col((f[last] + hi) / 2))
    return out


def _grid(W, H, fine=130000, rim=0):
    m = min(W, H)
    if anim.t() is not None:                                                  # a video has hundreds of these to draw
        fine = min(fine, 62000)
    step = max(m / 270, math.sqrt(W * H / fine))
    cols, rows = math.ceil(W / step) + 2 + 2 * rim, math.ceil(H / step) + 2 + 2 * rim
    Y, X = np.mgrid[0:rows, 0:cols].astype(float) - rim
    return m, step, (X * step - W / 2) / m, (Y * step - H / 2) / m


def _dot_page(W, H):
    m = min(W, H)
    px = max(m / 250, math.sqrt(W * H / 95000))
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    Y, X = np.mgrid[0:rows, 0:cols].astype(float) + 0.5
    return m, px, (X * px - W / 2) / m, (Y * px - H / 2) / m


TAGS = ["liquid", "fluid", "psychedelic", "abstract", "trippy", "kaleidoscope", "symmetry", "colorful", "flow", "retro", "groovy", "marble"]


# ---------------------------------------------------------------- shapes that hold the liquid
def _shape(kind, R, n=96):
    if kind == "disc":
        return [(R * math.cos(TAU * i / n), R * math.sin(TAU * i / n)) for i in range(n)]
    if kind == "tile":                                                        # a square with round shoulders
        p = 2 / 6.0
        return [(R * 0.97 * math.copysign(abs(math.cos(TAU * i / n)) ** p, math.cos(TAU * i / n)), R * 0.97 * math.copysign(abs(math.sin(TAU * i / n)) ** p, math.sin(TAU * i / n))) for i in range(n)]
    if kind == "arch":
        return [(R * 0.93 * math.cos(math.pi + math.pi * i / 48), -R * 0.07 + R * 0.93 * math.sin(math.pi + math.pi * i / 48)) for i in range(49)] + [(R * 0.93, R), (-R * 0.93, R)]
    if kind == "hex":                                                         # corners a little rounded
        P = [(R * 1.10 * math.sin(TAU * i / 6), -R * 1.10 * math.cos(TAU * i / 6)) for i in range(6)]
        out = []
        for i, (x, y) in enumerate(P):
            (a, b), (c, d) = P[i - 1], P[(i + 1) % 6]
            for e in range(7):
                t = e / 6
                p, q = (x + (a - x) * 0.14, y + (b - y) * 0.14), (x + (c - x) * 0.14, y + (d - y) * 0.14)
                out.append(((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * x + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * y + t * t * q[1]))
        return out
    if kind == "flower":
        return [(R * (0.90 + 0.10 * math.cos(8 * TAU * i / 240)) * math.cos(TAU * i / 240), R * (0.90 + 0.10 * math.cos(8 * TAU * i / 240)) * math.sin(TAU * i / 240)) for i in range(240)]
    if kind == "heart":
        at = lambda a: (16 * math.sin(a) ** 3, -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)))
        half = [at(math.pi * i / 400) for i in range(401)]
        lean = lambda i: abs(half[i + 1][0] - half[i][0]) / (abs(half[i + 1][1] - half[i][1]) + 1e-9)
        a = next(i for i in range(5, 200) if lean(i) > 0.62)                  # the notch: two sides that meet in one clean point, not in a slit
        b = next(i for i in range(394, 200, -1) if lean(i) > 0.66)            # and so at its foot
        meet = lambda i: half[i][1] - half[i][0] * (half[i + 1][1] - half[i][1]) / (half[i + 1][0] - half[i][0])
        side = [half[i] for i in range(a, b + 1, 4)]
        P = [(0.0, meet(a))] + side + [(0.0, meet(b))] + [(-x, y) for x, y in side[::-1]]
        return [(x / 16.8 * R, (y - 2.4) / 16.0 * R) for x, y in P]
    return [(R, 0)]


def _clover(R, leaves=3):
    """A shamrock (or a lucky one with four leaves), as clipper polygons round (0, 0)."""
    from .overprint import _union
    out = []
    for i in range(leaves):
        a = TAU * i / leaves - math.pi / 2 if leaves == 3 else TAU * i / 4 - math.pi / 4
        H = _shape("heart", R * (0.50 if leaves == 3 else 0.45))
        d = R * (0.46 if leaves == 3 else 0.45)
        # the tip of the heart points to the middle
        ca, sa = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2)
        out += _polys([[(d * math.cos(a) + x * ca - y * sa, d * math.sin(a) + x * sa + y * ca) for x, y in H]])
    w = R * 0.055
    S = []
    for i in range(13):
        t = i / 12
        S.append((R * 0.26 * t * t, R * 0.98 * t, w * (0.8 + 0.7 * t)))
    out += _polys([[(x - b, y) for x, y, b in S] + [(x + b, y) for x, y, b in reversed(S)]])
    return _union(out)


def _discs(rng, W, H, key, colours=None, shapes=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    look = _finish(rng, ["flat", "flat", "flat", "candy", "chrome", "foil", "smooth", "dots", "inks", "neon"])
    fin = Finish(rng, look, colours)
    same = rng.random() < 0.4                                                 # one set of colours for all, or a new one in every disc
    shape = ch(shapes or ["quilt", "quilt", "quilt", "tile", "arch", "arch", "pill", "hex", "blob", "blob", "flower", "disc"])
    k = ch([2, 2, 3, 3, 4]) if look not in ("foil", "candy", "chrome") else ch([2, 2, 3]) if shape != "quilt" else 2
    air = 0.0 if shape == "quilt" else 0.35
    nx, ny = (max(k, round(k * A)), k) if A >= 1 else (k, max(k, round(k / A)))
    d = min(W / (nx + air), H / (ny + air))
    sx = sy = d
    if shape == "quilt":                                                      # squares edge to edge, the page full
        d = max(W / nx, H / ny)
        sx = sy = d
    elif shape == "hex":
        sx, sy = d * 0.93, d * 0.93
        d = min(W / (nx + 0.8), H / ((ny - 1) * 0.86 + 1.35))
        sx, sy = d, d * 0.866
    elif shape == "pill":                                                     # tall ones, two squares high
        ny = max(1, ny // 2)
        nx = max(2, round(ny * 2 * A * 1.0))
        d = min(W / (nx + air), H / (ny * 2 + air))
        sx, sy = d, d * 2 * 0.98
    R = d * {"quilt": 0.5, "heart": 0.46, "hex": 0.505, "blob": 0.47}.get(shape, 0.455)
    if look in ("flat", "candy", "smooth", "dots", "chrome", "foil"):
        want = params.get().background
        bg = "#FFFFFF" if want == "white" else ch(["#0A0A0C", "#120A22", "#04141A"]) if want == "dark" else ch(["#F6EDE0", "#FFF6EC"]) if want == "light" else fin.bg if same and look == "flat" and rng.random() < 0.5 else ch(["#F6EDE0", "#0A0A0C", "#F6EDE0", "#14102A", "#FFD23A", "#FF7AB0", "#2A4BE8"] if colours is None else ["#FFF0F0", "#FFD6E2", "#C4163A", "#3A0416"] if colours is PINKS else ["#F2FAE4", "#0A3A20", "#CDEFB4", "#FFE9A8"])
    else:
        bg = fin.bg
    rim = shape != "quilt" and rng.random() < 0.35 and look in ("flat", "candy", "smooth") and bg not in ("#F6EDE0", "#FFFFFF", "#FFF6EC")
    t = TAU * _turn(16)
    doc = Doc(W, H, bg)
    doc.layer("Liquid")
    page = _page(W, H)
    if look == "dots":
        _m, step, X, Y = _dot_page(W, H)
        I, hole = np.zeros(X.shape + (3,)), np.ones(X.shape, bool)
        I[:] = _rgb(bg)
    else:
        _m, step, X, Y = _grid(W, H, 190000)
    first, poured = None, rng.random() < 0.55
    for q in range(nx * ny):
        i, j = q % nx, q // nx
        cx, cy = W / 2 + (i - (nx - 1) / 2 + ((0.25 if j % 2 else -0.25) if shape == "hex" else 0)) * sx, H / 2 + (j - (ny - 1) / 2) * sy
        tall = 2.1 if shape == "pill" else 1.12
        how, S = ch(["none", "none", "none", "two", "four", "five", "eight"]) if not poured else "none", _flow(rng, v(0.40, 0.62))
        if shape == "heart":
            how = ch(["two", "two", "none"])
        if not same:
            fin.another(q)
            first = first or fin.C
        c0, c1 = max(0, int((cx - R * 1.12 - step * 2) / step)), int((cx + R * 1.12 + step * 3) / step) + 1
        r0, r1 = max(0, int((cy - R * tall - step * 2) / step)), int((cy + R * tall + step * 3) / step) + 1
        off = 0.5 if look == "dots" else 0.0
        U, V = (X[r0:r1, c0:c1] * m + W / 2 - cx) / R, (Y[r0:r1, c0:c1] * m + H / 2 - cy) / R
        if not U.size:
            continue
        if how == "none":
            U, V = _whirl(_stir(rng, 1.6, 1.6, 3, 0.9), U * 0.8, V * 0.8, t)
        F = _wash(S, *_fold(how, U, V), t + TAU * q * 0.13)
        if shape == "clover":
            G = None
        elif shape == "quilt":
            G = [(cx - R - 1, cy - R - 1), (cx + R + 1, cy - R - 1), (cx + R + 1, cy + R + 1), (cx - R - 1, cy + R + 1)]
        elif shape == "pill":
            e = sy / 2 * 0.92 - R
            G = [(cx + R * math.cos(TAU * z / 96), cy + (e if z < 48 else -e) + R * math.sin(TAU * z / 96)) for z in range(97)]
        elif shape == "blob":                                                 # a drop that wobbles
            w = [(z, 0.13 / z ** 0.8, TAU * math.modf(q * 0.37 + z * 0.61)[0]) for z in (2, 3, 4)]
            G = []
            for z in range(120):
                b = TAU * z / 120
                e = R * (0.86 + sum(g * math.sin(n * b + p + (t if n != 3 else -t)) for n, g, p in w))
                G.append((cx + e * math.cos(b), cy + e * math.sin(b)))
        else:
            G = [(cx + x, cy + y) for x, y in _shape(shape, R)]
        area = _polys([G]) if G else [[(a + int(cx * SC), b + int(cy * SC)) for a, b in z] for z in _clover(R * 1.04, 3 if q % 5 else 4)]
        if look == "dots":
            from PIL import Image, ImageDraw
            im = Image.new("L", (U.shape[1] * 4, U.shape[0] * 4), 0)
            for z in area:
                ImageDraw.Draw(im).polygon([((a / SC / step - c0) * 4, (b / SC / step - r0) * 4) for a, b in z], fill=255)
            M = np.asarray(im).reshape(U.shape[0], 4, U.shape[1], 4).mean((1, 3)) > 127
            I[r0:r1, c0:c1][M] = fin.image(F)[M]
            hole[r0:r1, c0:c1][M] = False
            continue
        if rim:
            from .geoart5 import _off
            _put(doc, "Liquid", _clip(_off(area, m * 0.008), page, AND), "#FFFFFF")
        fin.lay(doc, F, step, c0 * step + off, r0 * step + off, _clip(area, page, AND), m, u=R / m * 1.5)
    if look == "dots":
        doc = _dots(W, H, I, step, hole)
        doc.background = bg
    fin.end(doc, W, H)
    what = {"disc": "Discs", "tile": "Tiles", "flower": "Flowers", "heart": "Hearts", "clover": "Shamrocks", "quilt": "Squares", "arch": "Arches", "pill": "Capsules", "hex": "Hexagons", "blob": "Blobs"}[shape]
    nm = FINISH[look]
    day = {id(PINKS): ", Valentine's Day Love Pattern", id(GREENS): ", St Patrick's Day Lucky Pattern"}.get(id(colours), "")
    title = f"Grid Of Liquid {what} In {nm}{day}, Kaleidoscope Fluid Art Set, Psychedelic Mirrored Flowing Shapes, Groovy Abstract Collection"
    inf = _out(key, f"Liquid {what} {nm}", title, [f"Liquid {what} Grid", f"Fluid Kaleidoscope {what}", f"{nm} Liquid Set"], f"A grid of {what.lower()}, a different mirrored liquid in each.",
               TAGS + ["grid", "set", "collection", what.lower(), nm.lower()] + ({id(PINKS): ["valentines day", "love", "heart", "romantic", "pink"], id(GREENS): ["st patricks day", "lucky", "irish", "green", "clover"]}.get(id(colours), [])), (first or fin.C)[:3], bg)
    inf["own_page"] = True
    return doc, inf


def liquid_grid(rng, W, H, pal=None):
    return _discs(rng, W, H, "liquid_grid")


def love_liquid(rng, W, H, pal=None):
    return _discs(rng, W, H, "love_liquid", PINKS, ["heart"])


def luck_liquid(rng, W, H, pal=None):
    return _discs(rng, W, H, "luck_liquid", GREENS, ["clover"])


def _full(doc, fin, F, W, H, step, low=-0.8, high=1.5, u=1.0):
    fin.lay(doc, F, step, -RIM * step, -RIM * step, _page(W, H), min(W, H), low, high, u)
    fin.end(doc, W, H)


def liquid_page(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    look = _finish(rng, ["flat", "flat", "candy", "chrome", "chrome", "foil", "smooth", "smooth", "dots", "inks", "neon"])
    fin = Finish(rng, look)
    how, S = ch(["none", "none", "none", "none", "none", "none", "two", "two", "four", "five", "eight", "tiles"]), _flow(rng, v(0.5, 0.95))
    a = v(0, TAU)
    t = TAU * _turn(16)
    m, step, X, Y = _dot_page(W, H) if look == "dots" else _grid(W, H, 75000 if look in ("candy", "foil") else 130000, RIM)
    if how == "none":
        X, Y = _whirl(_stir(rng, W / m, H / m, round(ch([3, 5, 7]) * max(1, W / H, H / W) ** 0.7), ch([0.6, 1.0, 1.4])), X, Y, t)
        k = ch([1.0, 1.0, 0.55])                                              # some run in one direction, as if poured
        X, Y = X * math.cos(a) - Y * math.sin(a) + 3, (X * math.sin(a) + Y * math.cos(a)) * k + 2
        S = [(fx * 0.8, fy * 0.8, p, w) for fx, fy, p, w in S]
    F = _wash(S, *_fold(how, X, Y), t)
    if look == "dots":
        doc = _dots(W, H, fin.image(F), step)
    else:
        doc = Doc(W, H, fin.bg)
        doc.layer("Liquid")
        _full(doc, fin, F, W, H, step)
    say = "Liquid Marble Flow" if how == "none" else "Mirrored Liquid Tiles" if how == "tiles" else "Mirrored Liquid Figure"
    nm = FINISH[look]
    title = f"{say} In {nm}, {fin.nm} Colors, Full Page Fluid Art Background, Psychedelic Flowing Waves, Groovy Abstract Wallpaper"
    inf = _out("liquid_page", f"{say} {nm} {fin.nm}", title, [f"{nm} Liquid Background", f"{say} {fin.nm}", "Flowing Fluid Art"], "Flowing colour over the whole page.", TAGS + ["background", "wallpaper", "waves", nm.lower(), str(fin.nm).lower()] + (["metallic", "chrome", "metal"] if look in ("chrome", "foil") else []), fin.C[:3], doc.background)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- the mirrored lamp
def _wax(rng, X, Y, w, h, folded):
    """How deep one is in the wax (below 0: how far outside), for lumps that rise, meet, melt together and sink (see wax.py)."""
    v = rng.uniform
    now = 0.0 if anim.t() is None else anim.t()
    j, D = 0.020, []
    x0 = 0.0 if folded else -w / 2
    for x, y, r in lamp(rng, w / 2 if folded else w, h, 1.0, 1.15, 1.0, 0.045, h - 0.055):
        e = np.hypot(X - x0 - x, Y + h / 2 - y)
        D.append(np.where(e < r, (e * e - r * r) / (2 * r), e - r) / j)        # round inside, not pointed
    wob = lambda s, p: 0.016 * np.sin(X * 6.1 + p + TAU * now) + 0.012 * np.sin(X * 10.3 - p + TAU * now * s)
    D.append((h / 2 - 0.055 - Y + wob(1, v(0, TAU))) / j)
    D.append((Y + h / 2 - 0.045 + wob(-1, v(0, TAU))) / j)
    return j * np.log(np.sum(np.exp(-np.clip(np.stack(D), -40, 40)), 0))


def liquid_lava(rng, W, H, pal=None):
    ch = rng.choice
    look = _finish(rng, ["flat", "flat", "flat", "candy", "chrome", "chrome", "foil", "smooth", "dots", "inks", "neon"])
    fin = Finish(rng, look)
    how = ch(["none", "none", "none", "none", "two", "two", "four"])
    m, step, X, Y = _dot_page(W, H) if look == "dots" else _grid(W, H, 75000 if look in ("candy", "foil") else 130000, RIM)
    w, h = W / m, H / m
    t = TAU * _turn(16)
    if how in ("five", "eight"):                                              # lumps that come out of the middle
        U, V = _fold(how, X, Y)
        Z = math.hypot(w, h) / 2
        F = _wax(rng, V * 1.0, U - Z / 2, 0.9, Z, True)
    elif how == "none":
        F = _wax(rng, *_whirl(_stir(rng, w * 0.9, h * 0.6, 4, 0.30), X, Y, t), w, h, False)
    else:
        U, V = _fold(how, X, Y)
        F = _wax(rng, U, V if how == "two" else V - h / 4, w, h if how == "two" else h / 2 + 0.05, True)
    # the wax itself full and round, and round it ripples that thin out
    S = _flow(rng, 0.45, 5)
    F = np.where(F > 0, np.tanh(F * 14) * 1.5, F * 7.0)
    F = _blur(F, 2) + 0.22 * _wash(S, *_fold(how, X, Y), t)
    if look == "dots":
        doc = _dots(W, H, fin.image(F), step)
    else:
        doc = Doc(W, H, fin.bg)
        doc.layer("Liquid")
        _full(doc, fin, _blur(F, 6) if look == "chrome" else F, W, H, step, -1.5, 1.4, 0.40 if look == "chrome" else 1.0)
    say = "Liquid Lava Lamp" if how == "none" else "Mirrored Lava Lamp" if how in ("two", "four") else "Lava Lamp Kaleidoscope"
    nm = FINISH[look]
    title = f"{say} In {nm}, {fin.nm} Colors, Rising Wax Blobs With Rippling Color Bands, Psychedelic Seventies Fluid Background, Groovy Abstract"
    inf = _out("liquid_lava", f"{say} {nm} {fin.nm}", title, [f"{say} {fin.nm}", f"{nm} Lava Blobs", "Psychedelic Wax Ripples"], "A mirrored lava lamp: wax rises and sinks, and bands of colour ripple round it.",
               TAGS + ["lava lamp", "blobs", "wax", "seventies", "ripples", nm.lower(), str(fin.nm).lower()] + (["metallic", "chrome", "metal"] if look in ("chrome", "foil") else []), fin.C[:3], doc.background)
    inf["own_page"] = True
    return doc, inf


def liquid_silk(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    want = params.get().background
    nm, ramp = ch([q for q in SILKS if (luminance(q[1][2]) < 0.12 if want == "dark" else luminance(q[1][2]) > 0.4 if want in ("white", "light") else True)] or SILKS)
    m, step, X, Y = _grid(W, H, 130000, RIM)
    t, a = TAU * _turn(18), v(0, TAU)
    w, h = W / m, H / m
    kind = ch(["pool", "pool", "drape", "drape", "swirl"])                    # crumpled, hanging in long folds, or stirred
    n, hard, k, fine = {"pool": (4, 1.0, 1.0, v(0.42, 0.62)), "drape": (3, 0.55, 0.32, v(0.70, 0.95)), "swirl": (5, 1.5, 0.8, v(0.42, 0.58))}[kind]
    X, Y = _whirl(_stir(rng, w, h, round(n * max(1, w, h) ** 0.7), hard), X, Y, t)
    X, Y = X * math.cos(a) - Y * math.sin(a) + 3, (X * math.sin(a) + Y * math.cos(a)) * k + 2
    F = _blur(_wash(_flow(rng, fine), X, Y, t), 9 if kind == "swirl" else 5)
    turn = v(-0.6, 0.6) + 0.45 * math.sin(TAU * _turn(12))
    T = _blur(_sheen(F, v(0.17, 0.24) * m / step, turn, v(4.4, 5.6)), 3)
    doc = Doc(W, H, _ramp(ramp, 0.02))
    doc.layer("Silk")
    doc.fine = anim.t() is not None
    page = _page(W, H)
    for f, c in _shades(T, lambda q: _ramp(ramp, q), step * 3840 / max(W, H), 0.012, 0.995, 230 if anim.t() is None else 230):
        R = [z for z in _areas(T, f, step, -RIM * step, -RIM * step) if len(z) > 5]
        if R:
            _put(doc, "Silk", _clip(R, page, AND), c)
    say = {"pool": "Crumpled", "drape": "Draped", "swirl": "Swirling"}[kind]
    title = f"{say} Liquid Silk In {nm}, Glossy Satin Folds, Smooth Flowing Metallic Fabric Background, Elegant Luxury Abstract Wallpaper"
    inf = _out("liquid_silk", f"{say} Silk {nm}", title, [f"{nm} Liquid Silk", "Glossy Satin Folds", "Flowing Chrome Fabric"], "Liquid silk with glossy folds.",
               ["silk", "satin", "fabric", "folds", "liquid", "metallic", "chrome", "glossy", "smooth", "flowing", "elegant", "luxury", "drape", "background", "wallpaper", "cloth", nm.lower()], ramp[2:5], ramp[0])
    inf["own_page"] = True
    return doc, inf


STYLES = {"liquid_grid": "Grid of liquid shapes", "liquid_page": "Full page of flowing liquid", "liquid_lava": "Mirrored lava lamp", "liquid_silk": "Liquid silk and satin"}
GENERATORS = {"liquid_grid": liquid_grid, "liquid_page": liquid_page, "liquid_lava": liquid_lava, "liquid_silk": liquid_silk}
DAY = {"love_liquid": "Liquid hearts", "luck_liquid": "Liquid shamrocks"}
DAY_GEN = {"love_liquid": love_liquid, "luck_liquid": luck_liquid}
