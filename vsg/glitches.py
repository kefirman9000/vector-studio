"""More that can go wrong with a picture, for the parts of metal logos and graffiti, beside datamoshing (mosh.py): pixels that are sorted into
streaks, strips that are torn aside, an old video tape, and a screen of typed characters. Each takes a picture and where a part of it is, and gives both
back as they are now; every frame is worked out by itself, and all of it loops."""
import math

import numpy as np
from PIL import Image, ImageFilter

TAU = math.tau
NAMES = {"mosh": "Datamoshed (melts in videos)", "sort": "Pixel sorted (streaks)", "tear": "Glitch strips (torn apart)", "vhs": "Old video tape", "ascii": "Typed characters", "slit": "Slit scan (wobbly rubber)", "kaleido": "Kaleidoscope", "heat": "Heat camera", "holo": "Holographic foil (colors run in videos)", "oil": "Oil slick (dark holographic)", "gif": "Old GIF (dithered, few colors)", "glit": "Turned to glitter (2000s GIF)"}
TEXT = (480, 360, 256)                                                        # characters: how many of their pixels go on the page's height
# characters of 5 x 7, from thin to dense
_DOTS = {" ": "", ".": "00000 00000 00000 00000 00000 01100 01100", ":": "00000 01100 01100 00000 01100 01100 00000", "-": "00000 00000 00000 11111 00000 00000 00000", "+": "00000 00100 00100 11111 00100 00100 00000",
         "x": "00000 10001 01010 00100 01010 10001 00000", "7": "11111 00001 00010 00100 01000 01000 01000", "H": "10001 10001 10001 11111 10001 10001 10001", "0": "01110 10001 10011 10101 11001 10001 01110",
         "8": "01110 10001 10001 01110 10001 10001 01110", "#": "01010 01010 11111 01010 11111 01010 01010", "M": "10001 11011 10101 10101 10001 10001 10001", "@": "01110 10001 10111 10111 10110 10000 01110"}


def _glyphs():
    out = []
    for q in _DOTS.values():
        g = np.zeros((8, 6), np.float32)
        for j, r in enumerate(q.split()):
            g[j, :5] = [int(c) for c in r]
        out.append(g)
    return np.stack(out)


GLYPHS = _glyphs()


def _rng(*what):
    return np.random.default_rng([abs(int(q)) % 2 ** 31 for q in what])


def _beat(t, secs, seed, per=9.0):
    """(a number that changes `per` times a second, how badly it is just now 0..1): bursts with quiet between them."""
    if t is None:
        return 0, 0.75
    secs = secs or 10.0
    step = int(t * max(1, round(secs * per)))
    n = max(1, round(secs / 1.7))
    u, no = (t * n) % 1.0, int(t * n) % n
    long = 0.35 + 0.45 * _rng(seed, no, 5).random()
    return step, 1.0 if u < long else 0.12


def _runs(a, on, seed, f, much):
    """Pixels sorted by how light they are, in streaks that run down (or sideways) out of what is on."""
    h, w = a.shape[:2]
    rows = min(h, 432)
    cols = max(8, round(rows * w / h))
    side = _rng(seed, 3).random() < 0.35
    small = np.asarray(Image.fromarray(a).resize((cols, rows), Image.BOX)).astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
    M = np.ones((rows, cols), bool) if on is None else np.asarray(Image.fromarray((np.clip(on, 0, 1) * 255).astype(np.uint8)).resize((cols, rows), Image.BOX)) > 90
    if side:
        small, M = small.T, M.T
    R, C = small.shape
    g = _rng(seed, 4)
    k = np.interp(np.arange(C), np.arange(0, C + 7, 7), g.random(len(range(0, C + 7, 7))))      # how far each column runs: neighbours alike, some not
    k = np.where(g.random(C) < 0.22, g.random(C), k) ** 1.6
    y = np.arange(R)[:, None]
    wave = np.interp(np.arange(C), np.linspace(0, C, 15), g.random(15))       # whole stretches of it stay as they are
    calm = wave + 0.25 * (g.random(C) - 0.5) > 0.30 + 0.30 * min(1.6, f * much)
    if on is None:                                                            # everything: pieces of every column
        piece = np.maximum(3, ((0.05 + 0.40 * k) * R * max(0.08, f) * much).astype(int))
        seg = (y + (g.random(C) * R).astype(int)) // piece
        go = np.broadcast_to(~calm, (R, C)).copy()
    else:
        far = np.maximum(1, (0.42 * k * f * much * R).astype(int))
        last = np.maximum.accumulate(np.where(M, y, -10 ** 6), 0)             # the letters above it
        go = (y - last < far) & (~calm | ~M)
        go &= ~calm | (y - last < far * 0.6) & (np.maximum.accumulate(M[::-1], 0)[::-1] == 0)      # those only run out below
        new = go & ~np.vstack([np.zeros((1, C), bool), go[:-1]])
        seg = np.cumsum(new, 0)
        top = np.maximum.accumulate(np.where(new, y, 0), 0)
        seg = seg * 64 + (y - top) // np.maximum(6, (0.30 * R * (0.3 + k)).astype(int))      # no streak without an end
    c = np.broadcast_to(np.arange(C), (R, C))
    page = float(np.median(small))
    order = np.lexsort(((-np.abs(small - page)).T.ravel(), np.where(go, seg * 1.0, y * 1e-6 + seg * 1.0).T.ravel(), c.T.ravel()))
    src = (order % R).reshape(C, R).T
    # each segment takes its own places: rank them by where they are
    place = np.lexsort((np.broadcast_to(y, (R, C)).T.ravel(), np.where(go, seg * 1.0, y * 1e-6 + seg * 1.0).T.ravel(), c.T.ravel())) % R
    out = np.empty((R, C), np.int32)
    out[place.reshape(C, R).T, c] = src
    out = np.where(go, out, y)
    J, I = (np.arange(w) * cols // w, np.arange(h) * rows // h) if side else (np.arange(h) * rows // h, np.arange(w) * cols // w)
    q = (w if side else h) / R
    d = np.round((out - y)[J][:, I] * q).astype(np.int32)
    G = go[J][:, I]
    if side:
        d, G = d.T, G.T
        return (np.arange(h)[:, None], np.clip(np.arange(w)[None] + d, 0, w - 1)), G
    return (np.clip(np.arange(h)[:, None] + d, 0, h - 1), np.arange(w)[None]), G


def sort(a, on, seed, t, secs, much, _grain):
    n = max(1, round((secs or 10.0) / 4.0))
    f = 0.85 if t is None else 0.10 + 0.90 * (0.5 - 0.5 * math.cos(TAU * n * t)) ** 1.5
    m, G = _runs(a, on, seed, f, much)
    return a[m], None if on is None else np.maximum(on, G.astype(np.float32))


def tear(a, on, seed, t, secs, much, _grain):
    h, w = a.shape[:2]
    step, bad = _beat(t, secs, seed)
    g = _rng(seed, step, 1)
    cut = np.sort(g.integers(0, 90, 13))
    band = np.searchsorted(cut, np.arange(h) * 90 // h)
    off = np.where(g.random(14) < 0.62, g.normal(0, 0.055, 14), g.normal(0, 0.006, 14)) * w * bad * much
    x, y = np.arange(w)[None], np.arange(h)[:, None]
    split = (0.0045 + 0.010 * bad * g.random()) * w * min(1.6, much)
    at = lambda e: (y, np.clip(x - np.round(off[band] + e * (0.4 + (np.abs(off[band]) > 0.02 * w))).astype(np.int32)[:, None], 0, w - 1))
    L = [at(-split), at(0.0), at(split)]
    out = np.stack([a[..., i][m] for i, m in enumerate(L)], -1)
    return out, None if on is None else np.maximum(np.maximum(on[L[0]], on[L[1]]), on[L[2]])


def vhs(a, on, seed, t, secs, much, _grain):
    h, w = a.shape[:2]
    T, secs = (0.31, 10.0) if t is None else (t, secs or 10.0)
    step = int(T * max(1, round(secs * 12)))
    g = _rng(seed, step, 2)
    y = np.arange(h) / h
    rows = 270                                                                # lines of the tape
    line = np.minimum((y * rows).astype(int), rows - 1)
    n = max(1, round(secs / 5.0))
    pos = 1.15 - ((T * n + 0.2) % 1.0) * 1.3                                    # a band of bad tape that climbs
    v = np.arange(rows) / rows
    band = np.exp(-((v - pos) / 0.045) ** 2)
    off = 0.0022 * np.sin(TAU * (3.1 * v + max(1, round(secs / 1.3)) * T)) + 0.0011 * g.normal(0, 1, rows) + band * (0.030 + 0.030 * g.random(rows)) + 0.05 * np.clip((v - 0.965) / 0.035, 0, 1) * (0.6 + 0.4 * g.random(rows))
    d = np.round(off * w * much).astype(np.int32)[line][:, None]
    m = np.arange(h)[:, None], np.clip(np.arange(w)[None] - d, 0, w - 1)
    q = a[m]
    # the colours are coarse and lag behind, the light is not
    lo = Image.fromarray(q).resize((max(8, w // max(1, round(w / 150))), min(h, rows)), Image.BOX).resize((w, h), Image.BILINEAR)
    lag = np.roll(np.asarray(lo).astype(np.float32), round(0.006 * w * much), 1)
    f = np.asarray(Image.fromarray(q).filter(ImageFilter.BoxBlur(max(0.4, 0.0007 * w)))).astype(np.float32)
    k = np.array([0.3, 0.59, 0.11], np.float32)
    out = (f @ k)[..., None] + (lag - (lag @ k)[..., None]) * 1.35
    sm = max(1, round(w / 480))
    noise = np.repeat(g.normal(0, 1, (rows, w // sm + 1)).astype(np.float32), sm, 1)[line][:, :w]
    out += (noise * (5 + 95 * band[line][:, None] * (noise > 0.9)))[..., None] * min(1.5, much)
    out *= (0.90 + 0.10 * np.cos(TAU * y * rows))[:, None, None] if h >= rows * 2.4 else 0.95
    return np.clip(out + 5, 0, 255).astype(np.uint8), None if on is None else on[m]


def ascii(a, on, seed, t, secs, much, grain):
    h, w = a.shape[:2]
    rows = TEXT[grain] // 8
    cw = 6 * h / (rows * 8)                                                   # as wide as a character is
    cols = math.ceil(w / cw)
    img = np.pad(a, ((0, 0), (0, max(0, math.ceil(cols * cw) - w)), (0, 0)), mode="edge")
    box = (0, 0, min(img.shape[1], cols * cw), h)
    small = np.asarray(Image.fromarray(img).resize((cols, rows), Image.BOX, box)).astype(np.float32)
    M = None if on is None else np.asarray(Image.fromarray((np.clip(np.pad(on, ((0, 0), (0, img.shape[1] - w))), 0, 1) * 255).astype(np.uint8)).resize((cols, rows), Image.BOX, box)).astype(np.float32) / 255
    v = small.max(2) / 255
    lo, hi = np.percentile(v, 4), np.percentile(v, 98)
    v = np.clip((v - lo) / max(0.12, hi - lo), 0, 1)
    if M is not None:
        v = np.clip(0.35 + 0.65 * v, 0, 1) * (M > 0.16)
    step = 0 if t is None else int(t * max(1, round((secs or 10.0) * 6)))
    n = len(GLYPHS)
    idx = v * (n - 1) + _rng(seed, 7).normal(0, 0.7, (rows, cols)) * (v > 0.12)
    g = _rng(seed, step, 8)
    idx = np.where((g.random((rows, cols)) < 0.05 * much) & (v > 0.12), g.integers(3, n, (rows, cols)), idx)      # now and then one jumps
    idx = np.clip(np.round(idx), 0, n - 1).astype(int)
    hue = small / np.maximum(small.max(2, keepdims=True), 24)
    col = np.clip(hue * (110 + 145 * v[..., None]), 0, 255)
    back = small * 0.16
    J, I = np.arange(h) * (rows * 8) // h, np.minimum((np.arange(w) / cw * 6).astype(int), cols * 6 - 1)
    ink = GLYPHS[idx[J // 8][:, I // 6], (J % 8)[:, None], (I % 6)[None]][..., None]
    cell = lambda A: A[J // 8][:, I // 6]
    return (cell(back) * (1 - ink) + cell(col) * ink + 0.5).astype(np.uint8), None if M is None else cell(M > 0.16).astype(np.float32)


def only(a, on, page=None):
    """on, without the soft glow a logo may stand in: that is nearly the colour of the page. page: its colour, or None: as it is along the rim."""
    from . import mosh
    if mosh.EXACT.get():                                                      # nothing to guess: what has the colour of the page inside the letters is no hole
        return on
    if page is None:
        rim = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)]).astype(np.float32)
        page = np.median(rim, 0)
        if np.abs(rim - page).max(1).mean() > 22:                             # a scene
            return on
    h, w = a.shape[:2]
    k = max(1, round(h / 270))
    far = np.abs(a[::k, ::k].astype(np.float32) - np.asarray(page, np.float32)).max(2) > 58
    m = Image.fromarray((far * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3)).resize((w, h), Image.BILINEAR)
    m = np.asarray(m).astype(np.float32) / 255
    got = on * m
    return got if (got > 0.5).mean() > 0.12 * max(1e-6, (on > 0.5).mean()) else on


def slit(a, on, seed, t, secs, much, _grain):
    h, w = a.shape[:2]
    T, secs = (0.17, 10.0) if t is None else (t, secs or 10.0)
    g = _rng(seed, 21)
    p = g.uniform(0, TAU, 4)
    n = [max(1, round(secs / q)) for q in (4.2, 6.5, 2.8)]
    y = np.arange(h) / h
    d = 0.042 * np.sin(TAU * (1.6 * y - n[0] * T) + p[0]) + 0.024 * np.sin(TAU * (3.7 * y + n[1] * T) + p[1]) + 0.010 * np.sin(TAU * (8.5 * y - n[2] * T) + p[2])
    e = 0.020 * np.sin(TAU * (2.2 * y + n[1] * T) + p[3])
    Y = np.clip(np.round((y + e * much) * h).astype(int), 0, h - 1)
    m = Y[:, None], np.clip(np.arange(w)[None] - np.round(d * much * h).astype(int)[:, None], 0, w - 1)
    return a[m], None if on is None else on[m]


def kaleido(a, on, seed, t, secs, _much, _grain):
    h, w = a.shape[:2]
    T, secs = (0.12, 10.0) if t is None else (t, secs or 10.0)
    g = _rng(seed, 31)
    n = int(g.choice([3, 4, 4, 5, 6]))
    k = min(1.0, 1080 / h)                                                    # worked out coarser on a large page
    q = max(1, round(1 / k))
    y, x = np.mgrid[0:h:q, 0:w:q].astype(np.float32)
    y, x = (y - h / 2) / h, (x - w / 2) / h
    r, z = np.hypot(x, y), np.arctan2(y, x)
    turn = max(1, round(secs / 14)) * TAU / n * T * int(g.choice([-1, 1]))
    half = math.pi / n
    z = np.abs((z + turn) % (2 * half) - half) + g.uniform(0, TAU) + 0.35 * math.sin(TAU * T)
    r = r * 0.80 + 0.05 * math.sin(TAU * T + 1)
    fold = lambda v, e: np.abs((v + e) % (4 * e) - 2 * e) - e                 # mirrored at the rim, so that there is always something
    Y = np.clip(((fold(r * np.sin(z), 0.5) + 0.5) * h).astype(np.int32), 0, h - 1)
    X = np.clip((fold(r * np.cos(z), 0.5 * w / h) * h + w / 2).astype(np.int32), 0, w - 1)
    if q > 1:
        Y, X = (np.repeat(np.repeat(v, q, 0), q, 1)[:h, :w] for v in (Y, X))
    return a[Y, X], None if on is None else on                                # (a logo keeps its outline and is filled with it)


WARM = np.array([(6, 4, 32), (44, 8, 110), (140, 14, 140), (226, 44, 88), (252, 130, 30), (255, 220, 70), (255, 255, 232)], np.float32)
COLD = np.array([(4, 6, 40), (10, 40, 150), (0, 140, 200), (20, 210, 140), (190, 240, 40), (255, 170, 20), (250, 40, 40)], np.float32)


def heat(a, on, seed, t, secs, much, _grain):
    ramp = [WARM, WARM, COLD][int(_rng(seed, 41).integers(0, 3))]
    v = a.astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
    s = v[::8, ::8] if on is None or (on[::8, ::8] > 0.5).sum() < 40 else v[::8, ::8][on[::8, ::8] > 0.5]
    lo, hi = np.percentile(s, 2), np.percentile(s, 98)
    v = np.clip((v - lo) / max(24.0, hi - lo), 0, 1)
    if t is not None:                                                         # warmth that wanders through it
        h, w = v.shape
        n = max(1, round((secs or 10.0) / 5.0))
        v = np.clip(v + 0.10 * min(1.6, much) * np.sin(TAU * (n * t + 1.1 * np.arange(w)[None] / w + 0.7 * np.arange(h)[:, None] / h)).astype(np.float32), 0, 1)
    if on is not None:
        v = 0.22 + 0.78 * v                                                   # (it stands out from a dark page)
    table = np.stack([np.interp(np.linspace(0, 1, 256), np.linspace(0, 1, len(ramp)), ramp[:, i]) for i in range(3)], -1)
    return table[(v * 255).astype(np.uint8)].astype(np.uint8), on


GIF = (330, 240, 160)                                                         # pixels of an old GIF on the short side of the page


def _tiny(a, on, grain):
    """A picture in the cells of a GIF, where the part is in them, and how to make it large again."""
    h, w = a.shape[:2]
    c = min(h, w) / GIF[grain]
    cols, rows = math.ceil(w / c - 1e-6), math.ceil(h / c - 1e-6)
    H, W = math.ceil(rows * c), math.ceil(cols * c)
    A = np.pad(a, ((0, H - h), (0, W - w), (0, 0)), mode="edge")
    box = (0, 0, min(W, cols * c), min(H, rows * c))
    small = np.asarray(Image.fromarray(A).resize((cols, rows), Image.BOX, box)).astype(np.float32)
    M = None
    if on is not None:
        M = np.asarray(Image.fromarray((np.clip(np.pad(on, ((0, H - h), (0, W - w))), 0, 1) * 255).astype(np.uint8)).resize((cols, rows), Image.BOX, box)) > 100
    J, I = np.minimum(((np.arange(h) + 0.5) / c).astype(int), rows - 1), np.minimum(((np.arange(w) + 0.5) / c).astype(int), cols - 1)
    return small, M, lambda q: q[J][:, I]


def gif(a, on, seed, t, secs, much, grain):
    """Saved as a GIF of a few hundred points: six steps to a colour, and a weave of dots for what lies between them."""
    from .gifkit import BAYER
    small, M, big = _tiny(a, on, grain)
    rows, cols = small.shape[:2]
    step = 0 if t is None else int(t * max(1, round((secs or 10.0) * 10)) + 1e-6)
    v = np.clip((small - 128) * 1.14 + 128, 0, 255)
    g = (v @ np.array([0.3, 0.59, 0.11], np.float32))[..., None]
    v = np.clip(g + (v - g) * 1.22, 0, 255)
    st = 51.0 if much < 1.6 else 85.0
    B = BAYER[np.arange(rows)[:, None] % 4, (np.arange(cols)[None] + (step % 2)) % 4][..., None].astype(np.float32)
    out = np.clip(np.floor(v / st + B * min(1.3, 0.35 + 0.65 * much) + 0.03) * st, 0, 255).astype(np.uint8)
    return big(out), None if M is None else big(M).astype(np.float32)


def glit(a, on, seed, t, secs, much, grain):
    """Every colour turns to glitter of that colour, thrown anew ten times a second; a part of a design gets a frayed silver edge, and stars blink on it."""
    from . import gifkit as K
    small, M, big = _tiny(a, on, grain)
    rows, cols = small.shape[:2]
    step = 0 if t is None else int(t * max(1, round((secs or 10.0) * 10)) + 1e-6)
    o = K.Art(cols, rows, abs(int(seed)) % (1 << 30), step % 3, 3, 1.0, min(3.0, much))
    o.px = small.astype(float)
    part = np.ones((rows, cols), bool) if M is None else M
    n = o.grains(0.25)
    lum = small.max(2) / 255
    top = np.maximum(small.max(2, keepdims=True), 30)
    hue = small / top
    k = (0.42 + 0.95 * n)[..., None]
    lit = np.clip(hue * np.maximum(top, 70 + 60 * n[..., None]) * k, 0, 255)
    spark = (n > 0.955 - 0.05 * lum)[..., None]
    pale = (n > 0.84)[..., None]
    lit = np.where(spark, 255.0, np.where(pale, lit + (255 - lit) * 0.45, lit))
    amount = np.clip(0.25 + 1.3 * lum, 0, 1)[..., None] * min(1.0, 0.4 + 0.6 * much)      # (black stays black, for the most part)
    o.px = np.where(part[..., None], small + (lit - small) * amount, small)
    cover = part
    if M is not None and M.any() and M.mean() < 0.8:
        r = max(1, round(rows / 150))
        d, e = K.grow(M, r), K.grow(M, 4 * r)
        o.fill(d & ~M, "#0A0A0A")
        far = K.spread(d, 99, e)
        keep = e & ~d & (o.grains(0.0) > np.clip(far * 1.5 - 0.55, 0, 0.9))
        C = np.array([K.rgb(c) for c in K.RAMPS["silver"]])
        o.fill(keep, C[np.searchsorted((0.10, 0.30, 0.48, 0.62, 0.78), o.grains(0.0))])
        cover = d | keep
    Q = part & (lum > 0.35)
    o.twinkles(Q if Q.any() else part, int(5 + 46 * part.mean()), (2, max(4, rows / 32)), odd=0.25)
    return big(np.clip(o.px, 0, 255).astype(np.uint8)), None if M is None else big(cover).astype(np.float32)


def holo(a, on, seed, t, secs, much, grain, kind="holo"):
    """Foil that shows the rainbow, blown up to the shape of the part (iris.py)."""
    from . import iris
    return iris.lay(a, on, seed, t, secs, much, grain, kind)


DO = {"holo": holo, **{k: (lambda *q, k=k: holo(*q, kind=k)) for k in ("oil", "dim", "pale")}, "gif": gif, "glit": glit, "sort": sort, "slit": slit, "kaleido": kaleido, "heat": heat, "tear": tear, "vhs": vhs, "ascii": ascii}


def spoil(kind, a, on, seed, t, secs, much=1.0, grain=1, how=""):
    """(the picture, where the part is) after one of NAMES. on: how much of every place belongs to the part (0..1), or None for all of it."""
    much = max(0.1, min(3.0, float(much)))
    if kind == "mosh":
        from . import mosh
        return mosh.mosh(a, on, seed, t, secs, much, how)
    return DO[kind](a, on, seed, t, secs, much, grain)
