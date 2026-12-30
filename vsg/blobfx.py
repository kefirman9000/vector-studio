"""Effects on single blobs: one or a few saved far too small, others dithered, others printed, and the page behind them something else again.

A style tells who its blobs are (geoart102.parts): their numbers and sizes, whose each pixel is, and the same moment without any dots. The effects
are made from that smooth picture; what stays as drawn keeps the dots of the style. The settings: fx_b_<effect> how many blobs get it, fx_b_who
which ones, fx_balls what all the others get, fx_page the background."""
import contextvars
import math
import random

import numpy as np
from PIL import Image

from . import anim, params, press

KINDS = [k for k in press.BLOB_FX if k not in ("none", "random")]

MIXES = {"none": "None", "auto": "Random", "broken": "One broken blob", "gang": "Three broken, the rest smooth", "each": "Every blob different", "print": "Print shop (dots and lines)", "pixels": "Pixels, small and large", "clean": "Smooth blobs, dithered page",
         "page": "Blobs as drawn, printed page", "odd": "One black and white blob"}
TIMES = {"hold": "Stay on", "auto": "Random", "pulse": "Break down and recover", "wave": "One after another", "hop": "Jump from blob to blob"}
ASKED = contextvars.ContextVar("vector_studio_blobs_asked", default=False)


class Found(Exception):
    """Carries the parts of a design out of its drawing."""


def picked(text=None):
    """The blobs an effect was picked for by hand: {number: effect}."""
    out = {}
    for q in (params.get().fx_b_own if text is None else text or "").split(","):
        a, _c, k = q.partition(":")
        if a.strip().isdigit() and (k in KINDS or k == "none"):
            out[int(a)] = k
    return out


def at(mod, style, seed, W, H, mood, season, p, u, v):
    """The number of the blob at (u, v), 0..1 of the page, or None."""
    from . import batch
    p = press._with(p, {"fx_b_own": "0:none", "fx_pool": ""})
    a, b, c = ASKED.set(True), anim.QUICK.set(True), anim._SEED.set(seed)
    try:
        batch.make_one(mod, style, seed, W, H, mood, season, p)
        return None
    except Found as e:
        mine = e.args[0]
    finally:
        ASKED.reset(a)
        anim.QUICK.reset(b)
        anim._SEED.reset(c)
    if "areas" not in mine:
        whose, px = mine["whose"]
        j, i = int(v * H / px), int(u * W / px)
        got = int(whose[min(max(j, 0), whose.shape[0] - 1), min(max(i, 0), whose.shape[1] - 1)])
        return got if got > 0 else None
    import pyclipper as pc

    from .overprint import SC
    for own, _r, _s in mine["blobs"]:
        G = mine["areas"]({own})
        if sum(pc.PointInPolygon((int(u * W * SC), int(v * H * SC)), r) != 0 for r in G) % 2:
            return own
    return None


def _mixed(L, fx, seed):
    """A ready-made mix: (who gets what, what the page gets)."""
    k = params.get().fx_b_mix
    g = random.Random(f"mix{seed}")
    k = g.choice([q for q in MIXES if q not in ("none", "auto")]) if k == "auto" else k
    params.note(fx_b_mix=k)
    own, page, out = [q[0] for q in L], "none", {}
    if k in ("broken", "odd") and own:                                        # one that is well seen
        best = sorted(L, key=lambda q: (not q[2], -q[1]))[:4]
        own = [g.choice(best)[0]]
    if k == "broken":
        out = {own[0]: "jpeg"} if own else {}
    elif k == "odd":
        out = {own[0]: "bit"} if own else {}
    elif k == "gang":
        out = {o: "jpeg" if i < 3 else "smooth" for i, o in enumerate(own)}
    elif k == "each":
        R = [q for q in KINDS if q not in ("smooth", "mosh")] + ["smooth", "none"]
        g.shuffle(R)
        out = {o: R[i % len(R)] for i, o in enumerate(own)}
    elif k == "print":
        out, page = {o: ("cmyk", "ink", "lines", "cmyk")[i % 4] for i, o in enumerate(own)}, g.choice(["none", "ink", "lines"])
    elif k == "pixels":
        out = {o: ("mosaic", "pixel", "bit", "pixel")[i % 4] for i, o in enumerate(own)}
    elif k == "clean":
        out, page = {o: "smooth" for o in own}, g.choice(["pixel", "bit"])
    elif k == "page":
        page = g.choice(["cmyk", "lines", "ink"])
    return out, page


def deal(blobs, seed, fx):
    """Who gets what: {number of the blob: effect}. The same for the still picture and all of a video."""
    p = params.get()
    g = random.Random(f"{seed}{p.fx_b_who}" if p.fx_b_who in ("b", "c", "d") else seed)
    L = list(blobs)
    g.shuffle(L)
    if p.fx_b_who in ("big", "small"):
        L.sort(key=lambda q: q[1], reverse=p.fx_b_who == "big")
    L.sort(key=lambda q: not q[2])                                            # what stands beside the page comes last, and does not count
    n_seen = sum(q[2] for q in L)
    out, i = _mixed(L, fx, seed)[0] if p.fx_b_mix != "none" else {}, 0
    first = dict(out)
    ask = [(k, getattr(p, "fx_b_" + k)) for k in KINDS]
    ask = [(k, {"few": max(1, round(n_seen / 5)), "half": round(n_seen / 2)}.get(v) or int(v)) for k, v in ask if v in ("1", "2", "3", "few", "half")]
    ask.sort(key=lambda q: q[1])                                              # those asked for by number are served before the halves
    for k, n in ask:
        for own, _r, _s in L[i:i + n]:
            out[own] = k
        i += n
    for j, (own, _r, _s) in enumerate(L[i:]):
        out[own] = first.get(own, fx["balls"][j % len(fx["balls"])])
    hand, there = picked(), {q[0] for q in blobs}
    free = [q[0] for q in L if q[0] not in hand]
    for n, (own, k) in enumerate(hand.items()):                               # goes before all else. (In a video of another length lava has other blobs: one of those)
        own = own if own in there else free[n % len(free)] if free and own else None
        if own:
            out[own] = k
    return out


def _ramp(u, a, b, soft):
    """0 .. 1 .. 0 over 0..1: up from a, down again before b."""
    q = min((u - a) / soft, (b - u) / soft, 1.0)
    return max(0.0, q * q * (3 - 2 * q)) if q > 0 else 0.0


def timed(who, mine, fx):
    """In a video an effect may come and go. -> (who has what underneath, {number: (effect, how much of it has come over the blob)}).
    Whole rounds in the loop, and nobody has any at its start: the end is the beginning."""
    t, how = anim.t(), params.get().fx_b_time
    if t is None or how == "hold" or how not in TIMES:
        return who, {}
    g, rest = random.Random(f"when{mine['seed']}"), fx["balls"][0]
    how = g.choice(["pulse", "wave", "hop"]) if how == "auto" else how
    params.note(fx_b_time=how)
    has = [k for k in sorted(who) if who[k] != rest]
    if not has:
        return who, {}
    size = {q[0]: q for q in mine["blobs"]}
    under, over = {k: rest for k in who}, {}
    if how == "hop" and len(has) <= max(3, len(who) // 3):                    # the effects go on from blob to blob, a few seconds on each
        n = max(3, anim.per_loop(1.7))
        j = min(n - 1, int(t * n))
        there = mine["there"]((j + 0.5) / n) if "there" in mine else {k for k in who if size[k][2]}
        L = sorted(there) or sorted(who)
        random.Random(f"{mine['seed']}{j // max(1, len(L))}").shuffle(L)
        s = _ramp(t * n - j, 0.04, 0.96, 0.24)
        for i, k in enumerate(has):
            if i < len(L):
                over[L[(j * len(has) + i) % len(L)]] = (who[k], s)
    else:
        n = anim.per_loop(6.5)
        g.shuffle(has)
        for i, k in enumerate(has):
            u = (t * n - (0.62 * i / len(has) if how != "pulse" else 0.0)) % 1.0
            over[k] = (who[k], _ramp(u, 0.10, 0.70 if how == "pulse" else 0.52, 0.16))
    return under, {k: v for k, v in over.items() if v[1] > 0.01}


def _bits(h, w, part, seed):
    """Squares that have been overtaken when an effect is so far (0..1): how it eats into a blob, and lets go of it again."""
    c = min(w, h) / 33
    A = np.random.RandomState(seed % 2 ** 31).rand(math.ceil(h / c) + 1, math.ceil(w / c) + 1) < part
    return A[(np.arange(h) / c).astype(int)][:, (np.arange(w) / c).astype(int)]


def _come(over):
    """{(effect, how far): the blobs}."""
    out = {}
    for own, (k, s) in over.items():
        out.setdefault((k, round(s, 2)), set()).add(own)
    return out


def _fit(a, px, W, H, w, h, how=Image.BILINEAR):
    """A picture in cells of the size px as the page W x H, w x h pixels large."""
    return np.asarray(Image.fromarray(a).resize((w, h), how, (0, 0, W / px, H / px)))


def _groups(whose, who, page):
    """{effect: which cells}: the page is not among them."""
    kinds = {}
    for own, k in who.items():
        kinds.setdefault(k, []).append(own)
    rest = page["balls"][0]
    kinds.setdefault(rest, []).append(-1)
    return {k: np.isin(whose, L) for k, L in kinds.items()}


def lay(doc, info, fx, mine):
    """Put them on. A video asks for its pictures later, one by one."""
    W, H = doc.width, doc.height
    who = deal(mine["blobs"], mine["seed"], fx)
    if params.get().fx_b_mix != "none" and fx["page"] == "none":
        fx = dict(fx, page=_mixed(mine["blobs"], fx, mine["seed"])[1])
    if info is not None:
        press.told(info, fx, list(dict.fromkeys(who.values())))

    who, over = timed(who, mine, fx)
    if "areas" in mine:                                                       # drawn in shapes: it can tell where each blob is
        kinds = {}
        for own, k in who.items():
            kinds.setdefault(k, set()).add(own)
        kinds.setdefault(fx["balls"][0], set()).add(0)                        # (the wax of the pools)
        return _shapes(doc, fx, {k: G for k, own in kinds.items() for G in [mine["areas"](own)] if G}, [(k, s, G) for (k, s), own in _come(over).items() for G in [mine["areas"](own)] if G], mine["seed"])
    low, px0 = mine["whose"]

    def smooth(w, h):
        a, whose, px = mine["soft"]()
        return _fit(np.clip(a + 0.5, 0, 255).astype(np.uint8), px, W, H, w, h), whose, px
    if anim.t() is None and not anim.QUICK.get():
        import pyclipper as pc

        from .geoart63 import _loops
        from .overprint import SC
        side = round(max(W, H) / min(W, H) * 1080)
        k = side / max(W, H)
        img, whose, px = smooth(round(W * k), round(H * k))
        groups = {}
        for kind, on in _groups(whose, who, fx).items():
            cell = px
            if kind == "none":                                                # as drawn: its own pixels, whole
                on, cell = _groups(low, who, fx)["none"], px0
                f = np.repeat(np.repeat(on, 4, 0), 4, 1).astype(np.float32)
                cell = px0 / 4
            else:
                f = on.astype(np.float32)
            if on.any():                                                      # (_loops gives places between the middles of the cells)
                groups[kind] = pc.SimplifyPolygons([[(int(x * cell * SC), int(y * cell * SC)) for x, y in r] for r in _loops(f, 0.5)], pc.PFT_EVENODD)
        return press.vector(doc, fx, None, [], ("Page effect", "Blob effect", "Blob effect"), groups, img)
    look = getattr(doc, "paint", None)
    if look is None:                                                          # a quick look at a design that is drawn in shapes
        from .core import Doc, Shape, polygon
        from .export import render
        old = Doc(W, H, doc.background, doc.clip)
        old.layers, doc.layers = doc.layers, []
        doc.add("Page", Shape(polygon([(0, 0), (0.05, 0), (0, 0.05)]), fill="#808080"))
        look = lambda w, h: render(old, max(w, h), supersample=2).resize((w, h))

    def paint(w, h):
        base = np.asarray(look(w, h).convert("RGB"))
        img, whose, px = smooth(w, h)
        out = base.astype(np.float32)
        G = _groups(whose, who, fx)
        if fx["page"] != "none":
            out = press._whole(img, fx["page"], fx["grain"], None)[0].astype(np.float32)
            if "none" in G:                                                   # as drawn, with its own pixels
                on = _fit(_groups(low, who, fx)["none"].astype(np.uint8), px0, W, H, w, h, Image.NEAREST) > 0
                out[on] = base[on]
        for kind, on in G.items():
            if kind != "none" and on.any():
                M = _fit(on.astype(np.uint8) * 255, px, W, H, w, h).astype(np.float32) / 255
                press.lay_in(out, img, kind, fx["grain"], np.clip((M - 0.5) * 2 + 0.5, 0, 1))
        for (kind, s), own in _come(over).items():
            M = _fit(np.isin(whose, list(own)).astype(np.uint8) * 255, px, W, H, w, h).astype(np.float32) / 255
            _lay_part(out, img, base, kind, s, fx, np.clip((M - 0.5) * 2 + 0.5, 0, 1), mine["seed"])
        return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
    doc.paint = paint
    return doc


def _lay_part(out, img, base, kind, s, fx, M, seed):
    """An effect that has come so far over what M covers."""
    if s < 0.99:
        M = M * _bits(*M.shape, s, seed)
    if kind == "none":
        out += (base - out) * M[..., None]
    else:
        press.lay_in(out, img, kind, fx["grain"], M)


def _shapes(doc, fx, groups, over=(), seed=0):
    """The same for a design made of shapes. groups: {effect: where}; over: [(effect, how far it has come, where)]."""
    if anim.t() is None and not anim.QUICK.get():
        return press.vector(doc, fx, None, [], ("Page effect", "Blob effect", "Blob effect"), groups)
    from .core import Doc, Shape, polygon
    from .export import render
    old = Doc(doc.width, doc.height, doc.background, doc.clip)
    old.layers = doc.layers
    m = min(doc.width, doc.height) * 1e-5 * (1 + (anim.t() or 0.0))
    doc.layers = []
    doc.add("Page", Shape(polygon([(0, 0), (m, 0), (0, m)]), fill="#808080"))

    def paint(w, h):
        img = np.asarray(render(old, max(w, h), supersample=2).convert("RGB").resize((w, h)))
        cover = lambda G: np.asarray(Image.fromarray((press._cover(old.width, old.height, G, max(w, h)) * 255).astype(np.uint8)).resize((w, h))).astype(np.float32) / 255
        C = {k: cover(G) for k, G in groups.items()}
        out = img.astype(np.float32)
        if fx["page"] != "none":
            page = press._whole(img, fx["page"], fx["grain"], None)[0]
            left = 1 - np.maximum.reduce([np.zeros(img.shape[:2], np.float32), *C.values()])
            out += (page - out) * left[..., None]
        for k, M in C.items():
            press.lay_in(out, img, k, fx["grain"], M)
        for k, s, G in over:
            _lay_part(out, img, img, k, s, fx, cover(G), seed)
        return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
    doc.paint = paint
    return doc
