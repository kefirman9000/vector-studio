"""Faster videos for things that glide while their shapes stand still for a few pictures (the toy bricks afloat, bricks5.py and bricks6.py):
every thing is drawn once for each new shape, as a cut-out twice as fine as the video, and then only laid down where it is at the moment.
A style that takes part puts each thing on a layer of its own and tells where it is (tell); asked only for the places (ONLY), it draws nothing."""
import contextvars

STYLES = {"brick_blob", "brick_lava", "brick_planets", "brick_drift"}
ONLY = contextvars.ContextVar("glide_only", default=False)
_POSE = {}                                                                     # per worker: the cut-outs of the shape shown now


def tell(doc, pose, name=None, X=0.0, Y=0.0, size=1.0):
    """The style says: at this moment I show my shape number `pose`, and the thing on the layer `name` has its middle at (X, Y) and is `size` large."""
    if not hasattr(doc, "told"):
        doc.told = []
    doc.pose = pose
    if name is not None:
        doc.told.append((name, X, Y, size))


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
    from . import anim, press, raster_cairo
    return style in STYLES and motion == "none" and raster_cairo.available() and anim.opencv() is not None and not press.wanted(params)


def _places(mod, style, seed, W, H, mood, season, params, tt, act, secs):
    """The page as it is at tt, without anything drawn on it."""
    from . import anim, batch
    toks = [(v, v.set(q)) for v, q in ((ONLY, True), (anim._T, tt), (anim._SEED, seed), (anim._ACT, act if act in ("calm", "lively", "clay") else None), (anim._SECS, secs))]
    try:
        return batch.make_one(mod, style, seed, W, H, mood, season, params)[0]
    finally:
        for v, q in reversed(toks):
            v.reset(q)


def frame(mod, style, seed, W, H, mood, season, params, tt, act, secs, crop, rw):
    """One picture of the video as an array, rw wide on its long side."""
    import cv2
    import numpy as np

    from . import anim, press
    from .core import Doc
    from .export import render
    params = press.settle(params, style, seed)
    now = _places(mod, style, seed, W, H, mood, season, params, tt, act, secs)
    key = (style, seed, W, H, mood, repr(season), repr(params), act, secs, crop, rw, now.pose)
    if _POSE.get("key") != key:
        _POSE.clear()
        doc = anim.draw(mod, style, seed, W, H, mood, season, params, tt, act, secs, crop)[0]
        s = rw / max(doc.width, doc.height)
        at = {q[0]: q for q in getattr(doc, "told", [])}
        page = Doc(doc.width, doc.height, doc.background)
        page.layers = [q for q in doc.layers if q[0] not in at]
        fine = 2.0 if rw <= 2600 else 1.5
        cuts = {n: (*_cut_out(L, s * fine), *at[n][1:]) for n, L in doc.layers if n in at and L}
        _POSE.update(key=key, page=np.asarray(render(page, rw, supersample=2).convert("RGB")), cuts=cuts, s=s, k=s * fine)
    s, k = _POSE["s"], _POSE["k"]
    dx, dy = (crop[0], crop[1]) if crop else (0, 0)
    out = _POSE["page"].copy()
    h, w = out.shape[:2]
    for name, X, Y, size in now.told:
        got = _POSE["cuts"].get(name)
        if got is None:
            continue
        pic, x0, y0, X0, Y0, size0 = got                                      # (x0 and y0 are measured on the cropped page, X0 and Y0 on the whole one)
        g = size / size0
        a = s * g / k
        bx, by = s * (X - dx + (x0 + dx - X0) * g), s * (Y - dy + (y0 + dy - Y0) * g)
        l, t = max(0, int(bx) - 1), max(0, int(by) - 1)
        r, b = min(w, int(bx + pic.shape[1] * a) + 2), min(h, int(by + pic.shape[0] * a) + 2)
        if r <= l or b <= t:
            continue
        M = np.array([[a, 0, bx - l + a / 2 - 0.5], [0, a, by - t + a / 2 - 0.5]], np.float64)
        p = cv2.warpAffine(pic, M, (r - l, b - t), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        spot = out[t:b, l:r]
        rest = cv2.cvtColor(cv2.bitwise_not(p[..., 3]), cv2.COLOR_GRAY2RGB)
        out[t:b, l:r] = cv2.add(cv2.multiply(spot, rest, scale=1 / 255.0), cv2.cvtColor(p, cv2.COLOR_BGRA2RGB))
    return out
