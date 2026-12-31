"""Faster videos for things that glide while their shapes stand still for a few pictures (the toy bricks afloat, bricks5.py and bricks6.py):
every thing is drawn once for each new shape, as a cut-out twice as fine as the video, and then only laid down where it is at the moment.
A style that takes part puts each thing on a layer of its own and tells where it is (tell); asked only for the places (ONLY), it draws nothing."""
import contextvars
import math
import random

STYLES = {"brick_blob", "brick_lava", "brick_planets", "brick_drift", "brick_waves", "brick_rain", "brick_volt", "brick_fire", "brick_surge", "brick_orbit", "brick_isles", "brick_echo", "brick_burst", "brick_skyline", "brick_train", "brick_sea", "brick_rows", "brick_balloons", "brick_cake", "brick_bloom", "brick_parade", "brick_vortex", "brick_loops", "brick_melt", "brick_pop", "brick_stack", "brick_wall", "brick_ship", "brick_castle", "brick_volcano", "brick_rocket", "brick_fair", "brick_traffic", "brick_falls", "brick_fireworks", "brick_bouquet", "brick_food", "brick_afloat", "brick_layers"}
ONLY = contextvars.ContextVar("glide_only", default=False)
_POSE = {}                                                                     # per worker: the cut-outs of the shape shown now


_BEAT = {"n": None}                                                            # which picture of a film made by hand this is; None: it runs smoothly


def beat(n):
    _BEAT["n"] = n


def _nudged(told, wide):
    """Between two pictures somebody has moved every thing by hand: none stands quite as it stood. (Not what is large: the ground, a cake.)"""
    n = _BEAT["n"]
    if n is None:
        return told
    out = []
    for q in told:
        got = _POSE["cuts"].get(q[0])
        if got is None or got[0].shape[1] / _POSE["k"] * q[3] / got[5] > 0.30 * wide:
            out.append(q)
            continue
        g = random.Random(f"{q[0]} {n}")
        far = min(q[3] * 0.16, wide * 0.0011)
        out.append((*q[:1], q[1] + g.uniform(-far, far), q[2] + g.uniform(-far, far), *q[3:], math.radians(g.uniform(-0.7, 0.7))))
    return out


def tell(doc, pose, name=None, X=0.0, Y=0.0, size=1.0, part=None):
    """The style says: at this moment I show my shape number `pose`, and the thing on the layer `name` has its middle at (X, Y) and is `size` large.
    part: what it belongs to ("Letters", ..)."""
    if not hasattr(doc, "told"):
        doc.told = []
    doc.pose = pose
    if name is not None:
        doc.told.append((name, X, Y, size, part))


def _box(shapes):
    X, Y, w = [], [], 0.0
    for sh in shapes:
        w = max(w, sh.width) if sh.stroke else w
        for c in sh.path.cmds:
            X += c[1::2]
            Y += c[2::2]
    return min(X) - w, min(Y) - w, max(X) + w, max(Y) + w


def _cut_out(shapes, k):
    """(picture with its transparency, left and top in the measure of the page)"""
    from . import raster_cairo
    x0, y0, x1, y1 = _box(shapes)
    x0, y0 = x0 - 2 / k, y0 - 2 / k
    w, h = int((x1 - x0) * k) + 4, int((y1 - y0) * k) + 4
    return raster_cairo.cut_out(shapes, k, x0, y0, w, h), x0, y0


def usable(style, params, motion):
    """Can the frames of this video be made this way?"""
    from . import anim, raster_cairo
    get = (lambda k, z: params.get(k, z)) if isinstance(params, dict) else (lambda k, z: getattr(params, k, z))
    if style in ("brick_waves", "brick_rain") and params is not None and (get("word_set", 21) < 21 or style == "brick_waves" and get("brk_rise", "auto") == "smooth"):
        return False                                                          # (the first ones move without steps)
    return style in STYLES and motion == "none" and not (params and (params.get("fx_e_own") if isinstance(params, dict) else params.fx_e_own)) and raster_cairo.available() and anim.opencv() is not None


def _places(mod, style, seed, W, H, mood, season, params, tt, act, secs):
    """The page as it is at tt, without anything drawn on it."""
    from . import anim, batch
    toks = [(v, v.set(q)) for v, q in ((ONLY, True), (anim._T, tt), (anim._SEED, seed), (anim._ACT, act if act in ("calm", "lively", "clay") else None), (anim._SECS, secs))]
    try:
        return batch.make_one(mod, style, seed, W, H, mood, season, params)[0]
    finally:
        for v, q in reversed(toks):
            v.reset(q)


def _lay(out, told, dx, dy, s, only=None):
    """Lay the cut-outs down on a picture; s: how many of its dots to a unit of the page. only: ("Letters",): just how much they cover, on black."""
    import cv2
    import numpy as np
    k = _POSE["k"]
    h, w = out.shape[:2]
    for name, X, Y, size, part, *lean in told:
        got = _POSE["cuts"].get(name)
        if got is None or only and part not in (*only, "Front"):
            continue
        pic, x0, y0, X0, Y0, size0 = got[:6]                                  # (x0 and y0 are measured on the cropped page, X0 and Y0 on the whole one)
        g = size / size0
        a = s * g / k
        bx, by = s * (X - dx + (x0 + dx - X0) * g), s * (Y - dy + (y0 + dy - Y0) * g)
        more = int(abs(lean[0]) * max(pic.shape[:2]) * a) + 1 if lean else 0
        l, t = max(0, int(bx) - 1 - more), max(0, int(by) - 1 - more)
        r, b = min(w, int(bx + pic.shape[1] * a) + 2 + more), min(h, int(by + pic.shape[0] * a) + 2 + more)
        if r <= l or b <= t:
            continue
        M = np.array([[a, 0, bx - l + a / 2 - 0.5], [0, a, by - t + a / 2 - 0.5]], np.float64)
        if lean:                                                              # turned a little about its middle
            c, d, x, y = math.cos(lean[0]), math.sin(lean[0]), s * (X - dx) - l, s * (Y - dy) - t
            R = np.array([[c, -d], [d, c]])
            M = np.column_stack([R @ M[:, :2], R @ (M[:, 2] - [x, y]) + [x, y]])
        if only:
            c = cv2.warpAffine(pic[..., 3], M, (r - l, b - t), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            spot = out[t:b, l:r]
            out[t:b, l:r] = cv2.add(cv2.multiply(spot, cv2.bitwise_not(c), scale=1 / 255.0), c if part in only else np.zeros_like(c))
            continue
        p = cv2.warpAffine(pic, M, (r - l, b - t), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        spot = out[t:b, l:r]
        rest = cv2.cvtColor(cv2.bitwise_not(p[..., 3]), cv2.COLOR_GRAY2RGB)
        out[t:b, l:r] = cv2.add(cv2.multiply(spot, rest, scale=1 / 255.0), cv2.cvtColor(p, cv2.COLOR_BGRA2RGB))
    return out


def cover(w, h):
    """How much of each place of the frame made last belongs to its letters (0 to 1)."""
    import numpy as np
    if not _POSE:
        return np.zeros((h, w), np.float32)
    dx, dy, wide, _high = _POSE["window"]
    return _lay(np.zeros((h, w), np.uint8), _POSE["told"], dx, dy, w / wide, ("Letters",)).astype(np.float32) / 255


def stand(w, h, balls=False):
    """The same for all that flames stand behind: the letters and what is before them, or everything there is."""
    import numpy as np
    if not _POSE:
        return np.zeros((h, w), np.float32)
    dx, dy, wide, _high = _POSE["window"]
    return _lay(np.zeros((h, w), np.uint8), _POSE["told"], dx, dy, w / wide, ("Letters", "Front", "Behind") if balls else ("Letters", "Front")).astype(np.float32) / 255


NO_FX = {"fx_all": "none", "fx_logo": "none", "fx_balls": "none", "fx_page": "none", "fx_pool": ""}


def frame(mod, style, seed, W, H, mood, season, params, tt, act, secs, crop, rw):
    """One picture of the video as an array, rw wide on its long side."""
    import numpy as np

    from . import anim, press
    from .core import Doc
    from .export import render
    params = press.settle(params, style, seed)
    dressed = press.wanted(params) and press.takes(style)
    plain = press._with(params, NO_FX) if dressed else params
    beat(None)
    now = _places(mod, style, seed, W, H, mood, season, plain, tt, act, secs)
    n_ = _BEAT["n"]
    key = (style, seed, W, H, mood, repr(season), repr(plain), act, secs, crop, rw, now.pose)
    if _POSE.get("key") != key:
        _POSE.clear()
        doc = anim.draw(mod, style, seed, W, H, mood, season, plain, tt, act, secs, crop)[0]
        s = rw / max(doc.width, doc.height)
        at = {q[0]: q for q in getattr(doc, "told", [])}
        page = Doc(doc.width, doc.height, doc.background)
        page.layers = [q for q in doc.layers if q[0] not in at]
        fine = 2.0 if rw <= 2600 else 1.5
        cuts = {n: (*_cut_out(L, s * fine), *at[n][1:4]) for n, L in doc.layers if n in at and L}
        _POSE.update(key=key, page=np.asarray(render(page, rw, supersample=1 if page.shape_count() > 25000 else 2).convert("RGB")), cuts=cuts, s=s, k=s * fine,
                     window=(*(crop[:2] if crop else (0, 0)), doc.width, doc.height))
    dx, dy, w, h = _POSE["window"]
    beat(n_)
    _POSE["told"] = _nudged(getattr(now, "told", []), max(w, h))
    out = _lay(_POSE["page"].copy(), _POSE["told"], dx, dy, _POSE["s"])
    parts = getattr(now, "parts", None)
    if parts:
        near = [(x - dx, y - dy, r, no) for x, y, r, no in parts["round"]]
        from . import bolts
        own = parts.get("own")                                                # its letters are part of the page: it says itself where they are
        mine = (lambda a, b: own(a, b, (dx, dy, w))) if own else cover
        bolts.tell(w, h, near, mine, solid=True, stand=(lambda a, b, balls=False: mine(a, b)) if own else stand)                                         # for what is laid on the finished frame
        parts = {"logo": mine, "round": near}
    return _dress(out, parts, style, seed, params, tt, act, secs, w, h) if dressed else out


def _dress(out, parts, style, seed, params, tt, act, secs, w, h):
    """The effects that were asked for (press.py), on a finished frame."""
    import numpy as np
    from PIL import Image

    from . import anim, press
    from . import params as P
    from .core import Doc
    doc = Doc(w, h, "#000000")
    pic = Image.fromarray(out)
    doc.paint = lambda a, b: pic if pic.size == (a, b) else pic.resize((a, b))
    if parts:
        doc.parts = parts
    toks = [(v, v.set(q)) for v, q in ((anim._T, tt), (anim._SEED, seed), (anim._ACT, act if act in ("calm", "lively", "clay") else None), (anim._SECS, secs))]
    tok = P.use(params if isinstance(params, P.RenderParams) else P.RenderParams.from_dict(params or {}))
    try:
        press.dress(doc, None, style, seed)
        return np.asarray(doc.paint(out.shape[1], out.shape[0]).convert("RGB"))
    finally:
        P.reset(tok)
        for v, q in reversed(toks):
            v.reset(q)
