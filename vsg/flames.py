"""Fire on a logo: its letters burn, its balls burn, it comes up from below, or only sparks fly. Like the lightning (bolts.py) it looks at the finished
picture, and at what the design tells of its letters and balls. A picture gets shapes; the frames of a video get flames that loop."""
import functools
import math
import random

import numpy as np
from PIL import Image

from . import anim, bolts, glitches, params, pixfire, press

TAU = math.tau
KINDS = {"none": "None", "auto": "Random", "letters": "Burning letters", "balls": "Burning balls (or eyes)", "both": "Letters and balls on fire", "floor": "Fire from below", "embers": "Flying sparks", "inferno": "Inferno"}
COLORS = {"auto": "Random", "fire": "Fire", "blue": "Blue gas", "green": "Toxic green", "purple": "Purple", "pink": "Hot pink", "white": "Ghostly white"}
MANY = {"auto": "Random", "few": "Low", "some": "Medium", "many": "High"}
LOOKS = {"glow": "Glowing fire", "auto": "Random", "dither": "Dithered pixels", "pixel": "Big pixels", "flat": "Flat cartoon flames", "gif": "Old GIF (pixel fire, few pictures a second)"}
#        from its cool tips to its hot heart
HEAT = {"fire": ("#5A0A06", "#C81E08", "#FF6A10", "#FFC22E", "#FFF6C8"), "blue": ("#08104A", "#1436C8", "#1E8CFF", "#7CDCFF", "#F0FCFF"), "green": ("#063012", "#0C8A2A", "#46E020", "#C4FF4A", "#FAFFDC"),
        "purple": ("#26084E", "#6A18C8", "#B43CFF", "#F096FF", "#FFF0FF"), "pink": ("#4A0630", "#C8107A", "#FF3CA0", "#FFA0C8", "#FFF2F6"), "white": ("#1C2230", "#56627E", "#A2B0CC", "#DCE6F6", "#FFFFFF")}
ROWS = 220


def asked(p, module):
    get = (lambda k, z: p.get(k, z)) if isinstance(p, dict) else (lambda k, z: getattr(p, k, z))
    top = get("fire_top", "none") if p is not None else "none"
    if top in (None, "none") or top not in KINDS or str(module).rsplit(".", 1)[-1] not in bolts.ON:
        return None
    look = get("fire_look", "glow") or "glow"
    if look in ("glow", "auto") and (get("word_set", None) or params.RenderParams().word_set) >= 17:
        look = {"glow": "soft", "auto": "any"}[look]                           # (designs made before keep the flames they had)
    return "~".join([top, get("fire_color", "auto") or "auto", get("fire_many", "auto") or "auto", look])


def split(p, module):
    """(the settings without it, what a video lays on its frames)."""
    spec = asked(p, module)
    return (press._with(p, {"fire_top": "none"}), "fire:" + spec) if spec else (p, None)


def _chosen(spec, seed, balls=0):
    kind, col, many, look = spec.split("~")
    g = random.Random(f"fire{seed}")
    a, b, c, d = g.choice(["letters", "letters", "letters", "floor", "embers", "inferno"]), g.choice(["fire", "fire", "fire", *HEAT]), g.choice(["few", "some", "some", "many"]), g.choice(["glow", "glow", "dither", "pixel", "flat"])
    if look == "any":
        look = "soft" if d == "glow" else d
    if balls and g.random() < 0.6:
        a = g.choice(["balls", "both"])
    kind = a if kind == "auto" else kind
    if not balls:
        kind = {"balls": "letters", "both": "letters"}.get(kind, kind)
    return kind, b if col not in HEAT else col, c if many == "auto" else many, look if look == "soft" else d if look not in LOOKS or look == "auto" else look


@functools.lru_cache(maxsize=16)
def _noise(cols, high, seed, size):
    """Lumps, cols x high, that go on at the bottom where they end at the top."""
    g = np.random.default_rng([seed % 2 ** 31, size, cols])
    out = np.zeros((high, cols), np.float32)
    for k, much in ((size, 0.62), (size // 2, 0.38)):
        r = max(2, round(high / (k * 1.7)))
        q = g.random((r, cols // k + 3)).astype(np.float32)
        q = np.vstack([q[-2:], q, q[:2]])
        im = Image.fromarray(q).resize((round(q.shape[1] * k), round(high * (r + 4) / r)), Image.BICUBIC)
        y0 = round(high * 2 / r)
        out += much * np.asarray(im)[y0:y0 + high, :cols]
    return np.clip((out - 0.5) * 1.55 + 0.5, 0, 1)


def _soft(A, s):
    """Blurred."""
    n = math.ceil(2.5 * s)
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2)
    k = (k / k.sum()).astype(np.float32)
    for _ in range(2):
        P = np.pad(A.astype(np.float32), ((n, n), (0, 0)), mode="edge")
        A = sum(q * P[i:i + A.shape[0]] for i, q in enumerate(k)).T
    return A


def _burn(M, hgt, seed, t, secs, cover=None):
    """Flames that stand on M (rows x cols, where it burns): how hot every place is, 0..1."""
    R, C = M.shape
    T = 0.0 if t is None else t
    s = 0 if t is None else 1
    secs = secs or 10.0
    y = np.arange(R)[:, None]

    def lumps(size, high, speed, no):
        N = _noise(C, high, seed + no, size)
        by = T * max(1, round(secs * speed)) * high
        if cover is None:
            return N[(y[:, 0] + s * round(by)) % high]
        j = math.floor(by)                                                    # in a video they climb evenly, not by whole rows
        return N[(y[:, 0] + j) % high] * (1 - by + j) + N[(y[:, 0] + j + 1) % high] * (by - j)
    A, B, D = lumps(20, 260, 0.55, 1), lumps(11, 174, 1.15, 2), lumps(26, 318, 0.35, 3)
    N = 0.55 * A + 0.45 * B
    below = np.where(M, y, 10 ** 6)
    if cover is not None:                                                     # the edge lies somewhere within a row, not at its start
        c, M = np.clip(cover.astype(np.float32), 0, 1), np.asarray(M, bool)
        over = np.vstack([np.zeros((1, C), np.float32), c[:-1]])
        top = M & ~np.vstack([np.zeros((1, C), bool), M[:-1]])
        below = np.where(top, y + np.clip(1 - c, 0, 1) - over, below)
    below = np.minimum.accumulate(below[::-1], 0)[::-1]                       # the nearest burning place under it
    far = np.minimum(below - y, 3 * hgt).astype(np.float32)
    far = _soft(far, 1.6)
    dx = (D - 0.5) * np.minimum(far, hgt) * 0.95 + (B - 0.5) * 5              # they lick from side to side
    if cover is None:
        far = far[y, np.clip(np.arange(C)[None] + np.round(dx).astype(int), 0, C - 1)]
    else:
        at = np.clip(np.arange(C)[None] + dx, 0, C - 1.001)
        i = at.astype(int)
        far = far[y, i] * (1 - at + i) + far[y, i + 1] * (at - i)
    tall = hgt * (0.12 + 1.75 * N ** 1.7)
    return np.clip(1 - far / np.maximum(tall, 1), 0, 1)


def _melt(H, fuel=None):
    """The same flames with soft bodies: they thin out to all sides and flow into one another, instead of ending as if cut."""
    H = np.asarray(H, np.float32)
    foot = 1.0 if params.get().word_set >= 47 else 0.0                        # (it goes on below the page: no cold strip at its foot)
    rise = lambda Q, n: np.vstack([Q[n:], np.repeat(Q[-1:] * foot, n, 0)])      # and they do it upwards: nothing hangs down under the letters
    A, B, D = _soft(H, 1.3), rise(_soft(H, 3.0), 3), rise(_soft(H, 7.0), 9)
    F = 0.50 * A + 0.34 * B + 0.16 * D
    F = np.maximum(F, 0.86 * A * B / (B + 0.12))                              # but a heart that holds together
    return np.clip(F * 1.10, 0, 1)


def _ramp(cols):
    """The colours of a flame in 256 fine steps, without a corner anywhere; the hottest only in its very heart."""
    k = np.stack([bolts._rgb(c) for c in cols]).astype(np.float64)
    q = np.linspace(0, 1, 256)
    C = np.stack([np.interp(q, (0.0, 0.20, 0.46, 0.76, 1.0), k[:, i] ** 2.0) for i in range(3)], -1)      # mixed as light mixes
    n = np.exp(-0.5 * (np.arange(-40, 41) / 14.0) ** 2)
    P = np.pad(C, ((40, 40), (0, 0)), mode="edge")
    return np.stack([np.convolve(P[:, i], n / n.sum(), "valid") for i in range(3)], -1) ** 0.5


def _ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _glow_frame(a, L, H, cols, keep):
    """Flames that melt into the frame: a light all round, a body without edges, and warm light on what stands before them."""
    from . import mosh
    h, w = a.shape[:2]
    cv = anim.opencv()

    def up(A):
        if cv is not None:
            return cv.resize(A.astype(np.float32), (w, h), interpolation=cv.INTER_CUBIC)
        return np.asarray(Image.fromarray(A.astype(np.float32)).resize((w, h), Image.BICUBIC))
    small = lambda A, s: up(_soft(np.asarray(Image.fromarray(A.astype(np.float32)).resize((max(8, round(ROWS * w / h)), ROWS), Image.BOX)), s))
    F = np.clip(up(_melt(H)), 0, 1)
    k = _ramp(cols)
    tint = np.stack([bolts._rgb(c) for c in cols]).astype(np.float32)
    out = a.astype(np.float32)
    keep = keep.astype(np.float32)
    inner = np.clip((small(keep, 1.6) - 0.62) / 0.38, 0, 1)                   # 0 at the rim of the letters, 1 a little way in
    front = np.where(keep > 0.02, 1 - (1 - _ease(inner)) * (0.20 if mosh.EXACT.get() else 0.55), 0.0) * keep   # the flames lap a little over the rim, so it has no hard line
    near, wide = np.clip(small(H, 7), 0, 1), np.clip(small(H, 20), 0, 1)
    body = _ease(F / 0.52)
    if L.light:                                                               # on a bright page light can't add up: it tints
        m = np.clip(near * 0.55 + wide * 0.25, 0, 0.6) * (1 - keep)
        out += (tint[3] - out) * m[..., None]
        body = _ease(F / 0.42)
    else:
        g = (near * 0.42 + wide * 0.34)[..., None] * tint[2] * (1 - (0.90 if mosh.EXACT.get() else 0.55) * keep)[..., None]      # (letters keep their own colours)
        out = 255 - (255 - out) * (1 - np.clip(g / 255, 0, 1))
    rim = np.clip((1 - small(keep, 5)) * 1.9, 0, 1)
    warm = np.clip(near * 1.15, 0, 1) * keep * (0.25 + 0.75 * rim)                                   # fire shines on the letters
    lit = out * (1 + (0.24 if not L.light else 0.10) * warm[..., None]) + tint[2] * ((0.13 if not L.light else 0.04) * warm)[..., None]
    out = np.where(keep[..., None] > 0, np.minimum(lit, 255), out)
    c = k[((F if not L.light else 0.30 + 0.62 * F) * 255).astype(np.uint8)].astype(np.float32)      # (no dark rim on a bright page)
    m = (body * (1 - front))[..., None]
    mixed = out + (c - out) * m
    if not L.light:                                                           # thin flame is light, thick flame is a body
        add = 255 - (255 - out) * (1 - np.clip(c * m / 255, 0, 1))
        thick = _ease((F - 0.12) / 0.5)[..., None]
        mixed = add + (mixed - add) * thick
    return mixed


def _sparks(L, n, seed, t, secs, fuel):
    """[(x, y, radius, how bright)] in heights of the page."""
    out = []
    secs = secs or 10.0
    P = np.argwhere(fuel[::3, ::3]) * 3
    for i in range(n):
        g = random.Random(f"spark{seed}{i}")
        rounds = max(1, round(secs / g.uniform(2.0, 4.5)))
        u = (g.random() + (0.0 if t is None else t * rounds)) % 1.0
        y0, x0 = P[g.randrange(len(P))] / ROWS if len(P) else (1.0, g.uniform(0, L.w))
        rise, a = g.uniform(0.25, 0.75), g.uniform(0, TAU)
        x = x0 + g.uniform(-0.12, 0.12) * u + 0.022 * math.sin(a + 9 * u) + 0.010 * math.sin(2 * a + 23 * u)
        out.append((x, y0 - rise * u, g.choice([0.0022, 0.0030, 0.0042, 0.0058]) * (1 - 0.6 * u), min(1.0, 8 * u) * (1 - u) ** 0.7))
    return out


def _field(L, kind, many, seed, t, secs, M, gif=False):
    """(how hot every place is, the sparks). M: where the letters are."""
    k = {"few": 0, "some": 1, "many": 2}[many]
    R, C = M.shape
    burn = _burn
    if gif:                                                                   # steps, and stands still between them
        secs = secs or 10.0
        n = max(6, round(secs * pixfire.RATE))
        f = 0 if t is None else int(t * n + 1e-6) % n
        t = None if t is None else f / n
        q = (110, max(8, round(C * 110 / R)))

        def burn(Q, tall, no, _t, _s):
            small = np.asarray(Image.fromarray(Q.astype(np.float32)).resize((q[1], q[0]), Image.BOX)) > 0.4
            H = pixfire.heat(small, tall * 110 / R * 1.15, no, f, n)
            return np.asarray(Image.fromarray(H.astype(np.float32)).resize((C, R), Image.NEAREST))
    hgt = R * (0.10, 0.17, 0.27)[k]
    y, x = np.mgrid[0:R, 0:C]
    disc = np.zeros((R, C), bool)
    for bx, by, r, _no in L.balls:
        disc |= np.hypot(x + 0.5 - bx * R, y + 0.5 - by * R) < r * R * 0.97
    floor = y >= R - 2
    H = np.zeros((R, C), np.float32)
    known = L.calm or L.told
    fuel = np.zeros((R, C), bool)
    if kind in ("letters", "both", "inferno") and known:
        fuel |= M
    if kind in ("balls", "both", "inferno"):
        fuel |= disc
    if fuel.any():
        soft = getattr(L, "cover", None) if t is not None and not gif and kind != "balls" else None
        H = burn(fuel, hgt * (0.8 if kind in ("balls",) else 1.0), seed, t, secs, *(() if soft is None else (np.where(disc, 1.0, soft) if kind != "letters" else soft,)))
    if kind in ("floor", "inferno") or not known and kind == "letters":
        H = np.maximum(H, burn(floor, hgt * 2.1, seed + 9, t, secs, *(() if t is None or gif else (floor,))))
        fuel |= floor
    if kind == "embers":
        fuel = M | disc if known else floor
    n = {"embers": (40, 90, 170), "inferno": (30, 60, 110)}.get(kind, (10, 22, 40))[k]
    return H, _sparks(L, n, seed, t, secs, fuel)


STOPS = (0.0, 0.16, 0.40, 0.66, 0.95)
BANDS = ((0.06, 0), (0.24, 1), (0.42, 2), (0.62, 3), (0.86, 4))                # steps of a drawn flame: how hot, which colour


def _rings(L, kind):
    """The balls that burn: they stand before their flames, but for a rim that glows."""
    return [(x, y, r * 0.93) for x, y, r, _no in L.balls] if kind in ("balls", "both", "inferno") else []


def _logo(a):
    L = bolts.Logo(a, True)
    from . import mosh
    live = mosh.LETTERS.get()
    L.told = bool(bolts.SEEN.get("letters")) or live is not None and live.shape == a.shape[:2]
    return L


def _cells(H, S, cols, look):
    """Flames made of pixels: (colours, where)."""
    if look in ("pixel", "gif"):
        h = 88 if look == "pixel" else 110
        H = np.asarray(Image.fromarray(H.astype(np.float32)).resize((round(H.shape[1] * h / H.shape[0]), h), Image.BOX))
    h, w = H.shape
    H = H.copy()
    for x, y, r, b in S:
        j, i = int(y * h), int(x * h)
        if 0 <= j < h and 0 <= i < w:
            H[j, i] = max(H[j, i], 0.35 + 0.6 * b)
    if look == "gif":
        return pixfire.paint(H, [bolts._rgb(c) for c in cols], bolts.BAYER)
    v = np.where(H > 0.03, np.interp(H, [q for q, _i in BANDS], range(1, 6), left=0.4), 0.0)
    b = np.tile(bolts.BAYER, (h // 8 + 1, w // 8 + 1))[:h, :w] if look == "dither" else 0.5
    n = np.clip(np.floor(v + b), 0, 5).astype(int)
    pal = np.array([(0, 0, 0)] + [bolts._rgb(c) for c in cols], np.uint8)
    return pal[n], n > 0


def over_frame(a, spec, seed, t, secs):
    """Fire on a frame (h x w x 3) of a video."""
    bolts.NOW[0] = t or 0.0
    from . import mosh
    h, w = a.shape[:2]
    L = _logo(a)
    kind, col, many, look = _chosen(spec, seed, len(L.balls))
    live = mosh.LETTERS.get()
    if kind == "letters" and live is not None and live.shape == (h, w) and (live > 127).mean() < 0.004:      # they have left the page: nothing burns
        return a
    M = L.M > 0
    H, S = _field(L, kind, many, int(seed or 0), t, secs, M, look == "gif")
    up = lambda A, how=Image.BILINEAR: np.asarray(Image.fromarray(A.astype(np.float32)).resize((w, h), how))
    keep = mosh.LETTERS.get()                                                 # flames stand behind the letters
    keep = glitches.only(a, keep.astype(np.float32) / 255) if keep is not None and keep.shape == (h, w) else np.clip(up(M) * 1.6 - 0.45, 0, 1)
    if not (L.calm or L.told):
        keep = np.zeros((h, w), np.float32)
    stand = bolts.SEEN.get("stand") if look == "soft" else None
    if stand is not None:                                                     # the design knows it to the dot
        return lay_frame(a, L, H, S, look, HEAT[col], stand(w, h, kind in ("balls", "both", "inferno")))
    cv = anim.opencv()
    if L.balls and cv is not None:
        q = (keep * 255).astype(np.uint8).copy()
        for x, y, r in _rings(L, kind):
            cv.circle(q, (round(x * h * 16), round(y * h * 16)), max(16, round(r * h * 16)), 255, -1, cv.LINE_AA, 4)
        keep = q.astype(np.float32) / 255
    return lay_frame(a, L, H, S, look, HEAT[col], keep)


def lay_frame(a, L, H, S, look, cols, keep):
    """These flames and sparks on a frame. keep: what stands before them, 0..1."""
    h, w = a.shape[:2]
    cv = anim.opencv()
    up = lambda A, how=Image.BILINEAR: np.asarray(Image.fromarray(A.astype(np.float32)).resize((w, h), how))
    if look == "soft":
        out = _glow_frame(a, L, H, cols, keep)
        k = np.stack([bolts._rgb(c) for c in cols])
        look = "glow"
        return _with_sparks(np.clip(out + 0.5, 0, 255).astype(np.uint8), L, S, look, k, cv)
    if look in ("dither", "pixel", "gif"):
        C, on = _cells(H, S, cols, look)
        y, x = np.arange(h) * C.shape[0] // h, np.arange(w) * C.shape[1] // w
        return np.where((on[y][:, x] & (keep < 0.5))[..., None], C[y][:, x], a)
    F = up(H, Image.BICUBIC)
    k = np.stack([bolts._rgb(c) for c in cols])
    out = a.astype(np.float32)
    if look == "flat":
        e = 1.2 * ROWS / h * 0.045
        for q, i in BANDS[1:]:
            m = np.clip((F - q) / e + 0.5, 0, 1) * (1 - keep)
            out += (k[i] - out) * m[..., None]
    else:
        warm = up(_soft(H, 9))
        from . import mosh
        light = np.clip(warm * (0.75 - (0.60 if mosh.EXACT.get() else 0.45) * keep), 0, 1)[..., None] * k[2] * (0.30 if L.light else 0.62)
        out = 255 - (255 - out) * (1 - light / 255) if not L.light else out + (k[2] - out) * np.clip(warm * 0.5, 0, 1)[..., None] * (1 - keep)[..., None]
        c = np.stack([np.interp(F, STOPS, k[:, i]) for i in range(3)], -1).astype(np.float32)
        m = np.clip(F / 0.30, 0, 1) ** 1.3 * (1 - keep)
        out += (c - out) * m[..., None]
    return _with_sparks(np.clip(out + 0.5, 0, 255).astype(np.uint8), L, S, look, k, cv)


def _with_sparks(out, L, S, look, k, cv):
    h, w = out.shape[:2]
    if cv is not None and S:
        G = np.zeros((h, w), np.uint8)
        for x, y, r, b in S:
            cv.circle(G, (round(x * h * 16), round(y * h * 16)), max(16, round(r * h * 16)), int(255 * b), -1, cv.LINE_AA, 4)
        s = G.astype(np.float32) / 255
        soft = cv.resize(cv.GaussianBlur(cv.resize(s, (max(1, w // 4), max(1, h // 4)), interpolation=cv.INTER_AREA), (0, 0), max(0.6, h / 4 * 0.006)), (w, h)) if look == "glow" else 0 * s
        q = np.clip(soft * 2.2, 0, 1)[..., None] * 0.8
        z = out.astype(np.float32)
        z += (k[2] - z) * q
        z += (k[4 if not L.light else 1] - z) * s[..., None]
        out = np.clip(z + 0.5, 0, 255).astype(np.uint8)
    return out


def dress(doc, info, spec, seed):
    """Fire on a finished picture, in shapes."""
    from .export import render
    from .overprint import SC
    if info is not None:
        tags = list(info.get("tags", []))
        info["tags"] = tags[:4] + [q for q in ("fire", "flames", "burning", "hot", "blaze") if q not in tags] + tags[4:]
    look_ = getattr(doc, "paint", None)
    if look_ is not None:
        doc.paint = lambda w, h: Image.fromarray(over_frame(np.asarray(look_(w, h).convert("RGB")), spec, seed, None, 10.0))
        return doc
    W, Hp = doc.width, doc.height
    a = np.asarray(render(doc, round(max(W, Hp) / min(W, Hp) * 900)).convert("RGB"))
    L = _logo(a)
    kind, col, many, look = _chosen(spec, seed, len(L.balls))
    M = L.M > 0
    H, S = _field(L, kind, many, int(seed or 0), None, 10.0, M, look == "gif")
    letters = list(area(M, 0.55, Hp / ROWS, 3)) if L.calm or L.told else []
    if look == "soft" and bolts.SEEN.get("solid") and any(n == "Letters" for n, _q in doc.layers):      # simply behind what stands before them
        lay(doc, L, H, S, look, HEAT[col], [])
        name = "Behind" if kind in ("balls", "both", "inferno") and any(n == "Behind" for n, _q in doc.layers) else "Letters"
        fire = [q for q in doc.layers if q[0] == "Fire"]
        rest = [q for q in doc.layers if q[0] != "Fire"]
        at = next(i for i, q in enumerate(rest) if q[0] == name)
        doc.layers[:] = rest[:at] + fire + rest[at:]
        return doc
    names = [n for n, _q in doc.layers]
    if "Wall" in names and "Logo" in names and params.get().word_set >= 47:   # letters before a wall: the fire burns between them, and nothing is cut out of it
        lay(doc, L, H, S, look, HEAT[col], [])
        fire, rest = [q for q in doc.layers if q[0] == "Fire"], [q for q in doc.layers if q[0] != "Fire"]
        at = max(i for i, q in enumerate(rest) if q[0] in ("Wall", "Glow", "Page effect")) + 1
        at = min(at, next(i for i, q in enumerate(rest) if q[0] == "Logo"))
        doc.layers[:] = rest[:at] + fire + rest[at:]
        return doc
    front = bolts.SEEN.get("front")
    if look == "soft" and kind not in ("balls", "both", "inferno") and any(n == front for n, _q in doc.layers):      # the design knows what they stand behind: nothing is cut out
        lay(doc, L, H, S, look, HEAT[col], [])
        fire, rest = [q for q in doc.layers if q[0] == "Fire"], [q for q in doc.layers if q[0] != "Fire"]
        at = next(i for i, q in enumerate(rest) if q[0] == front)
        doc.layers[:] = rest[:at] + fire + rest[at:]
        return doc
    ring = lambda x, y, r, n=90: [(int((x + r * math.cos(TAU * i / n)) * Hp * SC), int((y + r * math.sin(TAU * i / n)) * Hp * SC)) for i in range(n)]
    return lay(doc, L, H, S, look, HEAT[col], letters + [ring(*q) for q in _rings(L, kind)])


def area(F, q, k, big=2):
    """Where a field is above q, as outlines on the page. k: how large its places are there."""
    import pyclipper as pc

    from .geoart63 import _rounds
    from .overprint import SC
    F = np.asarray(Image.fromarray(np.pad(F.astype(np.float32), 2, mode="edge")).resize(((F.shape[1] + 4) * big, (F.shape[0] + 4) * big), Image.BICUBIC))
    X, Y, R = _rounds(F, q)
    P = list(zip(*((((z + 0.5) / big - 2) * k * SC).astype(np.int64).tolist() for z in (X, Y))))
    return pc.SimplifyPolygons([[P[s] for s in r] for r in R], pc.PFT_EVENODD)


def tone(cols, q):
    """The colour of fire that is so hot."""
    from .core import mix
    j = max(0, min(3, int(np.searchsorted(STOPS, q)) - 1))
    return mix(cols[j], cols[j + 1], (q - STOPS[j]) / (STOPS[j + 1] - STOPS[j]))


def lay(doc, L, H, S, look, cols, letters):
    """These flames and sparks on a picture, in shapes. letters: outlines of what stands before them."""
    from .core import Shape, mix
    from .geoart import AND, SUB
    from .geoart68 import _page
    from .overprint import SC, _clip, _to_path
    W, Hp = doc.width, doc.height
    page, k = _page(W, Hp), Hp / ROWS
    put = lambda G, c: G and doc.add("Fire", Shape(_to_path(G), fill=c, evenodd=True))
    dot = lambda x, y, r, n=12: [(int((x + r * math.cos(TAU * i / n)) * Hp * SC), int((y + r * math.sin(TAU * i / n)) * Hp * SC)) for i in range(n)]
    if look in ("dither", "pixel", "gif"):
        C, on = _cells(H, S, cols, look)
        for c, R in bolts.runs(C, on, L.w).items():
            G = _clip([[(int(x * Hp * SC), int(y * Hp * SC)) for x, y in r] for r in R], page, AND)
            put(_clip(G, letters, SUB) if letters else G, c)
        return doc
    if look == "flat":
        steps = [(q, cols[i]) for q, i in BANDS[1:]]
    elif look == "soft":                                                      # many fine steps, from a glow on the page to the heart
        R = _ramp(cols)
        base = tuple(int(v) for v in L.page)
        F, n = _melt(H), 30
        glow = np.clip(np.vstack([_soft(H, 9)[8:], np.zeros((8, H.shape[1]), np.float32)]) * 0.9, 0, 1)
        if L.calm:
            tint = np.array(bolts._rgb(cols[2] if not L.light else cols[3]), float)
            for q, m in ((0.008, 0.012), (0.018, 0.026), (0.030, 0.042), (0.045, 0.062), (0.065, 0.086), (0.09, 0.114), (0.12, 0.146), (0.155, 0.182), (0.195, 0.222), (0.24, 0.264), (0.29, 0.306)):
                G = _clip(area(glow, q, k), page, AND)
                put(_clip(G, letters, SUB) if letters else G, "#%02X%02X%02X" % tuple(int(b + (t - b) * m) for b, t in zip(base, tint)))
        H, steps = F, []
        for i in range(n):
            q = 0.06 + 0.88 * (i / (n - 1)) ** 1.1
            c = R[int((q if not L.light else 0.30 + 0.62 * q) * 255)]
            if L.calm:
                m = float(_ease(np.float64((q - 0.02) / 0.42)))
                c = [b + (v - b) * m for b, v in zip(np.array(base, float) * 0.70 + np.array(bolts._rgb(cols[2 if not L.light else 3]), float) * 0.30, c)]
            elif q < 0.20:
                continue
            steps.append((q, "#%02X%02X%02X" % tuple(max(0, min(255, int(v + 0.5))) for v in c)))
    else:                                                                     # enough steps to look smooth
        n = 13
        steps = []
        for i in range(n):
            q = 0.05 + 0.88 * (i / (n - 1)) ** 1.15
            c = tone(cols, q)
            if L.calm:                                                        # its tips fade into the page
                base = "#%02X%02X%02X" % tuple(int(v) for v in L.page)
                c = mix(base, c, min(1.0, 0.30 + q / 0.30))
            elif q < 0.16:
                continue
            steps.append((q, c))
    for q, c in steps:
        G = _clip(area(H, q, k), page, AND)
        put(_clip(G, letters, SUB) if letters else G, c)
    put = lambda G, c: G and doc.add("Sparks" if look == "soft" else "Fire", Shape(_to_path(G), fill=c, evenodd=True))
    for z, c in ((1.9, cols[2]), (1.0, cols[4] if not L.light else cols[1])):
        put(_clip([dot(x, y, r * z) for x, y, r, b in S if b > 0.12], page, AND), c)
    return doc
