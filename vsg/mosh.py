"""Datamoshing: a video whose blocks keep moving the way they moved last, with the picture they had, until the next whole picture comes. The logo, the
balls, the background, the lightning or the liquid blobs melt away in blocks, and snap back.

Every frame is worked out by itself: a block says where its pixels came from a moment ago, and that is asked again and again. So it loops, and
frames can be drawn in any order."""
import contextvars
import functools
import math
import random

import numpy as np
from PIL import Image

from . import anim, glitches

TAU = math.tau
PARTS = ("logo", "page", "balls")
ROWS, BLOCK, STEPS = 288, 12, 16                                              # how fine it is worked out; the size of a block; how often it is asked
EXACT = contextvars.ContextVar("vector_studio_mosh_exact", default=False)       # ... to the dot, without any glow round them (bling, graffiti)
LETTERS = contextvars.ContextVar("vector_studio_mosh_letters", default=None)  # where the letters of this frame are, if that is known

CALM = contextvars.ContextVar("vector_studio_mosh_calm", default=False)       # not a logo: colours break only when asked for (on a light page they would lie all over it)


WAYS = {"auto": "Random", "drift": "Drifts one way", "drip": "Drips down", "burst": "Bursts outward", "suck": "Sucked into the middle", "swirl": "Swirls", "bands": "Slides in bands", "lost": "Blocks in the wrong place",
        "balls": "Dragged along by the balls", "smear": "Long streaks", "wave": "Rolls in waves", "zoom": "Blocks blow up"}
WHEN = {"auto": "Random", "come": "Melts, then snaps back", "hits": "Quick hits", "always": "All the time", "slow": "One long melt", "build": "Worse every time", "stutter": "Stutters"}
ROT = {"auto": "Random", "none": "As they are", "some": "A little broken", "lots": "Very broken", "ghost": "Other colors stuck in it"}
SIZE = {"auto": "Random", "usual": "Medium", "fine": "Small", "big": "Huge", "mixed": "Mixed"}


def chosen(how, seed):
    """how: "drip.hits.some" -> the same with nothing left to chance but what changes from one melting to the next."""
    way, when, rot = (how.split(".") + ["auto"] * 3)[:3] if how else ("auto",) * 3
    g = random.Random(f"mosh{seed}")
    a, b = g.choice(["come", "come", "come", "hits", "hits", "slow", "build", "stutter"]), g.choice(["none", "none", "some", "some", "lots", "ghost"])
    return way if way in WAYS else "auto", a if when not in WHEN or when == "auto" else when, b if rot not in ROT or rot == "auto" else rot


def sized(how, seed):
    q = (how.split(".") + ["auto"] * 4)[3] if how else "auto"
    return random.Random(f"size{seed}").choice(["usual", "usual", "big", "fine", "mixed"]) if q not in SIZE or q == "auto" else q


def grown(t, secs, when="come"):
    """(which time it melts, how far it is 0..1) at loop time t."""
    if t is None:
        return 0, 0.55
    secs = secs or 10.0
    if when == "always":                                                      # it breathes, and is never whole
        n = max(1, round(secs / 5.0))
        return 0, 0.42 + 0.30 * math.sin(TAU * n * t)
    if when == "slow":
        return 0, min(1.0, t / 0.92) ** 1.4 * 1.25
    if when == "hits":                                                        # there at once, and gone in a moment
        n = max(1, round(secs / 1.25))
        u, no = (t * n) % 1.0, int(t * n) % n
        return no, max(0.0, 1 - u / (0.35 + 0.3 * random.Random(no * 7 + 1).random())) ** 0.7 * 0.8
    if when == "stutter":                                                     # it sticks, and jumps on
        n = max(1, round(secs / 2.4))
        u = (t * n) % 1.0
        return int(t * n) % n, (0.0, 0.0, 0.30, 0.30, 0.62, 0.95, 0.50, 1.0)[int(u * 8)]
    if when == "build":
        n = max(2, round(secs / 1.8))
        no, u = int(t * n) % n, (t * n) % 1.0
        return no, (0.15 + 1.15 * no / (n - 1)) * min(1.0, max(0.0, u - 0.08) / 0.7) ** 1.2
    n = max(1, round(secs / 3.2))
    u = (t * n) % 1.0
    f = 0.0 if u < 0.16 else min(1.0, (u - 0.16) / 0.66)                      # whole for a moment, then it runs, stays, and is whole again
    return int(t * n) % n, f ** 1.25


@functools.lru_cache(maxsize=48)
def _drift(cols, seed, no, way, size="usual"):
    """Where the pixels of the blocks go: (down, across) for every pixel of the small page, in its pixels at each asking."""
    g = np.random.default_rng(abs(hash((int(seed) % 2 ** 31, no))) % 2 ** 32)
    BLOCK = {"fine": 6, "big": 24}.get(size, 12)
    r, c = ROWS // BLOCK, math.ceil(cols / BLOCK)
    a, s = g.uniform(0, TAU), g.choice([-1, 1])
    y, x = np.mgrid[0:r, 0:c].astype(np.float32)
    y, x = (y + 0.5) / r - 0.5, ((x + 0.5) / c - 0.5) * cols / ROWS
    p = g.uniform(0, TAU, 4)
    kind = way if way != "auto" else g.choice(["drift", "drip", "swirl", "bands", "burst", "drift", "drip", "suck", "smear", "wave", "zoom"])
    if kind == "drift":                                                             # all one way
        vx, vy = math.cos(a) + 0.5 * np.sin(5 * y + p[0]), math.sin(a) + 0.5 * np.sin(5 * x + p[1])
    elif kind == "drip":                                                           # it runs down
        vx, vy = 0.35 * np.sin(7 * y + p[0]), 0.9 + 0.7 * np.sin(6 * x + p[1])
    elif kind in ("burst", "suck"):
        z = (1.0 if kind == "burst" else -0.8) * 1.5
        vx, vy = z * x + 0.35 * np.sin(6 * y + p[0]), z * 1.5 * y + 0.35 * np.sin(6 * x + p[1])
    elif kind == "smear":                                                     # a few rows of blocks are pulled out long, all the same way
        big_ = np.repeat(np.repeat(g.random((r // 3 + 1, c // 5 + 1)) < 0.42, 3, 0), 5, 1)[:r, :c]
        vx, vy = (s * 2.1 * math.cos(a * 0.12) * big_, 0.25 * big_) if g.random() < 0.6 else (0.25 * big_, 2.1 * big_)
        big = lambda v: np.repeat(np.repeat(v, BLOCK, 0), BLOCK, 1)[:ROWS, :cols].astype(np.float32)
        return big(vy), big(vx)
    elif kind == "wave":
        vx, vy = 0.5 * np.sin(11 * y + p[0]), 1.25 * np.sin(9 * x + p[1]) + 0.5 * np.sin(5 * y + p[2])
    elif kind in ("lost", "zoom"):                                                      # (they are put somewhere else in one go: see way)
        vx, vy = g.normal(0, 1.0, (r, c)), g.normal(0, 0.7, (r, c))
    elif kind == "swirl":                                                           # round and round
        vx, vy = -2.2 * s * y + 0.3 * np.sin(6 * x + p[0]), 2.2 * s * x + 0.3 * np.sin(6 * y + p[1])
    else:                                                                     # sideways, in bands
        vx, vy = 1.0 * np.sin(9 * y + p[0]), 0.35 * np.sin(5 * x + p[1])
    own = g.uniform(0.35, 1.5, (r, c))
    own[g.random((r, c)) < 0.16] = 0.0                                        # blocks that got nothing new stay as they are
    vx, vy = (vx + g.normal(0, 0.28, (r, c))) * own, (vy + g.normal(0, 0.28, (r, c))) * own
    if size == "mixed":                                                       # some of them four times as large
        lump = np.repeat(np.repeat(g.random((r // 4 + 1, c // 4 + 1)) < 0.4, 4, 0), 4, 1)[:r, :c]
        four = lambda v: np.where(lump, np.repeat(np.repeat(v[::4, ::4], 4, 0), 4, 1)[:r, :c], v)
        vx, vy = four(vx), four(vy)
    big = lambda v: np.repeat(np.repeat(v, BLOCK, 0), BLOCK, 1)[:ROWS, :cols].astype(np.float32)
    return big(vy), big(vx)


def _dragged(cols, h):
    """The balls push the picture round with them (a field that moves as they do), or None: there are none."""
    from .bolts import SEEN
    B = SEEN.get("balls")
    B = B() if callable(B) else B
    if not B:
        return None
    r, c = ROWS // BLOCK, math.ceil(cols / BLOCK)
    y, x = (np.mgrid[0:r, 0:c].astype(np.float32) + 0.5) * BLOCK / ROWS
    vx, vy = np.zeros((r, c), np.float32), np.zeros((r, c), np.float32)
    for bx, by, q, no in B:
        dx, dy, q = x - bx / SEEN["H"], y - by / SEEN["H"], q / SEEN["H"]
        d = np.hypot(dx, dy) + 1e-4
        f = np.exp(-(d / (2.6 * q + 0.03)) ** 2) * 2.3
        s = 1 if no % 2 else -1
        vx += f * (dx / d * 0.55 - s * dy / d)
        vy += f * (dy / d * 0.55 + s * dx / d)
    own = np.random.default_rng(r * c).uniform(0.5, 1.4, (r, c))
    big = lambda v: np.repeat(np.repeat(v * own, BLOCK, 0), BLOCK, 1)[:ROWS, :cols].astype(np.float32)
    return big(vy), big(vx)


def way(w, h, seed, t, secs, much=None, how=""):
    """Where every pixel of a picture w x h comes from: (rows, columns), or None while it is whole."""
    kind, when, _rot = chosen(how, seed)
    no, f = grown(t, secs, when)
    if f <= 0.004:
        return None
    cols = max(BLOCK, round(ROWS * w / h))
    size = sized(how, seed)
    B_ = {"fine": 6, "big": 24}.get(size, 12)
    got = _dragged(cols, h) if kind == "balls" else None
    vy, vx = got or _drift(cols, seed, no, "swirl" if kind == "balls" else kind, size)
    from . import params
    k = f * 0.17 * ROWS / STEPS * max(0.1, min(3.0, params.get().fx_mosh if much is None else much))
    y0, x0 = np.mgrid[0:ROWS, 0:cols].astype(np.float32)
    y, x = y0.copy(), x0.copy()
    for _ in range(STEPS if kind not in ("lost", "zoom") else 0):
        j, i = np.clip(y, 0, ROWS - 1).astype(np.int32), np.clip(x, 0, cols - 1).astype(np.int32)
        y, x = y - k * vy[j, i], x - k * vx[j, i]
    if kind == "lost":                                                        # more and more blocks
        some = np.random.default_rng(int(seed) % 2 ** 31 + no).random((ROWS // B_, math.ceil(cols / B_))) < 0.75 * f
        some = np.repeat(np.repeat(some, B_, 0), B_, 1)[:, :cols]
        y, x = y0 - some * np.round(vy) * 24, x0 - some * np.round(vx) * 24
    if kind == "zoom":                                                        # every block shows a piece of itself, larger and larger
        cy, cx = (y0 // B_ + 0.5) * B_, (x0 // B_ + 0.5) * B_
        z = 1 / (1 + np.minimum(6.0, 2.6 * f * np.abs(vx) ** 1.5))
        y, x = cy + (y0 - cy) * z + vy * f * B_ * 0.5, cx + (x0 - cx) * z
    q = h / ROWS
    dy, dx = np.round((y - y0) * q).astype(np.int32), np.round((x - x0) * q).astype(np.int32)
    J, I = np.minimum(np.arange(h) * ROWS // h, ROWS - 1), np.minimum(np.arange(w) * cols // w, cols - 1)
    return np.clip(np.arange(h)[:, None] + dy[J][:, I], 0, h - 1), np.clip(np.arange(w)[None] + dx[J][:, I], 0, w - 1)


def mosh(a, on, seed, t, secs, much, how):
    """(the picture, where a part of it is) as they are now."""
    h, w = a.shape[:2]
    m = way(w, h, seed, t, secs, much if on is not None else 0.6 * much, how)      # (all of it at once: gentler, or nothing can be read)
    if m is None:
        return a, on
    out = a[m]
    _k, when, rot = chosen(how, seed)
    if rot == "ghost":                                                        # pieces of a picture in other colours that never went away
        no, f = grown(t, secs, when)
        g = np.random.default_rng(int(seed) % 2 ** 31 + 311 * no)
        r, c = ROWS // BLOCK, math.ceil(max(BLOCK, round(ROWS * w / h)) / BLOCK)
        lump = np.asarray(Image.fromarray(g.random((r // 4 + 2, c // 4 + 2)).astype(np.float32)).resize((c, r), Image.BICUBIC)) + g.normal(0, 0.07, (r, c))
        J, I = np.arange(h) * r // h, np.minimum(np.arange(w) * round(ROWS * w / h) // w // BLOCK, c - 1)
        on_ = (lump < 0.10 + 0.42 * min(1.0, f))[J][:, I]
        other = out[..., [(1, 2, 0), (2, 0, 1)][int(g.integers(0, 2))]]
        out = np.where(on_[..., None], other, out)
    elif rot != "none":                                                         # the colours of some blocks went wrong on the way
        no, f = grown(t, secs, when)
        cols = max(BLOCK, round(ROWS * w / h))
        g = np.random.default_rng(int(seed) % 2 ** 31 + 977 * no)
        r, c = ROWS // BLOCK, math.ceil(cols / BLOCK)
        off = g.normal(0, 1, (r, c, 3)) + 1.2 * g.normal(0, 1, (1, 1, 3))
        off -= off @ np.array([0.3, 0.59, 0.11])[:, None]                     # (as light as before)
        off *= (g.random((r, c, 1)) < (0.22 if rot == "some" else 0.62) * min(1.0, 1.4 * f)) * (70 if rot == "some" else 95)
        J, I = np.arange(h) * r // h, np.minimum(np.arange(w) * cols // w // BLOCK, c - 1)
        lit = 0.06 + 0.94 * out.max(2, keepdims=True) / 255                   # not much of it on black
        out = np.clip(out + off.astype(np.float32)[J][:, I] * lit, 0, 255).astype(np.uint8)
    return out, None if on is None else on[m]


def told(p):
    """What the settings say of it: "drip.hits.some"."""
    get = (lambda k: p.get(k, "auto")) if isinstance(p, dict) else (lambda k: getattr(p, k, "auto"))
    return ".".join(get("fx_mosh_" + k) or "auto" for k in ("way", "when", "rot", "size"))


def melt(kind, img, mask, grain=1):
    """A picture and a part of it, spoilt the way the design that is being drawn has it."""
    from . import params
    way_, when, rot, size = told(params.get()).split(".")
    how = ".".join((way_, when, "none" if CALM.get() and rot == "auto" else rot, size))
    return glitches.spoil(kind, img, mask, anim._SEED.get() or 0, anim.t(), anim._SECS.get(), params.get().fx_mosh, grain, how)


def layer(under, over, seed, t, secs):
    """over = under with something laid on it (lightning, blobs): that something melts, what is under it doesn't."""
    h, w = under.shape[:2]
    m = way(w, h, int(seed or 0) + 77, t, secs)
    if m is None:
        return over
    on = np.abs(over.astype(np.int16) - under).max(2) > 26
    return np.where(on[m][..., None], over[m], over)


def _told_fx(p, what, style):
    """The settings of a logo that leaves its effects to chance, with those that it draws."""
    from . import batch, params, press
    category, seed, W, H, mood, season = what
    made = {}
    tok = params.MADE.set(made)
    try:
        batch.make_one(batch.CATEGORIES[category][1], style, seed, W, H, mood, season, press._with(p, {"ride": "none", "fire_top": "none", "lava_top": "none", "bolt_top": "none"}))
    finally:
        params.MADE.reset(tok)
    return press._with(p, {k: made[k] for k in ("fx_all", "fx_logo", "fx_page") if k in made})


def split(p, module, style, what=None):
    """Logos that are drawn only once for a video can't melt as they are drawn, and dots or pixels must not turn with them: every effect comes after all
    movement. (The settings without it, "mosh:logo=sort,page=dither~how much~how coarse~how it melts~quality")."""
    from . import press, sway
    get = (lambda k: p.get(k, "none")) if isinstance(p, dict) else (lambda k: getattr(p, k, "none"))
    if p is None or anim.is_live(style) or str(module).rsplit(".", 1)[-1] not in ("metal", "graffiti", "bling"):
        return p, None
    kinds = set(glitches.NAMES)
    if style in sway.SOLID or style in sway.GRAF:
        if get("bling_on") == "none":
            kinds |= {*press.REAL, "jpeg"}
            if what and any(get("fx_" + k) in ("random", "mix") for k in ("all", "logo", "page")):
                p = _told_fx(p, what, style)
    on = []
    whole = get("fx_all") if get("fx_all") in kinds else None
    out = {"fx_all": "none"} if whole else {}
    for k in PARTS:
        v = get("fx_" + k) or "none"
        if v in kinds or whole and v in ("none", "auto", "mix"):
            on.append(f"{k}={v if v in kinds else whole}")
            out["fx_" + k] = "none"
    if style == "metal_holo" and get("fx_logo") == "none" and "logo" not in "".join(on):      # its foil goes on every frame: the colours run
        on.append("key=" + (get("mh_foil") if get("mh_foil") == "oil" else "holo"))
        out["mh_foil"] = "bare"
    if not on:
        return p, None
    return press._with(p, out), "mosh:" + ",".join(on) + f"~{float(p.get('fx_mosh', 1.0) if isinstance(p, dict) else p.fx_mosh):.2f}~" + {"fine": "0", "coarse": "2"}.get(get("fx_grain"), "1") + "~" + told(p) + f"~{float(p.get('fx_quality', 1.0) if isinstance(p, dict) else p.fx_quality):.2f}"


def over_frame(a, spec, seed, t, secs):
    """The parts of a finished frame that were asked for, moshed."""
    spec, much, grain, how, *more = spec.split("~")
    if more:
        import contextvars

        from . import params

        def go():
            params.use(params.RenderParams(fx_quality=float(more[0])))
            return over_frame(a, "~".join((spec, much, grain, how)), seed, t, secs)
        return contextvars.copy_context().run(go)
    from . import press
    spoil = lambda kind, a, M, seed: glitches.spoil(kind, a, M, seed, t, secs, much, int(grain), how) if kind in glitches.DO else press._whole(a, kind, int(grain), M)
    on = dict(q.split("=") for q in spec.split(","))
    h, w = a.shape[:2]
    if "key" in on:
        a = press.iris.keyed(a, on.pop("key"), int(seed or 0), t, secs, float(much))
        if not on:
            return np.ascontiguousarray(a)
    if on.get("page") in press.FOILED:
        on["page"] = press.iris.behind(on["page"], on.get("logo"), press.iris.is_dark(a))
    if len(set(on.values())) == 1 and "logo" in on and "page" in on:
        return np.ascontiguousarray(spoil(on["logo"], a, None, seed)[0])
    M = LETTERS.get()
    if M is None or M.shape != (h, w):
        from .bolts import Logo
        M = np.asarray(Image.fromarray(Logo(a).M * 255).resize((w, h), Image.BILINEAR))
    M0 = M.astype(np.float32) / 255
    M = glitches.only(a, M0)
    if on.get("logo") in press.FOILED:
        M = press.iris.letters(a, M0, M)
    out = a
    if "page" in on:
        b = spoil(on["page"], a, None, seed)[0]
        out = np.where(M[..., None] > 0.45, a, b)
    if "logo" in on:
        if on["logo"] in press.FOILED:                                        # (it has soft edges)
            return np.ascontiguousarray(spoil(on["logo"], out, M, seed + 1)[0])
        b, k = spoil(on["logo"], a, M, seed + 1)
        out = np.where(k[..., None] > 0.45, b, out)
    return np.ascontiguousarray(out)
