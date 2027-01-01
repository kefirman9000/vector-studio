"""Videos of designs that are worked out once: the design is drawn as for a picture, and every frame is made from that. For lettering that is sprayed on (airbrush.py) and foil that
shimmers (holo.py)."""
import hashlib
import math

import numpy as np

from . import anim, params
from .core import Doc, Shape, hex_to_rgb, polygon

F, TAU = np.float32, math.tau
_KEPT, _PICS = {}, {}


def made(rng, W, H, make, paint):
    """In a video: a page that paint(doc of the picture, name, w, h, t, secs) draws (an array, h x w x 3). None when it is not for a video."""
    t = anim.t()
    if t is None:
        return None
    from . import bling
    key = hashlib.md5(repr((make.__module__, rng.getstate()[1][:8], rng.getstate()[1][-1], W, H, params.get())).encode()).hexdigest()
    if key not in _KEPT:
        if len(_KEPT) > 2:
            _KEPT.clear()
            _PICS.clear()
        with anim.still():
            _KEPT[key] = make(rng, W, H)
    still, info = _KEPT[key]
    bling._reach(still, W, H)
    doc = Doc(W, H, still.background)
    z = min(W, H) * 1e-4 * (1 + t)                                            # (so that it is known to change with time)
    doc.add("Art", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=still.background))
    doc.lit, doc.body = still.lit, still.body
    secs = anim.per_loop(1.0)

    def look(w, h):
        from PIL import Image
        k = min(1.0, 1440 / min(w, h)) if anim.opencv() is not None else min(1.0, 540 / min(w, h))
        a, b = round(w * k), round(h * k)
        im = Image.fromarray(np.clip(paint(still, key, a, b, t, secs) + 0.5, 0, 255).astype(np.uint8))
        return im if (a, b) == (w, h) else im.resize((w, h), Image.BICUBIC)
    doc.paint = look
    return doc, dict(info)


def picture(doc, key, names, w, h):
    """Only these layers of it (None: all), as an array."""
    at = (key, names, w, h)
    if at not in _PICS:
        import copy
        from .export import render
        d = copy.copy(doc)
        d.layers = [q for q in doc.layers if names is None or q[0] in names]
        d.width, d.height = doc.width, doc.height
        im = render(d, max(w, h), supersample=2).convert("RGB")
        _PICS[at] = np.asarray(im if im.size == (w, h) else im.resize((w, h)), F)
    return _PICS[at]


def _grain(key, w, h):
    at = (key, "grain", w, h)
    if at not in _PICS:
        from .ugkit import gauss
        g = np.random.default_rng(7)
        a = gauss(g.random((h, w)).astype(F), 0.7)
        b = gauss(g.random((h // 8 + 2, w // 8 + 2)).astype(F), 3.0)
        b = np.repeat(np.repeat(b, 8, 0), 8, 1)[:h, :w]
        f = lambda q: (q - q.mean()) / (q.std() + 1e-6)
        _PICS[at] = 0.040 * f(a) + 0.030 * f(b)
    return _PICS[at]


def sprayed(doc, key, w, h, t, secs):
    """First what is behind, then the glow and the black, the colours, the lights: each as the hand goes over the shirt."""
    steps = [("Cloth",), ("Cloth", "Behind"), ("Cloth", "Behind", "Glow", "Drop"), ("Cloth", "Behind", "Glow", "Drop", "Letters"), None]
    when = [(0.02, 0.24), (0.19, 0.40), (0.36, 0.62), (0.60, 0.76)]
    out = picture(doc, key, steps[0], w, h)
    x, y = np.arange(w, dtype=F) / w, (np.arange(h, dtype=F) / h)[:, None]
    for i, (a, b) in enumerate(when):
        if t <= a:
            break
        now = picture(doc, key, steps[i + 1], w, h)
        if t >= b:
            out = now
            continue
        u = (t - a) / (b - a) * 1.25 - 0.12
        way = x if i % 2 == 0 else 1 - x
        edge = way + 0.045 * np.sin(TAU * (2.2 * y + 9 * u)) + _grain(key, w, h)      # the hand goes up and down as it passes
        M = np.clip((u - edge) / 0.10 + 0.5, 0, 1)[..., None]
        out = out + (now - out) * M
    if t > 0.955:                                                             # a new shirt
        q = min(1.0, (t - 0.955) / 0.04)
        base = picture(doc, key, steps[0], w, h)
        out = out + (base - out) * (q * q * (3 - 2 * q))
    return out


def _cover(key, P, w, h, k):
    at = (key, "cover", w, h)
    if at not in _PICS:
        from PIL import Image, ImageDraw
        from .overprint import SC
        im = np.zeros((h * 2, w * 2), bool)
        for r in P:
            one = Image.new("1", (w * 2, h * 2))
            ImageDraw.Draw(one).polygon([(x / SC * k * 2, y / SC * k * 2) for x, y in r], fill=1)
            im ^= np.asarray(one)
        _PICS[at] = im.reshape(h, 2, w, 2).mean((1, 3)).astype(F)
    return _PICS[at]


def shimmer(doc, key, w, h, t, secs):
    """The foil catches other light all the time; the letters breathe a little, each in its turn."""
    from .ugkit import gauss
    cv = anim.opencv()
    still = picture(doc, key, ("Wall", "Stickers", "Big", "Under"), w, h)
    base, mid = still.copy(), getattr(doc, "mid", None)
    k = w / doc.width
    turns = max(1, round(secs / 6))
    for no, (V, part, back, lut, group) in enumerate(doc.foil):
        if mid and no == mid[0]:                                              # the border of the word lies on what is behind it
            base += (still - base) * _cover(key, mid[1], w, h, k)[..., None]
        s = back[2] * k
        rise = 0.0 if getattr(doc, "calm", False) else 0.010 * min(w, h) * math.sin(TAU * (turns * t + 0.11 * (no if group is None else group)))
        x0, y0 = back[0] * k, back[1] * k + rise
        nh, nw = part.shape
        c = V(TAU * turns * t)
        if lut is not None:                                                   # (else it is a colour by itself: neon90.py)
            c = lut[(np.clip(c, 0, 0.998) * len(lut)).astype(np.int32)]
        m = part
        a, b = max(0, int(x0) - 1), max(0, int(y0) - 1)
        X, Y = min(w, int(x0 + nw * s) + 2), min(h, int(y0 + nh * s) + 2)
        if X <= a or Y <= b:
            continue
        gx, gy = (np.arange(a, X, dtype=F) - x0) / s, (np.arange(b, Y, dtype=F) - y0) / s
        if cv is not None:
            mx, my = np.meshgrid(gx, gy)
            c = cv.remap(c, mx, my, cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)
            m = cv.remap(m, mx, my, cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)
        else:
            i, j = np.clip(gy, 0, nh - 1).astype(int)[:, None], np.clip(gx, 0, nw - 1).astype(int)[None]
            c, m = c[i, j], m[i, j]
        m = np.clip(m * 0.45 * max(1.0, s) + 0.5, 0, 1)                       # (its edge is sharp at every size)
        sub = base[b:Y, a:X]
        sub += (c - sub) * np.clip(m, 0, 1)[..., None]
    return base


def colours(cols):
    C = np.array([hex_to_rgb(c) for c in cols], F)
    x = np.linspace(0, len(C) - 1, 512)
    return np.stack([np.interp(x, np.arange(len(C)), C[:, i]) for i in range(3)], 1).astype(F)
