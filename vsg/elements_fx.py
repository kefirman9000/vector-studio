"""Effects on parts of a design that were picked by hand: one shape, the piece it belongs to, everything on its layer, or the background.
The setting fx_e_own holds them, "part=effect;part=effect". A part is told by its layer, the numbers of its shapes there, and where it stands:
    s|Waves|12|3|10-20-40-60      shape 3 of the 12 on the layer Waves, in that box (thousandths of the page)
    e|Icons|80|4-19|...           a piece made of shapes 4 to 19
    l|Icons                       the whole layer
    p                             the page and what fills it
In a video the same shapes are found in every frame by their numbers; where a frame has another number of them, those that stand in the box.
(Single blobs of the lava and dither styles have effects of their own: blobfx.)"""
import contextvars
from urllib.parse import quote, unquote

import numpy as np
from PIL import Image

from . import anim, params, press
from .core import Doc, Shape, polygon

KINDS = [k for k in press.LOGO_FX if k not in ("none", "random")]
ASKED = contextvars.ContextVar("vector_studio_elements_asked", default=False)
MOST = 300                    # a part that would need more runs of numbers than this is not offered
ORDER = "ples"                # what is told more exactly goes before what is told less


class Found(Exception):
    """Carries a design out of its drawing, before any effect."""


def can(style, category):
    """Styles whose parts can be picked: all that take effects, but not those that know their parts themselves, tiles and icons."""
    from . import batch
    if category not in batch.CATEGORIES or category in ("Metal band logos", "Bling lettering", "Flags of the world"):
        return False
    kind, _mod = batch.CATEGORIES[category]
    return kind not in ("pattern", "icons") and press.takes(style) and style not in press.SINGLE and style not in press.parted()


def picked(text):
    """{part: effect}"""
    out = {}
    for q in (text or "").split(";"):
        a, _c, k = q.rpartition("=")
        if a and a[0] in ORDER and k in KINDS:
            out[a] = k
    return out


def told(hand):
    return ";".join(f"{a}={k}" for a, k in hand.items())


def _asked(p):
    return picked(p.get("fx_e_own", "") if isinstance(p, dict) else getattr(p, "fx_e_own", ""))


# ---------------------------------------------------------------- which shapes
def _runs(L):
    out = []
    for i in sorted(L):
        if out and i == out[-1][1] + 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return out


def _seen(sh):
    return bool(sh.fill or sh.stroke and sh.width > 0)


def _fills_page(doc, sh):
    """Does the shape cover (nearly) all of the page?"""
    x0, y0, x1, y1 = sh.bbox()
    W, H = doc.width, doc.height
    if not sh.fill or min(x1, W) - max(x0, 0) < 0.9 * W or min(y1, H) - max(y0, 0) < 0.9 * H:
        return False
    return _mask(doc, [[True]], [("x", [sh])], 96).mean() > 0.75


def _box(doc, S):
    B = [s.bbox() for s in S]
    q = min(b[0] for b in B) / doc.width, min(b[1] for b in B) / doc.height, max(b[2] for b in B) / doc.width, max(b[3] for b in B) / doc.height
    return "_".join(str(max(-999, min(1999, round(v * 1000)))) for v in q)


def _which(doc, part):
    """[(layer, numbers of the shapes)] that belong to a part."""
    if part == "p":
        return [(n, [i for i, s in enumerate(S) if _fills_page(doc, s)]) for n, (_name, S) in enumerate(doc.layers)]
    how, name, *more = part.split("|")
    name = unquote(name)
    out = []
    for n, (q, S) in enumerate(doc.layers):
        if q != name:
            continue
        if how == "l":
            out.append((n, range(len(S))))
            continue
        many, runs, box = more
        if len(S) == int(many):
            out.append((n, [i for r in runs.split(".") for a, _d, b in [r.partition("-")] for i in range(int(a), int(b or a) + 1)]))
        else:
            x0, y0, x1, y1 = (int(v) / 1000 * z for v, z in zip(box.split("_"), (doc.width, doc.height) * 2))
            w, h, L = x1 - x0, y1 - y0, []
            for i, s in enumerate(S):
                a, b, c, d = s.bbox()
                if x0 <= (a + c) / 2 <= x1 and y0 <= (b + d) / 2 <= y1 and c - a <= 1.3 * w + 1 and d - b <= 1.3 * h + 1:
                    L.append(i)
            out.append((n, L))
    return out


def _mask(doc, on, layers, side, page=False):
    """How much of each place shows the shapes that are on: what lies over them hides them."""
    from .export import render
    d, L, any_ = Doc(doc.width, doc.height, "#FFFFFF" if page else "#000000"), [], page
    for (_n, S), O in zip(layers, on):
        for s, o in zip(S, O):
            any_ = any_ or o
            if any_ and _seen(s):
                c = "#FFFFFF" if o else "#000000"
                L.append(Shape(s.path, c if s.fill else None, c if s.stroke else None, s.width, s.cap, s.join, s.evenodd))
    d.layers = [("x", L)]
    return np.asarray(render(d, side, supersample=2).convert("L")).astype(np.float32) / 255


def _masks(doc, hand, side):
    """(the effect of the background, where that is, {effect: where it goes}); no part has what is told more exactly."""
    own, page = [[None] * len(S) for _n, S in doc.layers], "none"
    for part in sorted(hand, key=lambda q: ORDER.index(q[0])):
        if part == "p":
            page = hand[part]
        for n, L in _which(doc, part):
            for i in L:
                if i < len(own[n]):
                    own[n][i] = "@" if part == "p" else hand[part]
    on = lambda k: _mask(doc, [[q == k for q in O] for O in own], doc.layers, side, k == "@")
    out = {k: on(k) for k in dict.fromkeys(k for O in own for k in O if k and k != "@")}
    return page, on("@") if page != "none" else None, {k: M for k, M in out.items() if M.max() > 0.02}


# ---------------------------------------------------------------- what is under the pointer
def _hit(doc, x, y):
    """(layer, number) of the uppermost shape there, or None."""
    from . import raster_cairo as rc
    if not rc.available():
        return None
    ctx = rc.cairo.Context(rc.cairo.ImageSurface(rc.cairo.FORMAT_A8, 1, 1))
    near = min(doc.width, doc.height) * 0.004                                 # thin lines need not be hit exactly
    for n in range(len(doc.layers) - 1, -1, -1):
        S = doc.layers[n][1]
        for i in range(len(S) - 1, -1, -1):
            s = S[i]
            a, b, c, d = s.bbox()
            if not _seen(s) or not (a - near <= x <= c + near and b - near <= y <= d + near):
                continue
            ctx.new_path()
            rc._trace(ctx, s.path.cmds)
            ctx.set_fill_rule(rc.cairo.FILL_RULE_EVEN_ODD if s.evenodd else rc.cairo.FILL_RULE_WINDING)
            if s.fill and ctx.in_fill(x, y):
                return n, i
            if s.stroke and s.width > 0:
                ctx.set_line_width(max(s.width, 2 * near))
                if ctx.in_stroke(x, y):
                    return n, i
    return None


def _piece(doc, n, i):
    """The numbers of the shapes on that layer that hang together with shape i."""
    try:
        import cv2
    except ImportError:
        return [i]
    S = doc.layers[n][1]
    big = {j for j, s in enumerate(S) if _fills_page(doc, s)}
    if i in big:
        return [i]
    side = 900
    M = _mask(doc, [[j not in big for j in range(len(S))]], [("x", [s for s in S])], side)
    k = M.shape[1] / doc.width
    N, lab = cv2.connectedComponents((M > 0.35).astype(np.uint8), connectivity=4)
    wide = cv2.dilate(lab.astype(np.float32), np.ones((3, 3), np.uint8)).astype(int)      # (corners lie on the edge of a piece)

    def of(s):
        P = [(c[-2] * k, c[-1] * k) for c in s.path.cmds if len(c) > 1]
        P = P[::max(1, len(P) // 24)]
        L = [wide[int(y), int(x)] for x, y in P if 0 <= x < M.shape[1] and 0 <= y < M.shape[0]]
        L = [q for q in L if q]
        return max(set(L), key=L.count) if L else 0
    mine = of(S[i])
    return [j for j, s in enumerate(S) if j == i or mine and j not in big and of(s) == mine]


def raw(mod, style, seed, W, H, mood, season, p):
    """The design before any effect."""
    from . import batch
    a, b = ASKED.set(True), anim._SEED.set(seed)
    try:
        batch.make_one(mod, style, seed, W, H, mood, season, p)
    except Found as e:
        return e.args[0]
    finally:
        ASKED.reset(a)
        anim._SEED.reset(b)
    return None


def at(doc, u, v):
    """What can be picked at (u, v), 0..1 of the page, of a design from raw(): [(what to call it, the part)], the smallest first."""
    if doc is None:
        return []
    got, out = _hit(doc, u * doc.width, v * doc.height), []
    if got:
        n, i = got
        name, S = doc.layers[n]
        if not _fills_page(doc, S[i]):
            spec = lambda how, L: f"{how}|{quote(name, safe=' ')}|{len(S)}|{'.'.join(str(a) if a == b else f'{a}-{b}' for a, b in _runs(L))}|{_box(doc, [S[j] for j in L])}"
            piece = _piece(doc, n, i)
            out.append(("Just this shape", spec("s", [i])))
            if 1 < len(piece) < len(S) and len(_runs(piece)) <= MOST:
                out.append((f"This whole piece ({len(piece)} shapes)", spec("e", piece)))
        if len(S) > 1:
            out.append((f"Everything on the layer “{name}”", f"l|{quote(name, safe=' ')}"))
    out.append(("The background", "p"))
    return out


# ---------------------------------------------------------------- laying them on
def start(doc, p):
    """Called when a design is drawn and has no effects yet: keeps it as it is, if parts of it were picked."""
    if ASKED.get():
        raise Found(doc)
    hand = _asked(p)
    if not hand or getattr(doc, "paint", None) is not None:                   # (a painted frame has no parts)
        return None
    old = Doc(doc.width, doc.height, doc.background, doc.clip)
    old.layers = [(n, list(S)) for n, S in doc.layers]
    return old, hand


def lay(doc, info, kept, style, seed):
    """Put the effects on the picked parts, over whatever else was put on the design."""
    from .export import render
    old, hand = kept
    W, H = old.width, old.height
    p = params.get()
    fx = {"page": "none", "logo": "none", "balls": ["none"] * 64, "grain": {"fine": 0, "coarse": 2}.get(p.fx_grain, 1)}
    if anim.t() is None and not anim.QUICK.get():
        import pyclipper as pc

        from .geoart63 import _loops
        from .overprint import SC
        side = round(max(W, H) / min(W, H) * 1080)
        page, there, M = _masks(old, hand, side)
        if there is not None:                                                 # what was not picked stays free of it
            M = {**M, "none": np.clip(1 - there - sum(M.values()), 0, 1)}
        groups = {}
        for k, m in M.items():
            z = W / m.shape[1]
            G = pc.SimplifyPolygons([[(int(x * z * SC), int(y * z * SC)) for x, y in r] for r in _loops(m, 0.5)], pc.PFT_EVENODD)
            if G:
                groups[k] = G
        if groups or page != "none":
            back, doc.background = doc.background, None                       # (what is a part is known: it needs no telling from the page)
            try:
                with press.known(seed):
                    press.vector(doc, dict(fx, page=page), None, [], ("Page effect", "Element effect", "Element effect"), groups, np.asarray(render(old, side).convert("RGB")))
            finally:
                doc.background = back
        if info is not None:
            press.told(info, dict(fx, page=page), list(groups))
        return doc
    if info is not None:
        press.told(info, fx, list(dict.fromkeys(hand.values())))
    under, now = getattr(doc, "paint", None), Doc(W, H, doc.background, doc.clip)
    now.layers = doc.layers
    m = min(W, H) * 1e-5 * (1 + (anim.t() or 0.0))
    doc.layers = [("Page", [Shape(polygon([(0, 0), (m, 0), (0, m)]), fill="#808080")])]

    def paint(w, h):
        full = lambda d: np.asarray(render(d, max(w, h), supersample=2).convert("RGB").resize((w, h)))
        img = full(old)
        out = (img if under is None and now.layers == old.layers else np.asarray(under(w, h).convert("RGB")) if under else full(now)).astype(np.float32)
        fit = lambda a: a if a.shape == (h, w) else np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h))).astype(np.float32) / 255
        page, there, M = _masks(old, hand, max(w, h))
        with press.known(seed):
            if there is not None:
                out += (press._whole(img, page, fx["grain"], None)[0] - out) * fit(there)[..., None]
            for k, a in M.items():
                press.lay_in(out, img, k, fx["grain"], fit(a))
        return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
    doc.paint = paint
    return doc
