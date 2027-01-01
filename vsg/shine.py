"""Light on and round the bling lettering, in pictures and in videos: big flares on the metal, a light that runs along the edges of the letters, glitter in the air.
A picture gets flat shapes, a video light that is added to its frames. Nothing here flashes: every light swells and fades within seconds."""
import functools
import math
import random

import numpy as np

from . import params
from .core import Shape, mix
from .overprint import SC

TAU = math.tau
KINDS = {"auto": "Random", "none": "Only the sparkle of the stones", "flares": "Big flares", "run": "Light runs along the edges", "dust": "Glitter in the air", "all": "All of it"}


def plan(doc, own, kind, warm, stone):
    """What shines on a design: places on its edges, ways along them, grains in the air; all in the measures of the page."""
    if kind not in ("flares", "run", "dust", "all") or not (doc.fronts or doc.lit):
        return None
    g = random.Random(f"shine{own}")
    W, H, m = doc.width, doc.height, min(doc.width, doc.height)
    lines = doc.fronts or doc.lit
    ways = []
    for F, h in lines:
        for q in F:
            P = np.array(q, float) / SC
            step = np.hypot(*(np.roll(P, -1, 0) - P).T)
            if step.sum() > 1.6 * h:
                ways.append((P, np.r_[0, np.cumsum(step)], float(min(h, 0.42 * m))))
    d = dict(warm=warm, stone=stone, flares=[], run=[], dust=[], m=m, W=W, H=H)
    if kind in ("flares", "all") and ways:
        x0, x1 = min(w[0][:, 0].min() for w in ways), max(w[0][:, 0].max() for w in ways)
        spots = []
        n = 4 if kind == "flares" else 3
        for i in range(n):                                                    # one to every part of the word, on its upper edge for the most part
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            P, _s, h = g.choice(ways) if len(ways) < 3 else ways[(i * 2 + g.randrange(2)) % len(ways)]
            K = P[(P[:, 0] >= a) & (P[:, 0] <= b)]
            if len(K):
                x, y = min(K.tolist(), key=lambda q: q[1] - 0.8 * h * g.random())
                spots.append((x, y))
        g.shuffle(spots)
        for i, (x, y) in enumerate(spots):
            d["flares"].append((x, y, m * float(params.get().bd_ray) * (0.30 if i == 0 else g.uniform(0.14, 0.22)), i / max(1, len(spots)), g.uniform(-0.12, 0.12)))
    if kind in ("run", "all") and ways:
        long = max(w[1][-1] for w in ways)
        for P, S, h in ways:
            if S[-1] < 0.12 * long:
                continue
            n = max(1, round(S[-1] / (6.5 * h)))
            for i in range(n):
                d["run"].append((P, S, h, i / n + g.uniform(-0.1, 0.1) / n))
    if kind in ("dust", "all"):
        for _ in range(150 if kind == "dust" else 100):
            d["dust"].append((g.random(), g.random(), g.choice([0.0035, 0.005, 0.007, 0.011]) * g.uniform(0.8, 1.3), g.random(), g.choice([1, 1, 1, 2]), g.uniform(0.004, 0.018), g.random() < 0.62))
    return d


def _on(P, S, s):
    s = s % S[-1]
    i = min(len(P) - 1, int(np.searchsorted(S, s, "right")) - 1)
    f = (s - S[i]) / max(1e-6, S[i + 1] - S[i])
    a, b = P[i], P[(i + 1) % len(P)]
    return float(a[0] + (b[0] - a[0]) * f), float(a[1] + (b[1] - a[1]) * f)


# ---------------------------------------------------------------- a picture
def _star(x, y, r, thin=0.035, turn=0.0, n=4):
    out = []
    for i in range(2 * n):
        k = r if i % 2 == 0 else r * thin
        out.append((x + k * math.cos(turn + math.pi * i / n), y + k * math.sin(turn + math.pi * i / n)))
    return out


def _disc(x, y, r, n=20):
    return [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


def shapes(d):
    """[(the layer it goes on, [Shape])]"""
    from .bling import _to_path
    put = lambda L, R, c: L.append(Shape(_to_path([[(int(a * SC), int(b * SC)) for a, b in r] for r in R]), fill=c))
    back, top = [], []
    warm, white = d["warm"], "#FFFFFF"
    by = {}
    for a, b, q, own, _n, _s, metal in d["dust"]:
        x, y, r = a * d["W"], b * d["H"], q * d["m"]
        far = own < 0.75
        c = mix(warm if metal else d["stone"][4], white, 0.35 * own)
        by.setdefault((far, c if not far else mix(c, d["stone"][1], 0.25)), []).append(_star(x, y, 1.6 * r, 0.16, 0.0) if own > 0.35 else _star(x, y, 0.75 * r, 0.62, own * 3, 3))
    for (far, c), R in by.items():
        put(back if far else top, R, c)
    for P, S, h, a in d["run"]:                                               # a string of light, small at its end
        n, B, C = 120 if params.get().word_set >= 43 else 26, [], []           # (so close that it is one streak of light, not a string of pearls)
        for i in range(n):
            f = i / (n - 1)
            x, y = _on(P, S, a * S[-1] + 1.9 * h * f)
            r = 0.019 * h * (0.18 + 0.82 * f ** 1.6) if n < 99 else 0.0125 * h * (0.05 + 0.95 * f ** 1.8)
            B.append(_disc(x, y, r, 10))
            C.append(_disc(x, y, 0.55 * r, 8))
        if n > 99:                                                            # one ribbon, to a point at its end
            way = [_on(P, S, a * S[-1] + 1.9 * h * i / (n - 1)) for i in range(n)]
            for q, c in ((1.0, warm), (0.55, white)):
                U, V = [], []
                for i, (u, v) in enumerate(way):
                    (ax, ay), (bx, by) = way[max(0, i - 1)], way[min(n - 1, i + 1)]
                    e, z = math.hypot(bx - ax, by - ay) or 1, q * 0.0135 * h * (0.04 + 0.96 * (i / (n - 1)) ** 1.8)
                    U.append((u - (by - ay) / e * z, v + (bx - ax) / e * z))
                    V.append((u + (by - ay) / e * z, v - (bx - ax) / e * z))
                put(top, [U + V[::-1]], c)
        else:
            put(top, B, warm)
            put(top, C, white)
        put(top, [_star(x, y, 0.20 * h, 0.07)], warm)
        put(top, [_star(x, y, 0.15 * h, 0.07), _star(x, y, 0.07 * h, 0.16, math.pi / 4)], white)
    for x, y, r, _a, turn in d["flares"]:
        put(top, [_star(x, y, 0.42 * r, 0.05, turn + math.pi / 4)], warm)
        put(top, [_star(x, y, r, 0.026, turn)], warm)
        put(top, [_star(x, y, 0.86 * r, 0.020, turn), _star(x, y, 0.30 * r, 0.05, turn + math.pi / 4), _disc(x, y, 0.036 * r)], white)
    return [("Wall", back), ("Sparkle", top)]


# ---------------------------------------------------------------- a video
@functools.lru_cache(maxsize=24)
def _light(k, turn=0.0):
    """A flare, 2 k + 1 points across, 0..1: long thin rays, short ones between them, a soft round glow."""
    y, x = np.mgrid[-k:k + 1, -k:k + 1].astype(np.float32) / k
    c, s = math.cos(turn), math.sin(turn)
    x, y = x * c + y * s, -x * s + y * c
    d = np.hypot(x, y)
    ray = lambda a, b, l, w: np.exp(-np.abs(b) / (w * (0.10 + np.clip(1 - np.abs(a) / l, 0, 1)))) * np.clip(1 - np.abs(a) / l, 0, 1) ** 1.5
    u, v = (x + y) * 0.7071, (x - y) * 0.7071
    q = ray(x, y, 1.0, 0.011) + ray(y, x, 0.78, 0.011) + 0.7 * (ray(u, v, 0.34, 0.012) + ray(v, u, 0.34, 0.012))
    q += 1.1 * np.exp(-(d / 0.045) ** 2) + 0.34 * np.exp(-(d / 0.16) ** 2) + 0.10 * np.exp(-(d / 0.42) ** 2)
    return (np.clip(q, 0, 1.6) * np.clip((1 - d) * 5, 0, 1)).astype(np.float32)


@functools.lru_cache(maxsize=48)
def _soft(k):
    """A round glow with a bright middle."""
    y, x = np.mgrid[-k:k + 1, -k:k + 1].astype(np.float32) / k
    d = np.hypot(x, y)
    return ((np.exp(-(d / 0.20) ** 2) + 0.40 * np.exp(-(d / 0.48) ** 2)) * np.clip((1 - d) * 3, 0, 1)).astype(np.float32)


def _add(img, x, y, k, L, c):
    """Light added to a frame; it never gets more than white."""
    H, W = img.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x - k), max(0, y - k), min(W, x + k + 1), min(H, y + k + 1)
    if x0 >= x1 or y0 >= y1:
        return
    s = L[y0 - y + k:y1 - y + k, x0 - x + k:x1 - x + k, None]
    v = img[y0:y1, x0:x1]
    f = v.astype(np.float32)
    s = np.minimum(1.0, s * c[3])
    v[:] = (f + (255 - f) * s * np.array(c[:3], np.float32)).astype(np.uint8)


def draw(img, d, k, t, secs, at, much=1.0, turn=None):
    """On a frame that shows k points for every unit of the page. at(x, y): where a place of the letters (in points) is on it."""
    from .core import hex_to_rgb
    from .bling import glow_at
    H, W = img.shape[:2]
    m = min(H, W)
    warm = np.array(hex_to_rgb(d["warm"]), float) / 255
    tint = tuple(0.45 + 0.55 * warm)
    at = at or (lambda x, y: (x, y))
    if d["dust"]:
        P = [[], []]
        for a, b, q, own, n, s, metal in d["dust"]:
            n = n * max(1, round(secs / 9))
            y = (b + n * t) % 1.0
            x = a + s * math.sin(TAU * (max(1, round(secs / 4)) * t + own))
            c = 0.5 + 0.5 * math.cos(TAU * (max(1, round(secs / (1.8 + 1.4 * own))) * t + own * 7))
            e = min(1.0, 12 * y, 12 * (1 - y))
            P[metal].append((x * W, y * 1.06 * H - 0.03 * H, max(2.5, 2.1 * q * m * (0.7 + 0.6 * c)), (0.22 + 0.78 * c ** 3) * e))
        glow_at(img, P[1], [255 * (0.35 + 0.65 * v) for v in warm])
        glow_at(img, P[0], hex_to_rgb(mix(d["stone"][4], "#FFFFFF", 0.4)))
    if much < 0.03:
        return img
    for no, (P, S, h, a) in enumerate(d["run"]):
        laps = max(1, round(secs * 1.15 * h / S[-1]))
        s = (a + laps * t * (1 if no % 2 == 0 or len(d["run"]) < 3 else 1)) * S[-1]
        q = []
        for i in range(30):
            f = i / 29
            x, y = at(*(k * v for v in _on(P, S, s - 1.25 * h * (1 - f) ** 1.2)))
            q.append((x, y, max(2.0, k * h * (0.045 + 0.085 * f)), much * f ** 1.3))
        for x, y, r, c in q:
            r = max(3, int(r))
            _add(img, x, y, r, _soft(r), (*tint, 0.42 * c))
        x, y = q[-1][:2]
        r = max(4, int(k * h * 0.42))
        _add(img, x, y, r, _light(r), (*tint, 0.95 * much))
    n = max(1, round(secs / 4.5))
    for x, y, r, a, lean in d["flares"]:
        q = (n * t + a) % 1.0
        c = math.sin(math.pi * min(1.0, q / 0.62)) ** 2 if q < 0.62 else 0.0      # it swells and fades, one after the other
        if c < 0.02:
            continue
        x, y = at(k * x, k * y)
        z = max(8, int(k * r * 1.25))
        z -= z % 2
        L = _light(z, round(lean, 2))
        _add(img, x, y, z, L, (*tint, 1.15 * c * much))
    return img
