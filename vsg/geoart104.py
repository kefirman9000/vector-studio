"""A grindcore logo that is part of the lava (own designs). Letters and wax are one liquid: where a lump comes near they run together, it
passes straight through, its colour soaks into the letters and is left behind, and they stand in it as ridges, so that the word can
always be read. The wax does not mind the letters: it rises and sinks as if they weren't there."""
import math

import numpy as np

from . import anim, clay, params
from .core import Doc, Shape, mix, polygon
from .geoart61 import _out, _pixels
from .geoart103 import _colours, _hsv, _rgb, _shapes
from .overprint import SC, _to_path

TAU = math.tau
_KEPT = {}
FINISH = ["wax", "wax", "gloss", "gloss", "chrome", "glow"]


def _make(rng, W, H):
    from . import geoart92, metalfin
    from .geoart99 import _field
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    nm, dark, C, _hot = _colours(rng)
    word = geoart92._word(rng)
    with anim.still():
        U = geoart92._logo(rng, W, H, ch([q for q in geoart92.LOOKS if q not in ("metal_cells", "metal_web")] + ["metal_blade"]), word)
    a, b, c, d = metalfin.bounds(U)
    f = min(0.92 * W * SC / (c - a), 0.80 * H * SC / (d - b)) * metalfin.size()
    U = [[(int(W / 2 * SC + (x - (a + c) / 2) * f), int(H / 2 * SC + (y - (b + d) / 2) * f)) for x, y in r] for r in U]
    wide = W / m
    n = max(5, round(ch([7, 8, 9, 10]) * (wide / 1.78) ** 0.8))
    lumps = []
    for i in range(n):                                                        # x, size, where it begins, how far it goes, how it leans, and when
        r = v(0.075, 0.145)
        lumps.append(((i + 0.5 + v(-0.35, 0.35)) / n * wide, r, (i * 0.382 + v(-0.10, 0.10)) % 1.0, v(0.60, 0.72), v(-0.10, 0.10), v(0, 1), v(0.85, 1.25)))
    # letters and wax are never of one colour
    ia = rng.randrange(6)
    ib = max((k for k in range(6) if k != ia), key=lambda k: np.abs(_rgb(C[k]) - _rgb(C[ia])).sum() + v(0, 0.4))
    return dict(fat=0.0045, nm=nm, dark=dark, C=C, U=U, word=word, lumps=lumps, a=C[ia], b=C[ib], rest=[C[k] for k in range(6) if k not in (ia, ib)], hot=_hsv(v(0, 1), v(0, 0.12), 1.0), look=ch(["smooth", "smooth", "smooth", "dither", "dither"]),
                finish=ch(FINISH), field=_field(rng, W, H) if rng.random() < 0.88 else None, near=v(0.011, 0.018), sun=ch([-1, 1]), slow=v(12, 15), wob=(v(5, 9), v(4, 8), v(0, TAU), v(0, TAU)), px=m / ch([240, 270]), seed=rng.randrange(10 ** 9), dim=v(0.38, 0.64), W=W, H=H)


def _far_from(d, w, h):
    """How deep inside the letters every place lies (below 0: how far outside), in lengths of the short side."""
    key = (id(d), w, h)
    if key not in _KEPT:
        from .export import render
        from .geoart92 import _far, _soft
        doc = Doc(d["W"], d["H"], "#000000")
        doc.add("x", Shape(_to_path(d["U"]), fill="#FFFFFF", evenodd=True))      # (holes are holes, whichever way round they were drawn)
        M = np.asarray(render(doc, max(w, h), supersample=2).convert("L").resize((w, h))).astype(np.float32) / 255
        on = M > 0.5
        try:
            import cv2
            o, i = (cv2.distanceTransform(q.astype(np.uint8), cv2.DIST_L2, 5) for q in (~on, on))
        except ImportError:
            o, i = _far(on), _far(~on)
        D = np.where(on, i - 0.5, 0.5 - o) + (M - 0.5) * 0.5
        D = _soft(D, 1).astype(np.float32) / min(w, h)
        thick = float(np.percentile(D[D > 0], 80)) if (D > 0).any() else 0.0
        _KEPT[key] = D + d["fat"] * min(1.0, max(0.1, (0.020 - thick) / 0.008))         # (thin letters a little bolder all round: they would drown)
    return _KEPT[key]


def _show(d, w, h):
    """The liquid of this moment on w x h places: (how much of a place it covers, its light 0..1, how much of it is the letters')."""
    t = anim.t()
    T, m = t or 0.0, min(w, h)
    D = _far_from(d, w, h)
    x = (np.arange(w, dtype=np.float32)[None] + 0.5) / m
    y = (np.arange(h, dtype=np.float32)[:, None] + 0.5) / m
    H = h / m
    k = anim.per_loop(d["slow"])
    # ---- the wax: a pool below, one above, lumps that go from one to the other and back
    fall = lambda z: 0.0021 / (z * z + 1.0e-3)
    a, b, pa, pb = d["wob"]
    F = fall(H + 0.022 - y + 0.012 * np.sin(a * x + pa + TAU * k * T)) + fall(y + 0.022 + 0.012 * np.sin(b * x + pb - TAU * k * T))
    F = np.broadcast_to(F, (h, w)).astype(np.float32).copy()
    drag = np.zeros((h, w), np.float32)
    for lx, r, p, far, side, q, long in d["lumps"]:
        u = TAU * (k * T + p)
        cy, cx = H / 2 + far * H * math.sin(u), lx + side * math.sin(TAU * (k * T + q))
        if cy < -3.2 * r or cy > H + 3.2 * r:
            continue
        go = math.cos(u)
        s = 1 + 0.22 * long * go * go                                         # it is drawn out while it travels
        g = r * r / ((x - cx) ** 2 * s + (y - cy) ** 2 / s + 1e-4)
        g = np.where(g < 0.06, 0, g - 0.06)                                   # (it ends somewhere: far lumps don't add up)
        F += g
        drag += np.minimum(g, 1.2) * go
    # ---- the letters give a little, as something soft does: they are drawn along where the wax goes through them
    sway = 0.0035 * np.sin(9 * x + 5 * y + TAU * anim.per_loop(5) * T) if t is not None else 0 * x * y
    dy = np.clip(drag, -1.4, 1.4) * 0.011 + sway
    j = np.clip(np.arange(h)[:, None] - dy * m, 0, h - 1.001)
    j0 = j.astype(np.int32)
    f = (j - j0).astype(np.float32)
    i = np.arange(w)[None]
    D = D[j0, i] * (1 - f) + D[j0 + 1, i] * f
    G = np.exp(np.clip(D / d["near"], -9, 1.6)).astype(np.float32)            # 1 at their edge, and quickly less outside
    A = F + G                                                                 # one liquid
    # ---- its shape: lumps are domes, letters are ridges, also inside a lump
    dome = np.sqrt(np.clip(1 - 1 / np.maximum(F + 0.25 * G, 1), 0, 1))
    ridge = 1 - np.exp(-np.clip(D + d["near"] * 0.25, 0, None) / (d["near"] * 0.95))
    all_ = np.sqrt(np.clip(1 - 1 / np.maximum(A, 1), 0, 1))
    Z = 0.085 * dome + 0.030 * ridge + 0.016 * all_
    if m > 400:
        Z = clay_soft(Z)
    gy, gx = np.gradient(Z)
    nx, ny = -gx * m, -gy * m
    n = 1 / np.sqrt(nx * nx + ny * ny + 1)
    nx, ny = nx * n, ny * n
    sx, sy, sz = 0.50 * d["sun"], -0.62, 0.60
    lit = np.clip(nx * sx + ny * sy + n * sz, 0, 1)
    hx, hy, hz = sx * 0.56, sy * 0.56, 0.895
    q = math.sqrt(hx * hx + hy * hy + hz * hz)
    glint = np.clip((nx * hx + ny * hy + n * hz) / q, 0, 1)
    how = d["finish"]
    warm = 0.10 * (y / H - 0.5)                                               # the lamp is below
    if how == "chrome":
        e = 0.5 + 0.5 * np.sin(5.2 * ny + 2.2 * nx + 1.2)
        L = 0.10 + 0.62 * e * (0.45 + 0.55 * lit) + 0.9 * np.clip((glint - 0.955) / 0.035, 0, 1)
    elif how == "glow":
        L = 0.34 + 0.42 * (1 - n) + 0.24 * lit + 0.7 * np.clip((glint - 0.97) / 0.025, 0, 1)
    elif how == "gloss":
        L = 0.10 + 0.60 * lit + 0.95 * np.clip((glint - 0.962) / 0.028, 0, 1) + 0.10 * (1 - n)
    else:
        L = 0.15 + 0.62 * lit + 0.30 * np.clip((glint - 0.90) / 0.09, 0, 1) ** 2
    slope = np.hypot(*np.gradient(A)) + 1e-6
    cover = np.clip((A - 1) / slope + 0.5, 0, 1)
    own = np.clip((D + d["near"] * 0.55) / (d["near"] * 0.9), 0, 1)           # the letters' colour, and the wax in them where it goes through
    own = own * (1 - 0.42 * np.clip((F - 0.55) / 0.9, 0, 1))
    return cover.astype(np.float32), np.clip(L + warm, 0, 1).astype(np.float32), own.astype(np.float32), A


def clay_soft(Z):
    try:
        import cv2
        return cv2.GaussianBlur(Z.astype(np.float32), (0, 0), 1.1)
    except ImportError:
        return Z


def _ramp(d, c):
    return [mix(mix(c, d["dark"], 0.72), "#1A0626", 0.25), mix(c, d["dark"], 0.36), c, mix(c, d["hot"], 0.45), d["hot"]]


def _tone(ramp, L):
    P = np.array([_rgb(c) for c in ramp], np.float32)
    v = np.clip(L, 0, 1) * (len(ramp) - 1)
    i = np.minimum(v.astype(np.int32), len(ramp) - 2)
    f = (v - i)[..., None]
    return P[i] * (1 - f) + P[i + 1] * f


def _behind(d, w, h):
    """What runs behind it, 0..1, w x h x 3."""
    from PIL import Image
    t = anim.t()
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    if not d["field"]:
        c = _tone([d["dark"], mix(d["dark"], d["rest"][0], 0.30), mix(d["dark"], d["rest"][1], 0.60), mix(d["dark"], d["rest"][2], 0.80)], np.broadcast_to(y ** 1.4, (h, w)))
        return c
    from .geoart76 import _gone
    from .geoart98 import N, _paint
    from .geoart99 import _ring

    class Bare:
        W, H, m, kind, kinds = d["W"], d["H"], min(d["W"], d["H"]), "glass", ["glass"] * 64
    cl = [mix(c, d["dark"], 1 - d["dim"]) for c in d["rest"]]
    k = min(1.0, 540 / min(w, h))
    im = _paint(("lava logo", d["seed"]), d["field"][0], _ring(cl), cl[0], [], Bare, 0.0 if t is None else _gone(t, anim.seconds()) / N, max(1, round(w * k)), max(1, round(h * k)))
    return np.asarray(im.convert("RGB").resize((w, h), Image.BICUBIC)).astype(np.float32) / 255


def _smooth(d, w, h):
    cover, L, own, A = _show(d, w, h)
    back = _behind(d, w, h)
    m = min(w, h)
    dy, dx = round(0.018 * m), round(-0.012 * m * d["sun"])                   # its shadow on what lies behind
    sh = np.zeros_like(cover)
    sh[dy:, max(0, dx):w + min(0, dx)] = cover[:h - dy, max(0, -dx):w - max(0, dx)]
    back = back * (1 - 0.55 * sh[..., None])
    glow = np.clip((A - 0.45) / 0.55, 0, 1) ** 2 * (1 - cover)                # it lights what is near it
    back = back + (_rgb(d["b"]) - back) * (glow * (0.40 if d["finish"] == "glow" else 0.16))[..., None]
    o = own[..., None]
    c = _tone(_ramp(d, d["b"]), L) * (1 - o) + _tone(_ramp(d, d["a"]), L * 1.06 + 0.02) * o
    k = cover[..., None]
    return np.clip(back * (1 - k) + c * k, 0, 1) * 255


def _dots(d, cols, rows):
    """In dithered pixels: (numbers, colours)."""
    from .geoart99 import _set
    cover, L, own, _A = _show(d, cols, rows)
    th = clay.screen(rows, cols)
    m = min(cols, rows)
    dy, dx = round(0.018 * m), round(-0.012 * m * d["sun"])
    on = cover > 0.5
    sh = np.zeros_like(on)
    sh[dy:, max(0, dx):cols + min(0, dx)] = on[:rows - dy, max(0, -dx):cols - max(0, dx)]
    cl = list(dict.fromkeys([mix(c, d["dark"], 1 - d["dim"]) for c in d["rest"]] + [d["dark"]])) if d["field"] else [d["dark"], mix(d["dark"], d["rest"][0], 0.30), mix(d["dark"], d["rest"][1], 0.60), mix(d["dark"], d["rest"][2], 0.80)]
    I = _set((_behind(d, cols, rows) * 255).astype(np.uint8), cl).astype(int)
    n = len(cl)
    cl = cl + [mix(c, "#000000", 0.5) for c in cl]
    I = np.where(sh & ~on, I + n, I)
    turned = np.roll(th, (3, 5), (0, 1))                                      # (another part of the screen: two dithers in step would hide one another)
    for c, at in ((d["b"], on & (own <= turned)), (d["a"], on & (own > turned))):
        R = _ramp(d, c)
        z = np.clip(np.floor(L * (len(R) - 1) + th * 0.998), 0, len(R) - 1).astype(int)
        I = np.where(at, z + len(cl), I)
        cl = cl + R
    return I, cl


def grind_lava(rng, W, H, pal=None):
    state = (rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        _KEPT.clear()
        _KEPT.update(d=_make(rng, W, H), after=rng.getstate(), key=state)
    d = _KEPT["d"]
    rng.setstate(_KEPT["after"])
    doc, m, t = Doc(W, H, d["dark"]), min(W, H), anim.t()
    live = t is not None or anim.QUICK.get()
    if d["look"] == "dither":
        px = d["px"]
        I, cl = _dots(d, math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6))
        if live:
            clay.show(doc, I, cl, px)
        else:
            _pixels(doc, "Pixels", I + 1, px, [None] + cl, W, H)
    elif live:
        z = m * 1e-4 * (1 + (t or 0.0))
        doc.add("Lava", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=d["dark"]))

        def paint(w, h):
            from PIL import Image
            k = min(1.0, 900 / min(w, h))
            tok = anim._T.set(t)
            try:
                im = Image.fromarray(_smooth(d, round(w * k), round(h * k)).astype(np.uint8))
            finally:
                anim._T.reset(tok)
            return im if im.size == (w, h) else im.resize((w, h), Image.BICUBIC)
        doc.paint = paint
    else:
        k = 760 / m
        doc.background = _shapes(doc, _smooth(d, round(W * k), round(H * k)), W, H, 30)
    word = d["word"].title()
    how = {"wax": "Molten Wax", "gloss": "Glossy Liquid", "chrome": "Liquid Metal", "glow": "Glowing Lava"}[d["finish"]]
    grain = "Dithered Pixel" if d["look"] == "dither" else "Smooth 3D"
    title = f"{word} Grindcore Lettering Melting Into Lava, {how}, {d['nm']} Colors, {grain} Death Metal Typography With Flowing Blobs"
    inf = _out("grind_lava", f"{word} Lava Metal Lettering", title, [f"{word} Liquid Metal Lettering", "Melting Grindcore Lettering", "Lava Death Metal"], f"The word {word} in thorny lettering, part of the lava that flows through it.",
               ["metal", "death metal", "grindcore", "lava", "liquid", "melting", "lava lamp", "blobs", "psychedelic", "trippy", "lettering", "typography", "fluid", "dither" if d["look"] == "dither" else "3d", d["nm"].lower()], [d["a"], d["b"], d["rest"][0]], d["dark"])
    inf["own_page"] = True
    return doc, inf


METAL = {"grind_lava": "Grindcore melted into lava"}
METALS = {"grind_lava": grind_lava}
