"""Effects on single blobs: one or a few saved far too small, others dithered, others printed, and the page behind them something else again.

A style tells who its blobs are (geoart102.parts): their numbers and sizes, whose each pixel is, and the same moment without any dots. The effects
are made from that smooth picture; what stays as drawn keeps the dots of the style. The settings: fx_b_<effect> how many blobs get it, fx_b_who
which ones, fx_balls what all the others get, fx_page the background."""
import random

import numpy as np
from PIL import Image

from . import anim, params, press

KINDS = [k for k in press.BLOB_FX if k not in ("none", "random")]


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
    out, i = {}, 0
    ask = [(k, getattr(p, "fx_b_" + k)) for k in KINDS]
    ask = [(k, {"few": max(1, round(n_seen / 5)), "half": round(n_seen / 2)}.get(v) or int(v)) for k, v in ask if v in ("1", "2", "3", "few", "half")]
    ask.sort(key=lambda q: q[1])                                              # those asked for by number are served before the halves
    for k, n in ask:
        for own, _r, _s in L[i:i + n]:
            out[own] = k
        i += n
    for j, (own, _r, _s) in enumerate(L[i:]):
        out[own] = fx["balls"][j % len(fx["balls"])]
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
    if info is not None:
        press.told(info, fx, list(dict.fromkeys(who.values())))

    if "areas" in mine:                                                       # drawn in shapes: it can tell where each blob is
        kinds = {}
        for own, k in who.items():
            kinds.setdefault(k, set()).add(own)
        kinds.setdefault(fx["balls"][0], set()).add(0)                        # (the wax of the pools)
        return _shapes(doc, fx, {k: G for k, own in kinds.items() for G in [mine["areas"](own)] if G})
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
    look = doc.paint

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
                M = np.clip((M - 0.5) * 2 + 0.5, 0, 1)
                q, M = press._whole(img, kind, fx["grain"], M)
                out += (q - out) * M[..., None]
        return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
    doc.paint = paint
    return doc


def _shapes(doc, fx, groups):
    """The same for a design made of shapes. groups: {effect: where}."""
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
        return Image.fromarray(press.paint(img, fx, None, [], {k: cover(G) for k, G in groups.items()}))
    doc.paint = paint
    return doc
