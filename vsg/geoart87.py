"""More for Valentine's Day (own designs).
  love_pulse - fields of hearts that beat: the beat and the colours run out from the middle, each heart with the two-coloured edge of vsg/geoart76.py
  love_silk  - sheets of silk in the shape of hearts that open one inside another (vsg/geoart85.py)
  love_melt  - hearts that melt and drip into a pool: glossy, striped, op art, dithered (vsg/geoart84.py)"""
import math

import numpy as np

from . import anim, params
from .core import mix
from .geoart import _out
from .geoart70 import _shape
from .geoart76 import Stage
from .geoart78 import _end, _grow, _line
from .geoart79 import FEAST, _say
from .geoart84 import Shroom, melt
from .geoart85 import silk
from .geoart86 import HEART, _heart, _put_in
from .geoart import SUB
from .overprint import _clip

TAU = math.tau
#       name, page, the round of colours
FIRES = [("Burning Red", "#7A1A10", ["#2A0200", "#8A0A04", "#E00A00", "#FF3A14", "#FF8A1F", "#FFE81F", "#FF9A14", "#E02400"]),
         ("Burning Red", "#7A1A10", ["#2A0200", "#8A0A04", "#E00A00", "#FF3A14", "#FF8A1F", "#FFE81F", "#FF9A14", "#E02400"]),
         ("Deep Red", "#6A0A12", ["#1A0004", "#5A000A", "#A80012", "#F00A1F", "#FF4A3A", "#FF9A8A", "#FF3A3A", "#8A0010"]),
         ("Red And Gold", "#8A2A14", ["#3A0008", "#9A0418", "#E81028", "#FF5A2A", "#FFB83A", "#FFF4B8", "#FFC04A", "#D83A14"]),
         ("Red And Pink", "#A02A44", ["#3A0014", "#9A0028", "#F0103A", "#FF5A7A", "#FFB0C4", "#FFF0F4", "#FF8AA8", "#D8103A"]),
         ("Black And Red", "#4A0C10", ["#000000", "#3A0006", "#A00010", "#FF1420", "#FF6A5A", "#FFE0D0", "#FF3A30", "#7A000A"])]
_H = np.array(_shape("heart", 1.0))
_A = np.unwrap(np.arctan2(_H[:, 1], _H[:, 0]))
_A, _R = (_A, np.hypot(*_H.T)) if _A[-1] > _A[0] else (_A[::-1], np.hypot(*_H.T)[::-1])


def rho(a):
    """How far out the edge of a heart lies in direction a."""
    return np.interp((np.asarray(a) - _A[0]) % TAU + _A[0], np.append(_A, _A[0] + TAU), np.append(_R, _R[0]))


_Q = np.linspace(0, TAU, 720, endpoint=False)
_SOFT = np.array([np.average(rho(q + np.linspace(-0.6, 0.6, 61)), weights=np.exp(-np.linspace(-2.6, 2.6, 61) ** 2 / 2)) for q in _Q])


def _easy(a):
    """The same without the hard corners, for the light on it."""
    return np.interp(np.asarray(a) % TAU, np.append(_Q, TAU), np.append(_SOFT, _SOFT[0]))


def _throb(q):
    """Two beats, a strong one and a weaker one, then rest; q in rounds."""
    q = q % 1.0
    near = lambda c, w: math.exp(-(min(abs(q - c), 1 - abs(q - c)) / w) ** 2)
    return near(0.16, 0.085) + 0.60 * near(0.42, 0.095)


# ---------------------------------------------------------------- hearts that beat
def love_pulse(rng, W, H, pal=None):
    ch = rng.choice
    want = params.get().background
    nm, bg, C = ch(FIRES)
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.55), "dark": mix(bg, "#000000", 0.55)}.get(want, bg)
    m = min(W, H)
    S = Stage(W, H, bg, C, m)
    hair = m * 0.0056
    cx, cy = W / 2, H / 2
    t = anim.t()
    beats = max(1, round(anim.per_loop(1.8 / anim.tempo()))) if t is not None else 1         # so many beats in one round of the video
    beat = lambda d: _throb((t or 0.0) * beats - d) if t is not None else 0.5 + 0.5 * math.cos(TAU * d)
    lay = ch(["burst", "burst", "burst", "nest", "nest", "echo", "echo"])
    if lay == "burst":                                                        # large in the middle, as if on a ball that swells
        n = ch([6, 7, 9])
        u, far = m / n, m * 0.52
        nx, ny = math.ceil(W / u * 0.75) + 2, math.ceil(H / u * 0.75) + 2
        for j in range(-ny, ny + 1):
            for i in range(-nx, nx + 1):
                x, y = (i + (0.5 if j % 2 else 0)) * u, j * u * 0.92
                d = math.hypot(x, y)
                f = 1 + 0.85 * math.exp(-(d / far) ** 2)
                X, Y = cx + x * f * 0.94, cy + y * f * 0.94
                if -u < X < W + u and -u < Y < H + u:
                    e = f - 1.7 * (d / far) ** 2 * math.exp(-(d / far) ** 2)
                    r = u * 0.40 * max(0.34, min(f, e)) * (0.90 + 0.22 * beat(d / m * 0.55))
                    g = _line(x / d, y / d) if d > 1 else _grow(1)
                    _heart(S, X, Y, r, g, d / m * 1.5, hair * 0.95, 0.0, 0 if d > 1 else 1, False)
        what = "Beating Hearts Bursting Out"
    elif lay == "nest":                                                       # hearts in hearts in hearts, row by row
        n = ch([3, 3, 4])
        nx, ny = max(2, round(W / m * n * 0.94)), max(2, round(H / m * n))
        cw, chh = W / nx, H / ny
        for j in range(-1, ny + 1):
            for i in range(-1, nx + 1):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0)) * cw, (j + 0.5) * chh
                d = math.hypot(x - cx, y - cy) / m
                b = beat(d * 0.55)
                r = min(cw, chh) * 0.50 * (0.90 + 0.13 * b)
                Z = [r * z * (1 + 0.05 * q * (b - 0.5)) for q, z in enumerate((1.0, 0.70, 0.40))]
                G = [_put_in(S, HEART, x, y + r * 0.03 * q, z) for q, z in enumerate(Z)]
                for q in range(3):
                    S.lay(_clip(G[q], G[q + 1], SUB) if q < 2 else G[q], x, y, lambda _a, _b, q=q: d * 0.9 - q * 0.33, _grow(1), hair * (1.0 - 0.16 * q), None, None, 1, None)
        what = "Beating Hearts In Hearts"
    else:                                                       # one large heart, and its beat runs out over the page
        k = ch([13, 16])
        L = []
        r = m * 0.17
        z = 0
        while r < math.hypot(W, H) * 1.05:
            L.append((r, z))
            r, z = r + m / k * (1 + 0.05 * z), z + 1
        G = [_put_in(S, HEART, cx, cy + m * 0.02, r * (1 + (0.050 if z else 0.10) * beat(z * 0.075) * (1 - min(0.6, z * 0.05)))) for r, z in L]
        for z in range(len(G)):                                               # each a hoop round the one before, page to page
            S.lay(_clip(G[z], G[z - 1], SUB) if z else G[0], cx, cy, lambda _a, _b, z=z: z * 0.125, _grow(1), hair * 1.05, None, None, 1)
        what = "Giant Beating Heart"
    doc, inf = _end(S, "love_pulse", nm, C, what, "Hearts whose beat runs out from the middle.", FEAST["love"]["tags"] + ["heartbeat", "pulse", "beating", "red", "fire"])
    return doc, _say(inf, ", Valentine's Day Background")


# ---------------------------------------------------------------- silk
_FIRE = ("Burning Red", [("#2A0200", "#D00800", "#FF2A14"), ("#1E0000", "#9A0200", "#F01408"), ("#300400", "#E02000", "#FF4A1A"), ("#3A0A00", "#E05A00", "#FF961F"), ("#6A1E00", "#E8A400", "#FFEC2A"), ("#3A0800", "#E04000", "#FF7A14")])
SILK = [_FIRE, _FIRE, ("Red Velvet", [("#1A0004", "#8A0012", "#E01028"), ("#240006", "#C00018", "#FF2A3A"), ("#140002", "#5A000C", "#B00A20"), ("#2A0408", "#E0142A", "#FF6A6A"), ("#1A0004", "#A00016", "#F02034"), ("#100002", "#6A000E", "#C81028")]),
        ("Pink Rose", [("#30040F", "#C01040", "#FF4A78"), ("#300A1C", "#E04A80", "#FF9AC0"), ("#2A1420", "#E8A0B8", "#FFE0EA"), ("#30040F", "#A00A30", "#F03A60"), ("#301008", "#F07A60", "#FFC0A8"), ("#300A1C", "#D03A70", "#FF80AC")]),
        ("Midnight Love", [("#12021E", "#5A0F8A", "#A84AF0"), ("#1E0420", "#A00F8A", "#F04AD0"), ("#26040F", "#D0104A", "#FF5A7A"), ("#26100A", "#E05A2A", "#FFB05A"), ("#26040F", "#C00A40", "#FF4A6A"), ("#1A0420", "#7A0F90", "#D04AF0")]),
        ("Rose Gold", [("#2A1210", "#B8605A", "#FFB8A0"), ("#2A1610", "#D8946A", "#FFE0B8"), ("#200A0C", "#8A2F3A", "#E07A78"), ("#2A1C18", "#E8C0A8", "#FFF8F0"), ("#2A1210", "#C0705A", "#FFC0A0"), ("#200A0C", "#A04048", "#F09088")])]


def love_silk(rng, W, H, pal=None):
    want = params.get().background
    pool = [q for q in SILK if q[0] in ("Pink Rose", "Rose Gold")] if want in ("white", "light") else SILK
    doc, nm, C, bg = silk(rng, W, H, (pool, rho))
    title = f"Hearts Of Flowing Silk Opening One Inside Another, {nm} Colors, Abstract Smoke Heart With Fine Lines, Romantic Valentine's Day Background"
    inf = _out("love_silk", f"{nm} Silk Hearts", title, [f"{nm} Smoke Heart", "Flowing Fabric Hearts", "Abstract Silk Heart"], "Hearts of silk open one inside another and drift outwards.",
               FEAST["love"]["tags"] + ["silk", "smoke", "flow", "fabric", "petals", "rose", "hypnotic", "expanding", "waves", "liquid", "moire"] + nm.lower().split(), [C[0][1], C[2][1], C[3][2]], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- melting
GLOSS = [("Cherry Red", ("#FFC8D0", "#FFE8EA"), ("#8A0418", "#F0142E", "#FF9A9A"), ("#B83A6A", "#FF8AB0", "#FFD0E0")), ("Strawberry Milk", ("#C81038", "#F03A5A"), ("#D86A8A", "#FFC0D0", "#FFFFFF"), ("#7A0420", "#E0143A", "#FF7A8A")),
         ("Lava Love", ("#1A0204", "#4A0A0C"), ("#A81400", "#FF5A0A", "#FFE84A"), ("#5A000A", "#D00A1A", "#FF5A4A")), ("Chocolate", ("#FFB0B8", "#FFDCD8"), ("#2A0F08", "#6A2F1A", "#C88A64"), ("#A80A2A", "#F0385A", "#FFA0AC")),
         ("Neon Night", ("#0A0418", "#240A3A"), ("#A00A7A", "#FF2AB0", "#FFC0EC"), ("#3A0F9A", "#8A4AF8", "#D8B0FF")), ("Honey Heart", ("#7A0A1E", "#A81830"), ("#B85A00", "#FFAE1F", "#FFF0A0"), ("#A80A2A", "#FF3A5A", "#FFA0A8"))]
GLOSS = [q + (("#C8A0A8", "#FFF0F0", "#FFFFFF"),) for q in GLOSS]
BANDS = [("Burning Red", ["#2A0200", "#D80A00", "#FF5A14", "#FFB01F", "#FFF08A", "#FF7A14"]), ("Pink And Red", ["#4A0014", "#F0143A", "#FF7A9A", "#FFE4EA", "#FF9AC0", "#C80A4A"]), ("Red And White", ["#D00A20", "#FFF6F0"]),
         ("Candy Rainbow", ["#4A0F6A", "#F01F6A", "#FF7A3A", "#FFE05A", "#5AE0B0", "#3A8AF8"]), ("Sweet Seventies", ["#4A1010", "#D83A2A", "#FF8A4A", "#FFD08A", "#FFF4E0", "#F07A9A"])]
LINES = [("Red And White", "#FFF4F0", "#E0142E", "#C00A22", "#FFF4F0"), ("Hot Pink", "#FFE0EA", "#F0508A", "#D01058", "#FFFFFF"), ("Black And Red", "#0C0406", "#5A0A14", "#F0142A", "#FFE8E0"), ("Black And White", "#F6F2E8", "#101014", "#101014", "#F6F2E8")]
DITHER = [("Ember", ("#1A0608", "#5A1414"), ["#3A0A14", "#B01F1F", "#FF6A1F", "#FFC83A", "#FFF8D0"]), ("Rose Paper", ("#F8D0D0", "#FFF0EC"), ["#5A0A24", "#C81A3A", "#FF5A6A", "#FFA8A0", "#FFF0E8"]), ("Midnight Pink", ("#10041E", "#4A0F5A"), ["#3A0640", "#A0107A", "#FF3A8A", "#FF9AA8", "#FFF0E0"])]


class Melter(Shroom):
    """A heart that hangs in the air, and what runs off it."""

    def __init__(s, rng, x, y, a, pool):
        super().__init__(rng, x, y, a, x, pool)
        s.b, s.c, s.w = a * 0.85, a, a * 0.13
        s.drips = [(u * 0.93, w * (0.92 if abs(u) > 0.2 else 1.15), long, ph, more) for u, w, long, ph, more in s.drips]
        s.cut = rng.uniform(-0.02, 0.12)

    def rim(s, u):                                                            # the lower edge of the heart there
        x = min(0.93, abs(u))
        low = _H[(_H[:, 0] >= 0) & (_H[:, 1] > -0.32)]
        o = np.argsort(low[:, 0])
        return s.y + s.a * float(np.interp(x, low[o, 0], low[o, 1])) - 0.035 * s.a

    def top(s, u):
        return s.rim(u) - 0.22 * s.a

    def cap(s, X, Y):
        x, y = X - s.x, Y - s.y
        return (1 - np.hypot(x, y) / (rho(np.arctan2(y, x)) * s.a)) * s.a * 0.62

    def ball(s, X, Y):
        x, y = X - s.x, Y - s.y
        return np.sqrt(np.clip(1 - (np.hypot(x, y) / (_easy(np.arctan2(y, x)) * s.a * 1.06)) ** 2, 0, 1)) * 0.8

    def dome(s, X, Y, cap):
        x, y = X - s.x, Y - s.y
        return np.clip(1 - (np.hypot(x, y) / (_easy(np.arctan2(y, x)) * s.a * 1.06)) ** 2, 0, 1) * s.a * 0.5

    def stem(s, X, Y):
        return np.full(np.shape(X), -9.0)


def _hang(rng, W, H, pool):
    """One large heart and smaller ones round it, clear of one another, with room for the drips."""
    m, v = min(W, H), rng.uniform
    X, Y = W / m / 2, H / m / 2
    a = v(0.31, 0.35)
    top = -float(_H[:, 1].min())                                              # how far a heart reaches up from its middle
    n = rng.choice([1, 3, 3]) if max(X, Y) < 0.65 else rng.choice([3, 4, 5])
    out = [(v(-0.08, 0.08) * X, -Y + a * top + v(0.065, 0.095) + (0.16 * Y if Y > 0.7 else 0), a)]
    for _ in range(4000):
        if len(out) >= n:
            break
        b = v(0.12, 0.21)
        x, y = v(-X + b + 0.05, X - b - 0.05), v(-Y + b * top + 0.06, pool - b * 2.1)
        if all(abs(x - p) > 1.08 * (b + r) or y - b > q + 2.3 * r or q - r > y + 2.3 * b for p, q, r in out):
            out.append((x, y, b))
    return [Melter(rng, x, y, r, pool) for x, y, r in sorted(out, key=lambda q: q[2])]


def love_melt(rng, W, H, pal=None):
    doc, nm, look, colours, bg = melt(rng, W, H, ((GLOSS, BANDS, LINES, DITHER), _hang))
    inf = _out("love_melt", f"Melting Hearts, {nm}", f"Melting Hearts Dripping With Liquid, {look}, {nm} Colors, Trippy Valentine's Day Poster Art", [f"Dripping Hearts, {nm}", "Trippy Melting Heart", f"{look} Hearts"], "Hearts with thick liquid that runs off them and drips into a pool.",
               FEAST["love"]["tags"] + ["melting", "dripping", "liquid", "trippy", "psychedelic", "drip", "slime", "poster", "surreal", "retro"] + look.lower().split() + nm.lower().split(), colours, bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"love_pulse": "Beating hearts in burning reds (motion illusion)", "love_silk": "Hearts of flowing silk that open from the middle", "love_melt": "Melting hearts (glossy, striped, op art, dithered)"}
GENERATORS = {"love_pulse": love_pulse, "love_silk": love_silk, "love_melt": love_melt}
