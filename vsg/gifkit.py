"""What the glitter graphics of the two thousands were made of: a picture of a few hundred points, three frames of it, every grain of the glitter thrown anew.
Everything here paints on arrays (high, wide, 3) of numbers 0 to 255; masks are arrays of bool."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

TAU = math.tau
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
#        from its deepest shade to the sparkle
RAMPS = {"pink": ["#8E1A5C", "#C83A86", "#EE5CA8", "#FF8AC6", "#FFC2E2", "#FFFFFF"], "hot": ["#5A0038", "#C00078", "#FF00A0", "#FF4CC0", "#FFA6E0", "#FFFFFF"], "purple": ["#2A0058", "#5A00A8", "#9A12F0", "#B85CFF", "#DCA8FF", "#FFFFFF"],
         "aqua": ["#00485C", "#0088A0", "#12C4DC", "#6CE6F4", "#BCF8FF", "#FFFFFF"], "blue": ["#0A1E78", "#1C48D0", "#4C86FF", "#86B8FF", "#C4E0FF", "#FFFFFF"], "red": ["#4A0000", "#8C0008", "#D80018", "#FF3A48", "#FF98A0", "#FFFFFF"],
         "lime": ["#1E5400", "#3C9800", "#70E000", "#A8FF38", "#DCFF9C", "#FFFFFF"], "gold": ["#5A3800", "#9C6A08", "#D8A01C", "#FFD24C", "#FFF0A8", "#FFFFFF"], "silver": ["#282828", "#6A6A6A", "#A4A4A4", "#CFCFCF", "#EEEEEE", "#FFFFFF"],
         "orange": ["#6A1C00", "#B83C00", "#FF6A00", "#FF9A38", "#FFCF94", "#FFFFFF"], "black": ["#000000", "#0C0C0C", "#1E1E1E", "#3A3A3A", "#8A8A8A", "#FFFFFF"], "white": ["#B4B4C4", "#D2D2DE", "#E8E8F0", "#F6F6FA", "#FFFFFF", "#FFFFFF"]}
RAINBOW = ["#FF0022", "#FF7A00", "#FFE600", "#22D400", "#00B8E8", "#2A30FF", "#B400E8"]


def hue(q):
    """A colour of the rainbow for every number (it comes round at 1): (..., 3)."""
    C = np.array([rgb(c) for c in RAINBOW])
    q = (np.asarray(q, float) % 1.0) * len(C)
    i = q.astype(int) % len(C)
    return C[i] + (C[(i + 1) % len(C)] - C[i]) * (q - np.floor(q))[..., None]


class Art:
    """One frame: its pixels, which frame of how many it is, and the dice: o.g is thrown anew for every frame, o.s is the same for all."""

    def __init__(o, w, h, seed, f, many, size=1.0, spark=1.0):
        o.w, o.h, o.f, o.many, o.size, o.spark = w, h, f, many, size, spark
        o.px = np.zeros((h, w, 3), float)
        o.g, o.s = np.random.default_rng(seed * 97 + f), np.random.default_rng(seed)
        o.Y, o.X = np.mgrid[0:h, 0:w].astype(float)

    def fill(o, M, c, a=1.0):
        c = rgb(c) if isinstance(c, str) else c
        if M is None:
            M = np.ones((o.h, o.w), bool)
        if isinstance(c, np.ndarray) and c.ndim == 3:
            c = c[M]
        k = a[M][:, None] if isinstance(a, np.ndarray) else a
        o.px[M] = o.px[M] * (1 - k) + c * k

    # -- glitter
    def grains(o, still=0.35, grain=None):
        """Numbers 0 to 1, evenly spread, a new one for every grain and frame; still: how much of it stays from frame to frame."""
        k = grain or max(1, round(o.size))
        h, w = o.h // k + 2, o.w // k + 2
        a = (1 - still) * o.g.random((h, w)) + still * o.s.random((h, w))
        a = (np.argsort(np.argsort(a[:40, :40].ravel())).reshape(a[:40, :40].shape) / 1600.0 if False else a)
        q = np.sort(a.ravel()[::7])
        a = np.searchsorted(q, a) / len(q)
        return np.repeat(np.repeat(a, k, 0), k, 1)[:o.h, :o.w]

    def glitter(o, M, ramp, still=0.35, weights=(0.10, 0.24, 0.30, 0.20, 0.11, 0.05), grain=None):
        C = np.array([rgb(c) for c in (RAMPS[ramp] if isinstance(ramp, str) else ramp)])
        o.fill(M, C[np.searchsorted(np.cumsum(weights)[:-1], o.grains(still, grain))])

    def ragged(o, M, inner, ramp="silver", still=0.0):
        """A border of glitter that frays towards its outside. inner: what it lies round."""
        far = spread(inner, 99, M)                                            # 0 at the letters .. 1 at its edge
        keep = M & ~inner & (o.grains(still) > np.clip(far * 1.5 - 0.62, 0, 0.9))
        C = np.array([rgb(c) for c in RAMPS[ramp]])
        o.fill(keep, C[np.searchsorted((0.10, 0.30, 0.48, 0.62, 0.78), o.grains(still))])

    # -- other fillings
    def pave(o, M, ramp, grain=None):
        """Set with small stones, each of them four points wide: a dark rim, a bright table, and a spark that jumps about."""
        C = np.array([rgb(c) for c in (RAMPS["silver"] if ramp == "silver" else RAMPS[ramp])])
        p = max(4, round(4.6 * o.size)) if grain is None else grain
        y = o.Y.astype(int)
        j = y // p
        x = o.X.astype(int) + (j % 2) * (p // 2)
        i = x // p
        u, v = (x % p - (p - 1) / 2) / (p / 2), (y % p - (p - 1) / 2) / (p / 2)
        d = np.hypot(u, v)
        still, now = o.s.random((o.h // p + 2, o.w // p + 3)), o.g.random((o.h // p + 2, o.w // p + 3))
        b = 0.55 * still[j, i] + 0.45 * now[j, i]
        k = np.clip(b * 4.6 + 0.9 * (-u - v) * 0.8, 0, 4.99)
        col = C[np.clip(np.round(k).astype(int), 0, 5)]
        col = np.where((d > 0.98)[..., None], C[0] * 0.45, col)
        col = np.where(((d < 0.62) & (b > 0.66))[..., None], 255.0, col)
        col = np.where(((u < -0.1) & (v < -0.1) & (d < 0.8) & (b > 0.30))[..., None], np.maximum(col, C[4]), col)
        o.fill(M, col)

    def block(o, M, ramp, deep, lean=0.5):
        """M as a body that stands out of the page: its sides go down and to one side. -> all that it covers"""
        C, A = [rgb(c) for c in RAMPS[ramp]], M.copy()
        n = max(1, int(round(deep)))
        for i in range(n, 0, -1):
            S = np.roll(np.roll(M, i, 0), int(round(i * lean)), 1)
            S[:i] = False
            t = i / n
            o.fill(S, C[0] * (1 - 0.55 * t) + C[2] * 0.35 * (1 - t) + (C[3] * 0.25 if i % max(3, n // 3) == 1 else 0))
            A |= S
        return A

    def hatch(o, M, ramp, way=1):
        C = [rgb(c) for c in RAMPS[ramp]]
        q = ((o.X + way * o.Y) % 4 < 2)[..., None]
        o.fill(M, np.where(q, C[2], C[3]))

    def plaid(o, M, ramp):
        C = [rgb(c) for c in RAMPS[ramp]]
        p = 5
        a = (o.X % p < 1).astype(int) + (o.Y % p < 1)
        b = o.grains(0.75, p)
        o.fill(M, np.where((a == 2)[..., None], C[5], np.where((a == 1)[..., None], C[4], np.where((b > 0.6)[..., None], C[3], C[2]))))

    def dots(o, M, ramp):
        """Small crosses that turn into rings and back."""
        C = [rgb(c) for c in RAMPS[ramp]]
        o.fill(M, C[2])
        p = 7
        x, y = o.X + (o.Y // p % 2) * (p // 2), o.Y
        i, j = (x // p).astype(int), (y // p).astype(int)
        u, v = np.abs(x % p - 3), np.abs(y % p - 3)
        k = (i * 7 + j * 3 + o.f) % 3
        on = np.where(k == 0, u + v <= 1, np.where(k == 1, u + v == 1, u + v == 0))
        o.fill(M & on, C[5])

    def feathers(o, M, ramp, dark="#000000"):
        """Scratched on black with a pen: short strokes that lie over one another, every one a little off."""
        C = RAMPS[ramp]
        im = Image.new("RGB", (o.w * 2, o.h * 2), dark)
        d = ImageDraw.Draw(im)
        ys, xs = np.nonzero(M)
        if not len(ys):
            return
        r = random.Random(int(o.s.integers(1 << 30)))
        base = r.choice([-1, 1]) * r.uniform(0.9, 1.25)
        for k in range(int(len(ys) / (7.0 * o.size))):
            i = r.randrange(len(ys))
            a, l = base + r.gauss(0, 0.28) + (r.random() < 0.10) * r.uniform(-1, 1), 2 * o.size * r.uniform(4, 13)
            x, y, c = 2 * xs[i], 2 * ys[i], C[r.choice([1, 2, 2, 2, 3, 3, 4, 0])]
            b = r.uniform(-0.35, 0.35)
            P = [(x + math.cos(a + b * t) * l * t, y + math.sin(a + b * t) * l * t) for t in (-0.5, 0, 0.5)]
            d.line(P, fill=c, width=r.choice([1, 1, 2, 2, 3]))
        A = np.asarray(im.resize((o.w, o.h), Image.BOX)).astype(float)
        o.fill(M, A)

    def flat(o, M, ramp):
        """Shaded as with two or three pens: no soft passages."""
        C = [rgb(c) for c in RAMPS[ramp]]
        ys, xs = np.nonzero(M)
        if not len(ys):
            return
        o.fill(M, C[3] if ramp not in ("black",) else C[2])
        k = max(1, int(0.07 * (ys.max() - ys.min() + 1)))
        up = np.roll(np.roll(M, -k, 0), -k, 1)
        low = np.roll(np.roll(M, 2 * k, 0), 2 * k, 1)
        o.fill(M & ~up, C[1])
        o.fill(M & ~up & ((o.X + o.Y) % 2 == 0) & np.roll(np.roll(M, -2 * k, 0), -2 * k, 1) , C[2])
        o.fill(M & ~low & ((o.X - o.Y) % 4 == 0), C[4])

    def leopard(o, M, ramp, dark="#000000"):
        C = [rgb(c) for c in RAMPS[ramp]]
        o.fill(M, C[3])
        r = random.Random(int(o.s.integers(1 << 30)))
        T = np.zeros((o.h, o.w), bool)
        S = np.zeros((o.h, o.w), bool)
        p = max(14, o.h / 13)
        for j in range(int(o.h / p) + 2):
            for i in range(int(o.w / p) + 2):
                x, y, q = (i + 0.5 * (j % 2) + r.uniform(-0.2, 0.2)) * p, (j + r.uniform(-0.2, 0.2)) * p, r.uniform(0.26, 0.40) * p
                a, b = max(0, int(y - p)), max(0, int(x - p))
                Y, X = o.Y[a:a + int(2 * p), b:b + int(2 * p)], o.X[a:a + int(2 * p), b:b + int(2 * p)]
                if not X.size:
                    continue
                d, t = np.hypot(X - x, (Y - y) * 1.15), np.arctan2(Y - y, X - x)
                e = r.uniform(0, TAU)
                T[a:a + int(2 * p), b:b + int(2 * p)] |= (d < q) & (d > 0.5 * q) & (np.cos(t - e) < 0.72) & (np.cos(t - e - 2.4) < 0.9)
                S[a:a + int(2 * p), b:b + int(2 * p)] |= d <= 0.5 * q
        o.fill(M & S, C[1])
        o.fill(M & T, dark)

    def rainbow(o, M, run=True, wide=1.0, glit=True):
        q = (o.X + 0.6 * o.Y) / (o.w * wide) + (o.f / o.many if run else 0)
        c = hue(q)
        if glit:
            c = np.clip(c * (0.55 + 0.75 * o.grains(0.3))[..., None] + 255 * (o.grains(0.1) > 0.95)[..., None], 0, 255)
        o.fill(M, c)

    def gel(o, M, ramp, shine=True):
        """Glass with light in it: dark at its edge and foot, bright at the top, and a gloss."""
        C = np.array([rgb(c) for c in RAMPS[ramp]])
        ys, xs = np.nonzero(M)
        if not len(ys):
            return
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        D = np.clip(inside(M, max(4, int(0.16 * (y1 - y0)))), 0, 1)
        v = 0.30 + 0.38 * D ** 0.7 + 0.24 * (1 - (o.Y - y0) / (y1 - y0)) - 0.10 * (o.Y - y0) / (y1 - y0) + 0.05 * (BAYER[o.Y.astype(int) % 4, o.X.astype(int) % 4] - 0.5)
        v = np.clip(v, 0, 0.98) * 4.0
        i = v.astype(int)
        o.fill(M, C[i] + (C[np.minimum(i + 1, 5)] - C[i]) * (v - i)[..., None])
        if shine:
            d = 1 - np.hypot((o.X - x0 - 0.30 * (x1 - x0)) / (0.26 * (x1 - x0)), (o.Y - y0 - 0.20 * (y1 - y0)) / (0.15 * (y1 - y0)))
            o.fill(M & (d > 0), "#FFFFFF", np.clip(d, 0, 1) ** 0.8 * 0.85)

    def bevel(o, M, k=3, much=0.55):
        """Light on the upper edge, shade on the lower."""
        u = np.pad(M, k).astype(float)
        s = sum(u[k - i:u.shape[0] - k - i, k - i:u.shape[1] - k - i] for i in range(1, k + 1)) / k - sum(u[k + i:u.shape[0] - k + i or None, k + i:u.shape[1] - k + i or None] for i in range(1, k + 1)) / k
        o.fill(M & (s < 0), "#FFFFFF", np.clip(-s, 0, 1) * much)
        o.fill(M & (s > 0), "#000000", np.clip(s, 0, 1) * much * 0.8)

    def chrome(o, M, ramp="silver"):
        """A rail of metal: the light runs along it a little from frame to frame."""
        B = blur(M.astype(float), 2)
        gy, gx = np.gradient(B)
        a = np.arctan2(gy, gx)
        q = 0.50 + 0.34 * np.cos(a + 2.2) + 0.20 * np.cos(3 * a + (o.X + o.Y) / 19.0 + 0.9 * o.f) + 0.20 * (o.grains(0.5) - 0.5)
        C = np.array([rgb(c) for c in RAMPS[ramp]])
        v = np.clip(q, 0, 0.999) * 5
        i = v.astype(int)
        o.fill(M, C[i] + (C[np.minimum(i + 1, 5)] - C[i]) * (v - i)[..., None])

    def flames(o, M, tall, col="fire", only=None, fuel=None, lump=None):
        """Pixel fire that stands on M, tall points high; only: nowhere but there."""
        from . import bolts, flames as F, pixfire
        p = max(2, round((lump or 2.2) * o.size))
        h, w = -(-o.h // p), -(-o.w // p)
        grid = np.zeros((h * p, w * p), float)
        grid[:o.h, :o.w] = M
        B = grid.reshape(h, p, w, p).mean((1, 3)) > 0.45
        if fuel is not None:
            q = np.zeros((h * p, w * p), float)
            q[:o.h, :o.w] = fuel
            fuel = q.reshape(h, p, w, p).mean((1, 3))
        H = pixfire.heat(B, max(2, tall / p), int(o.s.integers(1 << 30)), o.f, o.many, fuel)
        C, on = pixfire.paint(H, [rgb(c) for c in F.HEAT.get(col, F.HEAT["fire"])], bolts.BAYER)
        up = lambda A: np.repeat(np.repeat(A, p, 0), p, 1)[:o.h, :o.w]
        C, on = up(C), up(on)
        o.fill(on if only is None else on & only, C)

    def sprite(o, what, x, y, tall, ramp, other="silver", turn=0.0, edge=None, pale="#F4F4F4", scratch=True):
        """A drawing (DRAWN) with its middle at x, y. edge: a line round it. -> where it is."""
        A = drawn(what, tall)
        k = tall / A.shape[0]
        H, W = A.shape[0] * k, A.shape[1] * k
        c, s = math.cos(turn), math.sin(turn)
        u, v = (o.X - x) * c + (o.Y - y) * s, -(o.X - x) * s + (o.Y - y) * c
        i, j = np.floor((u + W / 2) / k).astype(int), np.floor((v + H / 2) / k).astype(int)
        on = (i >= 0) & (j >= 0) & (i < A.shape[1]) & (j < A.shape[0])
        T = np.where(on, A[np.clip(j, 0, A.shape[0] - 1), np.clip(i, 0, A.shape[1] - 1)], ".")
        M = T != "."
        if edge:
            o.fill(grow(M, max(1, round(0.03 * tall))) & ~M, edge)
        C = RAMPS[ramp]
        for q, col in (("K", "#000000"), ("W", pale), ("g", "#8C8C96"), ("D", RAMPS[other][2] if other != ramp else C[1])):
            o.fill(T == q, col)
        if (T == "C").any():
            o.glitter(T == "C", ramp)
        if scratch and tall > 60:                                             # worn with a pen
            r = random.Random(int(o.s.integers(1 << 30)))
            im = Image.new("1", (o.w, o.h))
            d = ImageDraw.Draw(im)
            for _ in range(int(tall * 0.5)):
                a, b, l = x + r.uniform(-0.5, 0.5) * W, y + r.uniform(-0.5, 0.5) * H, tall * r.uniform(0.02, 0.07)
                t = 0.9 + r.gauss(0, 0.2)
                d.line([(a, b), (a + math.cos(t) * l, b + math.sin(t) * l)], fill=1)
            o.fill(np.asarray(im) & (T == "W") & ((u > 0.10 * W) | (v > 0.16 * H)), "#A8A8B4")
        return M

    def glow(o, M, c, r, much=1.0):
        """Neon round a shape."""
        B = np.clip(blur(grow(M, max(1, int(r * 0.35))).astype(float), max(1, int(r * 0.5))) * 1.35, 0, 1) * much
        o.fill(None, c, B)

    # -- what twinkles
    def star(o, x, y, r, c="#FFFFFF", tilt=0.0, much=1.0, x8=False):
        c = rgb(c) if isinstance(c, str) else c
        R = int(math.ceil(r))

        def dot(px, py, a):
            i, j = int(round(py)), int(round(px))
            if 0 <= i < o.h and 0 <= j < o.w and a > 0:
                o.px[i, j] += (c - o.px[i, j]) * min(1.0, a)
        for k in range(2 if x8 else 1):
            q = tilt + k * math.pi / 4
            l = r * (0.55 if k else 1.0)
            for u, v in ((math.cos(q), math.sin(q)), (-math.sin(q), math.cos(q))):
                for t in range(-R, R + 1):
                    if abs(t) <= l:
                        dot(x + u * t, y + v * t, much * (1 - abs(t) / (l + 1)) ** 0.9)
        if r >= 3:
            for u, v in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                dot(x + u, y + v, 0.55 * much)
            dot(x, y, 1.0)

    def twinkles(o, M, many, r=(2, 7), c="#FFFFFF", tilt=0.0, odd=0.15):
        """Stars that stand on M, each for a part of the loop only."""
        ys, xs = np.nonzero(M) if M is not None else (None, None)
        many = int(many * o.spark)
        if M is not None and not len(ys):
            return
        for k in range(many):
            a, b, s, q = o.s.integers(1 << 30), o.s.random() ** 2.2, o.s.integers(o.many), o.s.random()
            x, y = (xs[a % len(xs)], ys[a % len(ys)]) if M is not None else (a % o.w, (a // 7919) % o.h)
            d = (o.f - s) % o.many
            if d > max(1, o.many // 3):
                continue
            z = (r[0] + (r[1] - r[0]) * b) * (1.0 if d == 0 else 0.55)
            col = c[int(a) % len(c)] if isinstance(c, (list, tuple)) else c
            o.star(x, y, z, col, tilt + (math.pi / 4 if q < odd else 0), 1.0, z > 8)

    def flare(o, x, y, r, c="#FFFFFF", at=0):
        """A flash on metal that comes and goes."""
        d = (o.f - at) % o.many / o.many
        k = math.sin(math.pi * min(1, d * 1.5)) if d < 0.667 else 0
        if o.many < 4:
            k = (1.0, 0.45, 0.15)[(o.f - at) % 3]
        if k < 0.1:
            return
        R = r * (0.35 + 0.65 * k)
        D = np.hypot(o.X - x, o.Y - y)
        o.fill(D < R, c, np.clip(1 - D / (0.34 * R), 0, 1) * 0.95 * k + np.clip(1 - D / R, 0, 1) ** 2 * 0.30 * k)
        for i in range(4):
            o.star(x, y, R * (1.0 if i % 2 else 0.62), c, 0.35 + math.pi / 8 * i, k * (0.95 if i % 2 else 0.6))

    def done(o):
        """As a file of 256 colours has it: steps of shade, with a weave of points between them."""
        st = 17.0
        t = BAYER[o.Y.astype(int) % 4, o.X.astype(int) % 4][..., None] - 0.47
        return np.clip(np.floor((o.px + t * st * 0.9) / st + 0.5) * st, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- masks
def grow(M, r):
    """M, r points wider all round."""
    r = int(round(r))
    if r < 1:
        return M
    O = M.copy()
    for dy in range(-r, r + 1):
        k = int(math.sqrt((r + 0.35) ** 2 - dy * dy))
        a = _run(M, k)
        if dy >= 0:
            O[dy:] |= a[:a.shape[0] - dy]
        else:
            O[:dy] |= a[-dy:]
    return O


def _run(M, k):
    """Every row k points wider to both sides."""
    if k < 1:
        return M
    c = np.cumsum(np.pad(M, ((0, 0), (k + 1, k))).astype(np.int32), 1)
    return c[:, 2 * k + 1:] - c[:, :-2 * k - 1] > 0


def spread(inner, r, M):
    """How far each point of M lies from inner, 0 to 1 over the width of M."""
    out, N, far = np.ones(M.shape), inner.copy(), 0
    for i in range(1, r):
        G = grow(N, 1)
        new = G & ~N & M
        if not new.any():
            break
        out[new], far, N = i, i, G
    return np.where(M & ~inner, out / max(1, far), 0)


def inside(M, r):
    """How deep each point lies in M, up to r points: 0 to 1."""
    out, N = np.zeros(M.shape), M.copy()
    for i in range(1, r + 1):
        N = ~grow(~N, 1)
        out[N] = i
        if not N.any():
            break
    return out / r


def blur(A, r):
    for ax in (0, 1, 0, 1):
        q = np.cumsum(np.pad(A, [(r + 1, r) if a == ax else (0, 0) for a in (0, 1)], mode="constant"), axis=ax)
        n = A.shape[ax]
        A = (np.take(q, np.arange(n) + 2 * r + 1, ax) - np.take(q, np.arange(n), ax)) / (2 * r + 1)
    return A


def mask(w, h, rings, odd=True):
    """The points that lie in closed lines (even-odd: a line in a line is a hole)."""
    z = 3
    M = np.zeros((h * z, w * z), bool)
    for r in rings:
        if len(r) < 3:
            continue
        im = Image.new("1", (w * z, h * z))
        ImageDraw.Draw(im).polygon([(x * z, y * z) for x, y in r], fill=1)
        A = np.asarray(im)
        M = M ^ A if odd else M | A
    return M.reshape(h, z, w, z).sum((1, 3)) >= 5


@functools.lru_cache(maxsize=1)
def _own():
    import base64
    import json
    import zlib

    from .gif_fonts import DATA
    return json.loads(zlib.decompress(base64.b85decode("".join(DATA) if not isinstance(DATA, str) else DATA)))


@functools.lru_cache(maxsize=256)
def glyphs(text, key, heavy=0.0):
    """([the rings of a letter, 1 = a capital], how wide it all is)."""
    if key not in _own():
        from .bling import _glyphs
        return _glyphs(text, key, heavy)
    import pyclipper as pc
    F, x, out = _own()[key], 0.0, []
    for c in text:
        if c not in F["glyphs"] and c.swapcase() in F["glyphs"]:
            c = c.swapcase()
        if c not in F["glyphs"]:
            x += F["space"]
            continue
        adv, R = F["glyphs"][c]
        P = [[(r[k] * 10, r[k + 1] * 10) for k in range(0, len(r), 2)] for r in R]
        if P and heavy > 0.001:
            o = pc.PyclipperOffset(3, 20)
            o.AddPaths(P, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
            P = o.Execute(heavy * 4000)
        if P:
            out.append([[((x + a / 10) / 400, b / 4000 + 1) for a, b in r] for r in P])
        x += adv
    if not out:
        return [], 1.0
    a, b = min(u for g in out for r in g for u, _v in r), max(u for g in out for r in g for u, _v in r)
    return [[[(u - a, v) for u, v in r] for r in g] for g in out], b - a


def line(w, h, text, key, box, heavy=0.0, tilt=0.0, bounce=0.0, slant=0.0, seed=0, tall=1e9):
    """The letters of a line in a box, each as a mask, and the box that they fill. bounce: how far they stand out of line."""
    G, wide = glyphs(text, key, heavy)
    if not G:
        return [], box
    x0, y0, x1, y1 = box
    lo = min(y for g in G for r in g for _x, y in r)
    hi = max(y for g in G for r in g for _x, y in r)
    k = min((x1 - x0) / wide, (y1 - y0) / (hi - lo), tall)
    cx, cy, r_, out, B = (x0 + x1) / 2, (y0 + y1) / 2, random.Random(seed), [], []
    c, s = math.cos(tilt), math.sin(tilt)
    for g in G:
        X = [x for r in g for x, _y in r]
        mx, my = (min(X) + max(X)) / 2, (lo + hi) / 2
        a, d, z = bounce * r_.uniform(-0.16, 0.16), bounce * r_.uniform(-0.07, 0.07), 1 + bounce * r_.uniform(-0.05, 0.10)
        R = []
        for r in g:
            q = []
            for x, y in r:
                u, v = (x - mx) * z, (y - my) * z
                u, v = u * math.cos(a) - v * math.sin(a) + mx, u * math.sin(a) + v * math.cos(a) + my + d
                u, v = (u - wide / 2 - slant * (v - my)) * k, (v - (lo + hi) / 2) * k
                q.append((cx + u * c - v * s, cy + u * s + v * c))
            R.append(q)
        M = mask(w, h, R, True)
        if M.any():
            out.append(M)
    for M in out:
        ys, xs = np.nonzero(M)
        B.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    return out, (min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)) if B else box


# ---------------------------------------------------------------- drawn point by point (left half; the right one is its mirror, but for what is told after it)
#        K black, W white, g a shade, C the colour, D the other one
DRAWN = {
    "skull": ([".....KKKKKK", "...KKWWWWWW", "..KWWWWWWWW", ".KWWWWWWWWW", ".KWWWWWWWWW", "KWWWWWWWWWW", "KWWKKKKWWWW", "KWKKKKKKWWW", "KWKKKKKKWWW", "KWKKKKKKWWK", "KgWKKKKWWWK", ".KgWWWWWWKK", "..KKgWWWWWW", "....KWWWWWW", "....KWKWKWK", "....KWKWKWK", "....KgKgKgK", ".....KKKKKK"],
              {(4, 14): "K", (5, 15): "K", (3, 15): "K", (7, 5): "C", (7, 16): "C", (8, 5): "C", (8, 16): "C", (2, 15): "K", (6, 14): "K", (4, 16): "g"}),
    "crossed": (["....KKKKKKK", "..KKWWWWWWW", ".KWWWWWWWWW", ".KWWWWWWWWW", "KWWWWWWWWWW", "KWKWWWKWWWW", "KWWKWKWWWWW", "KWWWKWWWWWW", "KWWKWKWWWWW", "KWKWWWKWWWK", "KgWWWWWWWKK", ".KgWWWWWWWW", ".KKKWKWKWKW", "..KKKKKKKKK", "..KgWKWKWKW", "...KKgWWWWW", ".....KKKKKK"],
                {(1, 6): "K", (2, 7): "K", (3, 6): "K", (3, 7): "g", (10, 17): "C", (11, 17): "C", (12, 18): "C", (10, 18): "C"}),
    "bunny": (["...KKK....", "..KWWWK...", "..KWCWK...", "..KWCWK...", "..KWCWK...", "..KWCWWK..", "..KWWWWKKK", "..KWWWWWWW", ".KWWWWWWWW", "KWWWWWWWWW", "KWWKWKWWWW", "KWWWKWWWWW", "KWWKWKWWWK", "KCCWWWWWWW", "KCCWKWKWKW", ".KgKKKKKKK", "..KgKWKWKW", "...KKKKKKK"],
              {(1, 14): ".", (1, 15): ".", (0, 14): ".", (0, 15): ".", (0, 16): ".", (2, 13): ".", (1, 16): ".", (2, 14): "K", (2, 15): "K", (2, 16): "K", (2, 17): ".", (1, 17): ".", (10, 13): "W", (10, 14): "K", (10, 15): "K", (10, 16): "W", (11, 13): "K", (11, 14): "K", (11, 15): "K", (11, 16): "K", (12, 13): "W", (12, 14): "K", (12, 15): "K", (12, 16): "W"}),
    "hearted": ([".KK...KK...", "KCCK.KCCK..", "KCWCKCCCK..", "KCWCCCCDK..", "KCCCCCCDK..", ".KCCCCDK...", "..KCCDK....", "...KDK.....", "....K......"], None),
    "bat": (["....K.....", "....KK...K", "..KKKK..KK", ".KKKKKKKKK", "KKKKKKKKCK", "KKKKKKKKKK", "KK.KKKKKKK", "K...K.KKKK", ".......KKK", "........KK", ".........K"], {}),
    "cross": (["....KKK", "....KCC", "....KCC", "KKKKKCC", "KDCCCCC", "KKKKKCC", "....KCC", "....KCC", "....KCC", "....KDC", "....KKK"], {}),
}


@functools.lru_cache(maxsize=64)
def drawn(what, tall, flip=False):
    """(one letter for every point, its height about `tall`): made larger the way emulators do it, corner by corner, so that it stays a drawing."""
    half, own = DRAWN[what]
    A = np.array([list(r) for r in half])
    if own is not None:
        A = np.concatenate([A, A[:, ::-1]], 1)
        for (j, i), c in own.items():
            if j < A.shape[0] and i < A.shape[1]:
                A[j, i] = c
    A = np.pad(A, 1, constant_values=".")
    while A.shape[0] * 1.5 < tall:
        P = np.pad(A, 1, mode="edge")
        a, b, c, d, e = P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2], P[2:, 1:-1], A
        B = np.empty((A.shape[0] * 2, A.shape[1] * 2), A.dtype)
        B[::2, ::2] = np.where((c == a) & (c != d) & (a != b), a, e)
        B[::2, 1::2] = np.where((a == b) & (a != c) & (b != d), b, e)
        B[1::2, ::2] = np.where((d == c) & (d != b) & (c != a), c, e)
        B[1::2, 1::2] = np.where((b == d) & (b != a) & (d != c), d, e)
        A = B
    return A[:, ::-1] if flip else A


# ---------------------------------------------------------------- pictures: [(the lines of a part, what part it is)], 1 = half of their size
def _ell(x, y, a, b, n=48, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    return [(x + a * math.cos(TAU * i / n) * c - b * math.sin(TAU * i / n) * s, y + a * math.cos(TAU * i / n) * s + b * math.sin(TAU * i / n) * c) for i in range(n)]


def _heart(x=0.0, y=0.0, r=1.0, n=90, turn=0.0):
    c, s, P = math.cos(turn), math.sin(turn), []
    for i in range(n):
        t = TAU * i / n
        u, v = math.sin(t) ** 3 * r, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 15.5 * r - 0.06 * r
        P.append((x + u * c - v * s, y + u * s + v * c))
    return P


def _star(x=0.0, y=0.0, r=1.0, n=5, deep=0.46, turn=-math.pi / 2):
    return [(x + r * (1 if i % 2 == 0 else deep) * math.cos(turn + math.pi * i / n), y + r * (1 if i % 2 == 0 else deep) * math.sin(turn + math.pi * i / n)) for i in range(2 * n)]


def _both(P):
    return [P, [(-x, y) for x, y in P]]


def _curve(pts, n=14):
    """A soft closed line through points."""
    out, m = [], len(pts)
    for i in range(m):
        a, b, c, d = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out


def _band(P, r):
    """A stroke along points, r thick on each side."""
    A, B = [], []
    for i, (x, y) in enumerate(P):
        (a, b), (c, d) = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        l = math.hypot(c - a, d - b) or 1
        A.append((x - (d - b) / l * r, y + (c - a) / l * r))
        B.append((x + (d - b) / l * r, y - (c - a) / l * r))
    return A + B[::-1]


def pictures():
    up = _curve([(0.05, -0.05), (0.30, -0.62), (0.72, -0.98), (0.98, -0.86), (0.96, -0.46), (0.66, -0.06), (0.28, 0.06)])
    low = _curve([(0.05, 0.04), (0.42, 0.06), (0.74, 0.22), (0.76, 0.56), (0.54, 0.86), (0.30, 0.74), (0.10, 0.34)])
    lips = [(-1.0, -0.02), (-0.62, -0.34), (-0.26, -0.50), (0.0, -0.36), (0.26, -0.50), (0.62, -0.34), (1.0, -0.02), (0.60, 0.36), (0.0, 0.56), (-0.60, 0.36)]
    mouth = [(-0.82, -0.02), (-0.40, -0.10), (0.0, -0.05), (0.40, -0.10), (0.82, -0.02), (0.40, 0.08), (0.0, 0.11), (-0.40, 0.08)]
    bow = _curve([(0.10, -0.08), (0.52, -0.52), (0.92, -0.58), (0.98, -0.10), (0.94, 0.38), (0.54, 0.36), (0.10, 0.10)])
    tail = [(0.06, 0.06), (0.52, 0.86), (0.34, 0.80), (0.20, 0.98), (-0.02, 0.16)]
    skull = _curve([(-0.50, 0.34), (-0.84, 0.06), (-0.86, -0.42), (-0.46, -0.86), (0.0, -0.96), (0.46, -0.86), (0.86, -0.42), (0.84, 0.06), (0.50, 0.34), (0.46, 0.78), (0.0, 0.88), (-0.46, 0.78)])
    crown = [(-0.90, 0.60), (-1.0, -0.42), (-0.48, 0.02), (0.0, -0.72), (0.48, 0.02), (1.0, -0.42), (0.90, 0.60)]
    gem = [(-0.60, -0.62), (0.60, -0.62), (1.0, -0.18), (0.0, 0.92), (-1.0, -0.18)]
    cat = _curve([(-0.78, 0.10), (-0.84, -0.90), (-0.36, -0.58), (0.0, -0.62), (0.36, -0.58), (0.84, -0.90), (0.78, 0.10), (0.58, 0.58), (0.0, 0.84), (-0.58, 0.58)], 10)
    ring = [_ell(0, 0, 1, 1, 90), _ell(0, 0, 0.78, 0.78, 90)]
    stem = lambda x: _band([(x, 0.24), (x * 0.6 + 0.10, -0.30), (0.22, -0.86)], 0.035)
    flame = _curve([(0.0, 0.95), (-0.58, 0.70), (-0.66, 0.16), (-0.34, -0.22), (-0.30, -0.02), (-0.10, -0.42), (0.02, -0.98), (0.34, -0.46), (0.40, -0.10), (0.56, -0.26), (0.68, 0.24), (0.54, 0.74)])
    return {
        "heart": [([_heart()], "main")],
        "star": [([_star()], "main")],
        "butterfly": [(_both(up), "wing"), (_both(low), "wing"), (_both(_ell(0.78, -0.72, 0.09, 0.09)) + _both(_ell(0.56, 0.60, 0.08, 0.08)), "spot"), ([_ell(0, 0.08, 0.075, 0.52)], "dark"), (_both(_band([(0.02, -0.40), (0.12, -0.72), (0.26, -0.92), (0.36, -0.90)], 0.022)), "dark")],
        "lips": [([_curve(lips)], "main"), ([_curve(mouth)], "dark"), (_both(_ell(0.34, 0.27, 0.20, 0.05, turn=-0.3)), "shine")],
        "bow": [(_both(tail), "deep"), (_both(bow), "main"), (_both(_band([(0.18, 0.0), (0.46, -0.10), (0.72, -0.20)], 0.022)) + _both(_band([(0.18, 0.04), (0.46, 0.10), (0.70, 0.16)], 0.022)), "dark"), ([_ell(0, 0, 0.18, 0.20)], "deep")],
        "skull": [([skull], "pale"), (_both(_ell(0.38, -0.16, 0.24, 0.27)) + [[(0.0, 0.14), (0.10, 0.34), (-0.10, 0.34)]] + [_band([(x, 0.52), (x, 0.86)], 0.022) for x in (-0.26, -0.09, 0.09, 0.26)], "dark"), ([[(x * 0.44 + 0.50, y * 0.44 - 0.86) for x, y in q] for q in _both(bow)], "main"), ([_ell(0.50, -0.86, 0.09, 0.09)], "deep")],
        "crown": [([crown], "main"), ([[(-0.90, 0.60), (0.90, 0.60), (0.88, 0.84), (-0.88, 0.84)]], "deep"), ([_ell(x, y, 0.10, 0.10) for x, y in ((-1.0, -0.50), (0, -0.82), (1.0, -0.50))], "spot"), ([_ell(x, 0.72, 0.075, 0.075) for x in (-0.6, -0.3, 0, 0.3, 0.6)], "spot")],
        "diamond": [([gem], "main"), ([_band(q, 0.018) for q in ([(-1.0, -0.18), (1.0, -0.18)], [(-0.60, -0.62), (-0.34, -0.18), (0, 0.92)], [(0.60, -0.62), (0.34, -0.18), (0, 0.92)], [(-0.34, -0.18), (0, -0.62), (0.34, -0.18)])], "shine")],
        "peace": [(ring + [], "main"), ([_band([(0, -0.9), (0, 0.9)], 0.105), _band([(0, 0.0), (0.62, 0.62)], 0.105), _band([(0, 0.0), (-0.62, 0.62)], 0.105)], "main+")],
        "cherries": [([stem(-0.42), stem(0.50)], "leaf"), ([_curve([(0.22, -0.86), (0.52, -1.0), (0.92, -0.78), (0.56, -0.62)])], "leaf"), ([_ell(-0.46, 0.50, 0.42, 0.42), _ell(0.48, 0.54, 0.42, 0.42)], "main"), ([_ell(-0.62, 0.34, 0.10, 0.07, turn=-0.7), _ell(0.32, 0.38, 0.10, 0.07, turn=-0.7)], "shine")],
        "cat": [([cat], "main"), (_both(_curve([(0.16, 0.04), (0.34, -0.16), (0.58, -0.14), (0.44, 0.08)])), "dark"), ([[(-0.08, 0.28), (0.08, 0.28), (0.0, 0.38)]], "spot")],
        "flame": [([flame], "main"), ([[(x * 0.55, y * 0.55 + 0.38) for x, y in flame]], "spot")],
        "moon": [([[(math.cos(a) * 0.95, math.sin(a) * 0.95) for a in np.linspace(0.7, TAU - 0.7, 60)] + [(0.34 + 0.72 * math.cos(a), 0.72 * math.sin(a)) for a in np.linspace(TAU - 1.02, 1.02, 50)]], "main")],
        "broken": [([[(x, y) for x, y in _heart() if x < 0.02] + [(0.10, 0.92), (-0.10, 0.55), (0.12, 0.28), (-0.12, -0.02), (0.10, -0.30), (0.0, -0.55)]][0:1], "main"), ([[(x + 0.10, y) for x, y in _heart() if x > -0.02][::-1] + [(0.10, -0.55), (0.20, -0.30), (-0.02, -0.02), (0.22, 0.28), (0.0, 0.55), (0.20, 0.92)]], "main"), ([_band([(-0.72 + 0.12 * i, -0.20 + 0.10 * i - 0.10), (-0.60 + 0.12 * i, -0.20 + 0.10 * i + 0.10)], 0.022) for i in range(4)] + [_band([(-0.74, -0.24), (-0.22, 0.20)], 0.022)], "dark")],
        "coffin": [([[(-0.34, -0.96), (0.34, -0.96), (0.66, -0.42), (0.32, 0.96), (-0.32, 0.96), (-0.66, -0.42)]], "main"), ([_band([(0, -0.62), (0, 0.34)], 0.07), _band([(-0.28, -0.30), (0.28, -0.30)], 0.07)], "dark")],
        "bat": [([_curve([(0.0, -0.10), (0.10, -0.34), (0.16, -0.12), (0.46, -0.36), (1.0, -0.30), (0.78, -0.02), (0.72, 0.22), (0.52, 0.10), (0.34, 0.28), (0.16, 0.20), (0.0, 0.50), (-0.16, 0.20), (-0.34, 0.28), (-0.52, 0.10), (-0.72, 0.22), (-0.78, -0.02), (-1.0, -0.30), (-0.46, -0.36), (-0.16, -0.12), (-0.10, -0.34)], 8)], "main")],
        "bolt": [([[(0.20, -1.0), (-0.56, 0.12), (-0.08, 0.12), (-0.26, 1.0), (0.58, -0.22), (0.08, -0.22), (0.44, -1.0)]], "main")],
        "dice": [([[(-0.95, -0.44), (0.0, -0.92), (0.95, -0.44), (0.0, 0.04)]], "pale"), ([[(-0.95, -0.40), (-0.03, 0.07), (-0.03, 0.96), (-0.95, 0.48)]], "main"), ([[(0.95, -0.40), (0.03, 0.07), (0.03, 0.96), (0.95, 0.48)]], "deep"), ([_ell(x, y, 0.13, 0.075) for x, y in ((0, -0.44),)] + [_ell(x, y, 0.085, 0.12) for x, y in ((-0.70, 0.02), (-0.49, 0.28), (-0.28, 0.54), (0.30, 0.34), (0.68, 0.16), (0.30, 0.66), (0.68, 0.46))], "shine")],
        "spade": [([[(x, -y) for x, y in _heart(0, 0.08, 0.86)], [(0.0, 0.10), (0.30, 0.96), (-0.30, 0.96)]], "main+")],
        "flower": [([_ell(0.56 * math.cos(TAU * i / 5 - 1.57), 0.56 * math.sin(TAU * i / 5 - 1.57), 0.43, 0.43) for i in range(5)], "main+"), ([_ell(0, 0, 0.28, 0.28)], "spot")],
    }


PICS = pictures()
NAMES = {"talker": "Talking skull", "reaper": "Hooded reaper", "crossed": "Stitched face", "bunny": "Stitched bunny", "broken": "Broken heart", "coffin": "Coffin", "bat": "Bat", "bolt": "Lightning bolt", "dice": "Dice", "spade": "Spade", "heart": "Heart", "star": "Star", "butterfly": "Butterfly", "lips": "Lips", "bow": "Bow", "skull": "Skull and bones", "crown": "Crown", "diamond": "Diamond", "peace": "Peace sign", "cherries": "Cherries", "cat": "Cat", "flame": "Flame", "moon": "Moon and star", "flower": "Flower"}


def shape(w, h, what, x, y, r, turn=0.0):
    """A picture at a place: [(mask, part)], and all of it as one mask."""
    c, s, out, A = math.cos(turn) * r, math.sin(turn) * r, [], np.zeros((h, w), bool)
    for rings, part in PICS[what]:
        M = mask(w, h, [[(x + a * c - b * s, y + a * s + b * c) for a, b in q] for q in rings], not part.endswith("+") and part not in ("leaf", "deep", "dark", "wing"))
        out.append((M, part.rstrip("+")))
        A |= M
    if what == "peace":
        out = [(out[0][0] | out[1][0], "main")]
    return out, A
