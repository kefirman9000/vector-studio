"""Picture effects for videos: they move the finished picture, so every design can have them, also the ones that stand still.

Each is worked out from the picture and the loop time alone and comes back to where it began, so the clip loops."""
import math

EFFECTS = {"none": "None (the design's own motion)", "windows": "Frozen computer (the design smears over the screen in windows)", "zoom": "Endless zoom (the design inside itself)", "kaleido": "Turning kaleidoscope", "swirl": "Swirl and back",
           "water": "Water rings", "liquid": "Slow liquid", "hue": "Colors go round", "dither": "Dither wave (a band of pixels passes over)", "pixels": "Builds up from big pixels", "strips": "Sliding strips", "tiles": "Turning tiles",
           "echo": "Echo trail (copies follow the zoom)", "tv": "Old tube screen"}
WORDS = {"windows": ("Retro Computer Window Trail", ["retro computer", "glitch", "window", "y2k"]), "zoom": ("Infinite Zoom", ["infinite zoom", "endless", "droste", "hypnotic"]), "kaleido": ("Kaleidoscope", ["kaleidoscope", "mandala", "symmetry", "psychedelic"]),
         "swirl": ("Swirling", ["swirl", "vortex", "twist", "hypnotic"]), "water": ("Water Ripple", ["ripple", "water", "waves", "rings"]), "liquid": ("Liquid Motion", ["liquid", "fluid", "flowing", "distortion"]), "hue": ("Color Cycling", ["color change", "rainbow", "color cycle", "psychedelic"]),
         "dither": ("Dither Wave", ["dither", "pixel", "bitmap", "retro"]), "pixels": ("Pixel Transition", ["pixelated", "mosaic", "8 bit", "transition"]), "strips": ("Sliding Strips", ["strips", "slide", "transition", "motion graphics"]),
         "tiles": ("Flipping Tiles", ["tiles", "flip", "mosaic", "motion graphics"]), "echo": ("Echo Zoom", ["echo", "trail", "zoom", "psychedelic"]), "tv": ("Old TV Screen", ["crt", "vhs", "old tv", "scanlines", "retro"])}
TAU = math.tau
_G = {}


def _grid(h, w):
    """Where every pixel lies: x, y, and seen from the middle: dx, dy, far, angle."""
    import numpy as np
    if (h, w) not in _G:
        _G.clear()
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        dx, dy = x - (w - 1) / 2, y - (h - 1) / 2
        _G[(h, w)] = x, y, dx, dy, np.hypot(dx, dy), np.arctan2(dy, dx)
    return _G[(h, w)]


def _n(secs, period):
    return max(1, round(secs / period))


def _ease(f):
    f = min(1.0, max(0.0, f))
    return f * f * f * (f * (f * 6 - 15) + 10)


def _take(a, x, y):
    import cv2
    return cv2.remap(a, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def _spin(a, deg):
    """The colours turned round the wheel; greys stay as they are."""
    import cv2
    import numpy as np
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    M = np.array([[0.299 + 0.701 * c + 0.168 * s, 0.587 - 0.587 * c + 0.330 * s, 0.114 - 0.114 * c - 0.497 * s],
                  [0.299 - 0.299 * c - 0.328 * s, 0.587 + 0.413 * c + 0.035 * s, 0.114 - 0.114 * c + 0.292 * s],
                  [0.299 - 0.300 * c + 1.250 * s, 0.587 - 0.588 * c - 1.050 * s, 0.114 + 0.886 * c - 0.203 * s]], np.float32)
    return cv2.transform(a, M)


def _zoom(a, t, secs, echo=False):
    import cv2
    h, w = a.shape[:2]
    n = _n(secs, 5)
    f = (t * n) % 1.0
    if echo:                                                                  # copies in other colours, one inside the other
        q, L = 1.32, 9
        turn = int(t * n)
        out = a.copy()
        for k in range(-1, L):
            s = q ** (f - k)
            if s > 1.45:
                continue
            tw, th = max(2, round(w * s)), max(2, round(h * s))
            b = cv2.resize(_spin(a, 40.0 * ((k - turn) % 9)), (tw, th), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
            _paste(out, b, (w - tw) // 2, (h - th) // 2)
        return out
    out = None
    for k in range(6):
        s = 3.0 ** (f - k)
        if s * w < 4:
            break
        M = cv2.getRotationMatrix2D(((w - 1) / 2, (h - 1) / 2), 0, s)
        if out is None:
            out = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR)
            continue
        tw, th = max(2, round(w * s)), max(2, round(h * s))
        e = max(1, round(tw * 0.018))
        x, y = (w - tw) // 2, (h - th) // 2
        x0, y0, x1, y1 = max(0, x - e), max(0, y - e), min(w, x + tw + e), min(h, y + th + e)
        d = e * 2
        sh = out[min(h, y0 + d):min(h, y1 + d), min(w, x0 + d):min(w, x1 + d)]
        sh[:] = (sh * 0.55).astype(sh.dtype)
        out[y0:y1, x0:x1] = (250, 247, 240)
        _paste(out, cv2.resize(a, (tw, th), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR), x, y)
    return out


def _paste(out, b, x, y):
    h, w = out.shape[:2]
    bh, bw = b.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(w, x + bw), min(h, y + bh)
    if x1 > x0 and y1 > y0:
        out[y0:y1, x0:x1] = b[y0 - y:y1 - y, x0 - x:x1 - x]


def _windows(a, t, seed, secs):
    """The design in a window of an old computer; the window hangs and leaves itself behind."""
    import random

    import cv2
    import numpy as np
    r = random.Random(f"win{seed}")
    h, w = a.shape[:2]
    m = min(h, w)
    u = max(1, round(m / 270))                                                # one pixel of the old screen
    s = 0.46 if w >= h else 0.6
    iw, ih = round(w * s), round(h * s)
    bar, e = u * 12, u * 3
    sw, sh_ = iw + 2 * e, ih + bar + 2 * e + u
    S = np.full((sh_, sw, 3), 192, np.uint8)
    S[:u] = S[:, :u] = 255
    S[-u:] = S[:, -u:] = 60
    S[-2 * u:-u, u:-u] = S[u:-u, -2 * u:-u] = 128
    S[e + bar + u:e + bar + u + ih, e:e + iw] = cv2.resize(a, (iw, ih), interpolation=cv2.INTER_AREA)
    by = slice(e, e + bar)
    X = np.linspace(0, 1, iw, dtype=np.float32)[None, :, None]
    X = np.floor(X * 16) / 16                                                 # the steps of an old gradient

    def buttons(Q):
        b = bar - 4 * u
        for k in (1, 2):
            x, y = e + iw - k * (b + u) - u, e + 2 * u
            Q[y:y + b, x:x + b] = 192
            Q[y:y + u, x:x + b] = Q[y:y + b, x:x + u] = 255
            Q[y + b - u:y + b, x:x + b] = Q[y:y + b, x + b - u:x + b] = 80
            c = x + b // 2, y + b // 2
            if k == 1:
                for q in range(-2, 3):
                    for z in (q, -q):
                        Q[c[1] + q * u - u // 2:c[1] + q * u - u // 2 + u, c[0] + z * u - u // 2:c[0] + z * u - u // 2 + u] = 20
            else:
                Q[c[1] - 2 * u:c[1] + 2 * u, c[0] - 2 * u:c[0] + 2 * u] = 20
                Q[c[1] - u:c[1] + u, c[0] - u:c[0] + u] = 192
    buttons(S)
    out = np.empty_like(a)
    out[:] = r.choice([(0, 128, 128), (26, 20, 54), (255, 210, 58), (255, 154, 196), (42, 79, 224), (18, 18, 24)])
    A, B = r.choice([(1, 2), (2, 3), (3, 2), (1, 3)])
    p, q = r.uniform(0, TAU), r.uniform(0, TAU)
    N = 110
    far = max(1, int(N * (1 - (t - 0.94) / 0.06))) if t > 0.94 else max(1, min(N, int((N - 1) * (t - 0.04) / 0.74) + 1))
    wheel = [(232, 50, 58), (255, 154, 46), (255, 224, 74), (63, 192, 106), (42, 138, 240), (138, 74, 232), (240, 90, 176), (232, 50, 58)]
    for i in range(far):
        f = i / (N - 1)
        x, y = 0.5 + 0.49 * math.sin(A * f * TAU * 0.9 + p), 0.5 + 0.49 * math.sin(B * f * TAU * 0.9 + q)
        k = (f * 3 % 1.0) * 7
        c0, c1 = np.array(wheel[int(k)]), np.array(wheel[int(k) + 1])
        c = c0 + (c1 - c0) * (k - int(k))
        T = S[by, e:e + iw - 2 * bar]
        T[:] = (c * 0.45 + (c - c * 0.45) * X[:, :iw - 2 * bar]).astype(np.uint8)
        S[by, e + iw - 2 * bar:e + iw][:u] = c.astype(np.uint8)
        _paste(out, S, round(x * (w - sw) / u) * u, round(y * (h - sh_) / u) * u)
    return out


def _kaleido(a, t, secs):
    import numpy as np
    h, w = a.shape[:2]
    _x, _y, _dx, _dy, R, A = _grid(h, w)
    n = 8
    d = TAU / n
    b = np.abs((A + d * _n(secs, 9) * t + d) % d - d / 2)
    cx, cy = w * (0.5 + 0.14 * math.sin(TAU * t)), h * (0.5 + 0.12 * math.cos(TAU * t))
    turn = TAU * t
    k = 0.72
    return _take(a, (cx + R * k * np.cos(b + turn)).astype(np.float32), (cy + R * k * np.sin(b + turn)).astype(np.float32))


def _strips(a, t, secs, seed):
    import numpy as np
    h, w = a.shape[:2]
    n = 12
    f = (t * _n(secs, 5)) % 1.0
    out = a.copy()
    for i in range(n):
        y0, y1 = h * i // n, h * (i + 1) // n
        d = 0.18 * abs(i - (n - 1) / 2) / (n / 2)
        s = round(w * _ease((f - 0.22 - d) / 0.5)) % w
        if s:
            out[y0:y1] = np.roll(a[y0:y1], s if i % 2 else -s, axis=1)
    return out


def _tiles(a, t, secs):
    import cv2
    h, w = a.shape[:2]
    ny = 6 if w >= h else 10
    nx = max(3, round(ny * w / h))
    f = (t * _n(secs, 6)) % 1.0
    back = _spin(a, 150)
    under = (cv2.resize(a, (1, 1), interpolation=cv2.INTER_AREA)[0, 0] * 0.35).astype(a.dtype)
    out = a.copy()
    for j in range(ny):
        for i in range(nx):
            d = (i / nx + j / ny) / 2
            q = _ease((f - 0.06 - 0.24 * d) / 0.17) * 0.5 + _ease((f - 0.52 - 0.24 * d) / 0.17) * 0.5    # half a turn, a rest, and back round
            if q in (0.0, 1.0):
                continue
            x0, x1, y0, y1 = w * i // nx, w * (i + 1) // nx, h * j // ny, h * (j + 1) // ny
            c = math.cos(TAU * q)
            src = (a if c > 0 else back)[y0:y1, x0:x1]
            k = max(1, round((x1 - x0) * abs(c)))
            out[y0:y1, x0:x1] = under
            s = x0 + (x1 - x0 - k) // 2
            p = cv2.resize(src, (k, y1 - y0), interpolation=cv2.INTER_AREA)
            out[y0:y1, s:s + k] = cv2.convertScaleAbs(p, alpha=0.62 + 0.38 * abs(c))
    return out


def _dither(a, t, secs):
    import cv2
    import numpy as np

    from .retro_os2 import B8
    h, w = a.shape[:2]
    c = max(2, round(min(h, w) / 200))
    gh, gw = -(-h // c), -(-w // c)
    small = cv2.resize(a, (gw, gh), interpolation=cv2.INTER_AREA)
    th = np.tile(B8, (gh // 8 + 1, gw // 8 + 1))[:gh, :gw]
    g = small.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32) / 255
    lo, hi = np.percentile(g, 4), np.percentile(g, 96)
    g = (g - lo) / max(0.05, hi - lo)
    lum = small.astype(np.float32)
    dark = np.array([26, 12, 58], np.float32)
    light = np.array([255, 243, 214], np.float32)
    two = np.where((g * 0.98 > th)[..., None], light, dark)                   # two colours only
    sat = lum.max(2) - lum.min(2)
    m = sat > 70
    if m.any():                                                               # the strong colours of the design lend one of their own
        k = lum[m].mean(0)
        k = np.clip((k - k.mean()) * 2.2 + 128, 0, 255)
        two = np.where((g * 0.98 > th)[..., None], light, np.where((g * 1.9 > th)[..., None], k, dark))
    yy, xx = np.mgrid[0:gh, 0:gw]
    pos = (xx / gw * 0.8 + yy / gh * 0.2)
    f = (t * _n(secs, 8)) % 1.0
    mid = -0.45 + 1.9 * f
    band = np.clip(1.25 - np.abs(pos - mid) / 0.24, 0, 1)
    on = (band > th).astype(np.uint8)
    on = cv2.resize(on, (gw * c, gh * c), interpolation=cv2.INTER_NEAREST)[:h, :w]
    big = cv2.resize(two.astype(np.uint8), (gw * c, gh * c), interpolation=cv2.INTER_NEAREST)[:h, :w]
    return np.where(on[..., None] > 0, big, a)


def _pixels(a, t, secs):
    import cv2
    h, w = a.shape[:2]
    f = (t * _n(secs, 7)) % 1.0
    d = min(1.0, max(0.0, (abs(f - 0.5) * 2 - 0.0)))                          # 1 at the ends (clear), 0 in the middle (coarse)
    k = [96, 64, 40, 24, 14, 8, 4, 1][min(7, int(d * 2.1 * 8 / 2))] if d < 0.95 else 1
    k = k * min(h, w) / 1080
    if k < 2:
        return a
    gw, gh = max(2, round(w / k)), max(2, round(h / k))
    return cv2.resize(cv2.resize(a, (gw, gh), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST)


def _tv(a, t, secs):
    import cv2
    import numpy as np
    h, w = a.shape[:2]
    x, y, dx, dy, R, _A = _grid(h, w)
    q = (dx / w * 2) ** 2 + (dy / h * 2) ** 2
    k = 1 + 0.075 * q
    sx, sy = (w - 1) / 2 + dx * k, (h - 1) / 2 + dy * k
    out = cv2.remap(a, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(8, 8, 12))
    p = max(3.0, h / 270)
    line = 0.80 + 0.20 * np.cos(TAU * sy / p)
    roll = 1 + 0.10 * np.exp(-(((sy / h - (t * _n(secs, 4)) * 1.0) % 1.0 - 0.5) / 0.09) ** 2)
    v = np.clip(1.12 - 0.34 * q ** 1.4, 0.2, 1.15)
    g = cv2.GaussianBlur(cv2.resize(out, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), max(1.0, h / 270))
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
    return np.clip(out * (line * roll * v)[..., None] + g * 0.22, 0, 255).astype(np.uint8)


def apply(a, kind, t, seed=1, secs=10.0):
    """The picture a (h x w x 3) at loop time t."""
    import numpy as np
    a = np.ascontiguousarray(a)
    h, w = a.shape[:2]
    if kind == "windows":
        return _windows(a, t, seed, secs)
    if kind in ("zoom", "echo"):
        return _zoom(a, t, secs, kind == "echo")
    if kind == "kaleido":
        return _kaleido(a, t, secs)
    if kind == "hue":
        return _spin(a, 360.0 * _n(secs, 8) * t)
    if kind == "strips":
        return _strips(a, t, secs, seed)
    if kind == "tiles":
        return _tiles(a, t, secs)
    if kind == "dither":
        return _dither(a, t, secs)
    if kind == "pixels":
        return _pixels(a, t, secs)
    if kind == "tv":
        return _tv(a, t, secs)
    x, y, dx, dy, R, A = _grid(h, w)
    m = min(h, w)
    if kind == "swirl":
        b = 3.4 * math.sin(TAU * _n(secs, 8) * t) * np.exp(-(R / (0.42 * m)) ** 2)
        c, s = np.cos(b), np.sin(b)
        return _take(a, (w - 1) / 2 + dx * c - dy * s, (h - 1) / 2 + dx * s + dy * c)
    if kind == "water":
        n = _n(secs, 2.2)
        k = TAU / (0.17 * m)
        ph = R * k - TAU * n * t
        amp = 0.014 * m * np.clip(R / (0.12 * m), 0, 1)
        d = amp * np.sin(ph) / np.maximum(R, 1)
        out = _take(a, x + dx * d, y + dy * d).astype(np.float32)
        return np.clip(out * (1 + 0.13 * np.cos(ph - 0.6))[..., None], 0, 255).astype(np.uint8)
    if kind == "liquid":
        n = _n(secs, 10)
        k = TAU / m
        w1, w2 = TAU * n * t, TAU * 2 * n * t
        q = 0.045 * m
        u = q * (np.sin(y * k * 1.1 + w1) + 0.5 * np.sin(y * k * 2.3 - w2 + x * k * 0.6))
        v = q * (np.sin(x * k * 0.9 - w1 + 1.3) + 0.5 * np.sin(x * k * 1.9 + w2 + u / q))
        s = math.sin(math.pi * 0.5)
        return _take(a, (x + u * s).astype(np.float32), (y + v * s).astype(np.float32))
    return a
