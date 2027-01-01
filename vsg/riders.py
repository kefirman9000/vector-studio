"""Eyeballs, marbles, mirror balls and the like round any metal logo, also one whose style knows nothing of balls. They are those of the psychedelic
letterings (geoart98.Glass), and do all that those do. They are laid on the finished picture, or on every frame of a video; what flies round behind the
logo is hidden by its letters. Lightning, lasers and fire are told where they are."""
import contextvars
import functools
import random

import numpy as np
from PIL import Image

from . import anim, bolts, params as params_, press

OWN = ("grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes", "grind_lofi", "grind_fractal")      # these have their own
WHEN = {"auto": "Now and then", "always": "Always", "none": "Never"}
KEYS = ("ball_kind", "ball_move", "ball_many", "ball_scale", "ball_size", "eye_look", "eye_sync")


def asked(p, module, style, seed):
    """What there is to be round it, or None."""
    get = (lambda k: p.get(k, getattr(params_.RenderParams, k))) if isinstance(p, dict) else (lambda k: getattr(p, k))
    if p is None or str(module).rsplit(".", 1)[-1] != "metal" or not style.startswith(("metal_", "grind_", "phantom_")) or style in OWN:
        return None
    if get("word_set") < 24 or get("ride") == "none" or get("bling_on") != "none":
        return None
    picked = get("ball_kind") not in ("auto", "") or get("ball_move") not in ("auto", "classic", "") or get("ball_many") != "auto" or get("ball_scale") != 1.0 or get("eye_look") != "auto" or get("eye_sync") != "auto"
    g = random.Random(f"ride{style}{seed}")
    if not picked and get("ride") != "always" and g.random() > (0.24 if get("bolt_top") not in ("balls", "links", "web", "laser") and get("fire_top") not in ("balls", "both") else 1.0):
        return None
    v = {k: get(k) for k in KEYS}
    if v["ball_kind"] in ("auto", ""):
        v["ball_kind"] = "eye" if v["eye_look"] != "auto" or v["eye_sync"] != "auto" or get("bolt_top") == "laser" else g.choice(["eye"] * 5 + ["mirror", "mirror", "glass", "gold", "tint", "bubble", "mixed", "mixed"])
        if v["ball_kind"] == "eye" and get("word_set") >= 36 and v["eye_look"] == "auto" and v["eye_sync"] == "auto" and get("bolt_top") != "laser" and random.Random(f"heads{style}{seed}").random() < 0.22:
            v["ball_kind"] = "head"
        q = random.Random(f"clear{style}{seed}").random()
        if get("word_set") >= 44 and v["eye_look"] == "auto" and v["eye_sync"] == "auto" and get("bolt_top") != "laser" and q < 0.62:      # clear diamonds before all else, and dice
            v["ball_kind"] = "diamond" if q < 0.42 else "dice" if q < 0.54 else "iced"
    if v["ball_move"] in ("auto", "classic", ""):
        v["ball_move"] = g.choice(["orbit", "orbit", "orbit", "train", "train", "float", "float", "circle", "wave", "bounce"])
        q = random.Random(f"rings{style}{seed}").random()
        if get("word_set") >= 44 and v["ball_move"] == "orbit" and q < 0.6:
            v["ball_move"] = "orbit_up" if q < 0.2 else "orbit_cross" if q < 0.4 else "orbit_belts"
        if get("word_set") >= 44 and v["ball_move"] in ("wave", "bounce"):    # (they would run through the letters)
            v["ball_move"] = "float"
    aim = "logo" if get("bolt_top") in ("balls", "web", "laser") or get("eye_aim") == "logo" else "auto"
    return "~".join([f"{v[k]:.3f}" if k == "ball_scale" else str(v[k]) for k in KEYS] + [aim])


def split(p, module, style, seed):
    """(the settings without it, what a video lays on its frames)."""
    spec = asked(p, module, style, seed)
    return (press._with(p, {"ride": "none"}), "ride:" + spec) if spec else (p, None)


def _settings(spec):
    q = spec.split("~")
    v = dict(zip(KEYS, q))
    v["ball_scale"] = float(v["ball_scale"])
    return params_.RenderParams(eye_aim=q[len(KEYS)].split("@")[0], **v)


def _box(spec):
    """Where the letters stand (boxed()), or None."""
    q = spec.split("~")[len(KEYS)].split("@")
    return tuple(float(v) for v in q[1].split(",")) if len(q) > 1 else None


def _found(a, told):
    """The box round the letters of a picture, from its middle, in its short sides."""
    L = bolts.Logo(a, told)
    if not (L.calm or told and bolts.SEEN.get("letters")):
        return None
    y, x = np.nonzero(L.M)
    if not len(x):
        return None
    h, w = a.shape[:2]
    k = L.k * h / min(w, h)
    (x0, x1), (y0, y1) = np.percentile(x, (0.4, 99.6)), np.percentile(y, (0.4, 99.6))
    return x0 * k - w / 2 / min(w, h), y0 * k - h / 2 / min(w, h), (x1 + 1) * k - w / 2 / min(w, h), (y1 + 1) * k - h / 2 / min(w, h)


@functools.lru_cache(maxsize=64)
def _seen(key):
    from . import batch
    from .export import render
    category, style, seed, W, H, mood, season, params = _ASK[key]
    try:
        doc = batch.make_one(batch.CATEGORIES[category][1], style, seed, W, H, mood, season, params)[0]
        return _found(np.asarray(render(doc, 440).convert("RGB")), False)
    except Exception:                                                         # (they fly as if nobody had told them)
        return None


_ASK = {}


def boxed(top, category, style, seed, W, H, mood, season, params):
    """For a video: tell what flies round the logo where its letters are, so that nothing goes through them."""
    if not top or "@" in top or (params if isinstance(params, dict) else vars(params) if params else {}).get("word_set", params_.RenderParams.word_set) < 44:
        return top
    key = repr((category, style, seed, W, H, mood, season, params))
    _ASK[key] = category, style, seed, W, H, mood, season, params
    b = _seen(key)
    _ASK.pop(key, None)
    return top if b is None else top + "@" + ",".join(f"{v:.3f}" for v in b)


@functools.lru_cache(maxsize=8)
def _made(spec, seed, wide, loops):
    from .geoart98 import Glass
    rng = random.Random(f"riders{seed}")
    G = Glass(rng, 1000.0 * wide, 1000.0, "glass")
    G.shadows = False
    return G


ROOM_ = (74, 88, 116)                                                         # the light of a room that shiny balls show on a dark page, or they could hardly be seen


def _lit(L, spec):
    return spec.split("~")[0] != "eye" and L.calm and float(L.page @ (0.299, 0.587, 0.114)) < 90


def _within(spec, secs, go):
    """go(), as if the design with these settings were being drawn."""
    def run():
        params_.use(_settings(spec))
        anim._SECS.set(secs)
        params_.MADE.set(None)
        from .geoart98 import BOX
        BOX.set(_box(spec))
        return go()
    return contextvars.copy_context().run(run)


def _told(a):
    """The logo of this picture, and what its design told of it before these balls came."""
    S = bolts.SEEN
    if "ride" in S:                                                           # (the same drawing once more: what is told there are these balls)
        old, turn = S["ride"], S["turn"]
        S.clear()
        S.update(old)
        if S and turn is not None:
            S["turn"] = turn
    old = dict(S)
    L = bolts.Logo(a, True)
    L.told = bool(old.get("letters"))
    return L, old


def _tell(L, old, G, t):
    """Lightning and fire are to know of them."""
    M = L.M.astype(np.float32)
    known = L.calm or L.told
    G.tell(t, None, (lambda w, h: M if M.shape == (h, w) else np.asarray(Image.fromarray(M).resize((w, h)))) if known else None)
    bolts.SEEN["ride"] = old


def over_frame(a, spec, seed, t, secs):
    """Them on a frame (h x w x 3) of a video."""
    from . import glitches, mosh
    from .geoart98 import lay_balls
    cv = anim.opencv()
    if cv is None:
        return a
    h, w = a.shape[:2]
    L, old = _told(a)

    def go():
        G = _made(spec, seed, round(w / h, 2), round(secs or 10.0, 1))
        now = t or 0.0
        k, B = h / G.H, G.now(now)
        behind = () if spec.endswith("~bare") else G.behind(now)              # (bare: the logo is torn away, codec.py: nothing hides them)

        glow = np.array(ROOM_, np.float32) / 255 if _lit(L, spec) else None
        lift = lambda c: c if glow is None else 255 - (255 - c) * (1 - glow)

        def lay(page, some):
            def fetch(x, y):
                if len(x) < 32000:
                    return lift(cv.remap(page, x[None].astype(np.float32), y[None].astype(np.float32), cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT_101)[0].astype(np.float32))
                return lift(page[np.clip(y, 0, h - 1).astype(int), np.clip(x, 0, w - 1).astype(int)].astype(np.float32))
            out = page.astype(np.float32)
            lay_balls(out, [], some, G, k, fetch, now)
            return np.clip(out + 0.5, 0, 255).astype(np.uint8)
        page = np.ascontiguousarray(a)
        far = [q for q in B if q[3] in behind]
        if far and (L.calm or L.told):
            M = mosh.LETTERS.get()
            M = glitches.only(a, M.astype(np.float32) / 255) if M is not None and M.shape == (h, w) else np.clip(np.asarray(Image.fromarray(L.M.astype(np.float32)).resize((w, h), Image.BICUBIC)) * 2.2 - 0.6, 0, 1)
            if L.calm:                                                        # sharp: what is not the colour of the page, near a letter
                near = np.asarray(Image.fromarray(L.M.astype(np.float32)).resize((w, h), Image.BILINEAR)) > 0.02
                d = np.abs(a.astype(np.int16) - L.page.astype(np.int16)).max(2)
                M = np.where(near, np.clip((d - 22) / 40.0, 0, 1), 0).astype(np.float32)
            q = lay(page, far)
            page = np.clip(q + (page - q.astype(np.float32)) * M[..., None] + 0.5, 0, 255).astype(np.uint8)
        else:
            far = []
        page = lay(page, [q for q in B if q not in far])
        _tell(L, old, G, now)
        return page
    return _within(spec, secs or 10.0, go)


MANY_ = 2500                                                                  # parts of a picture (or a dozen times as many corners) that every ball can mirror one by one


def _coarse(a, high):
    """A picture made of thousands of dots or pixels, or of very fine outlines, as a ball shows it: areas of a dozen colours. (Mirroring each dot in each ball took minutes and
    made files of 70 MB.)"""
    from PIL import ImageFilter

    from .flames import area
    h = 300
    q = Image.fromarray(a).resize((round(a.shape[1] * h / a.shape[0]), h), Image.BOX).filter(ImageFilter.GaussianBlur(1.6))
    q = q.quantize(12, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    I, C = np.asarray(q), q.getpalette()
    n = np.bincount(I.ravel(), minlength=12)
    out = []
    for i in np.argsort(-n[:12]):                                             # the largest at the bottom; each a little wider than it is, so that no gap shows
        if n[i] > 6:
            soft = np.asarray(Image.fromarray(((I == i) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
            P = area(soft, 0.36, high / h, 1)
            if P:
                out.append((P, "#%02X%02X%02X" % tuple(C[3 * i:3 * i + 3])))
    return out


def dress(doc, info, spec, seed):
    """Them on a finished picture, in shapes."""
    import pyclipper as pc

    from .core import Shape, subpaths
    from .export import render
    from .flames import area
    from .geoart import AND, SUB
    from .geoart98 import _flat
    from .overprint import SC, _clip, _polys, _to_path
    kind = spec.split("~")[0]
    if info is not None:
        tags = list(info.get("tags", []))
        new = {"eye": ("eyeballs", "eyes", "eyeball"), "head": ("heads", "faces", "sculpture"), "diamond": ("diamonds", "gems", "jewels"), "dice": ("dice", "casino", "lucky"), "iced": ("money", "dollar bills", "cash"), "mirror": ("mirror balls", "spheres"), "gold": ("gold balls", "spheres"), "bubble": ("bubbles", "spheres")}.get(kind, ("marbles", "spheres", "balls"))
        info["tags"] = tags[:4] + [q for q in new if q not in tags] + tags[4:]
    if "@" not in spec and params_.get().word_set >= 44:
        b = _found(np.asarray(render(doc, 440).convert("RGB")), False)
        spec += "" if b is None else "@" + ",".join(f"{v:.3f}" for v in b)
    look = getattr(doc, "paint", None)
    if look is not None and anim.opencv() is not None:
        doc.paint = lambda w, h: Image.fromarray(over_frame(np.asarray(look(w, h).convert("RGB")), spec, seed, None, 10.0))
        a = np.asarray(look(round(360 * doc.width / doc.height), 360).convert("RGB"))
        L, old = _told(a)
        _within(spec, 10.0, lambda: _tell(L, old, _scaled(_made(spec, seed, round(doc.width / doc.height, 2), 10.0), doc), 0.0))
        return doc
    W, H = doc.width, doc.height
    a = np.asarray(render(doc, round(max(W, H) / min(W, H) * 1000)).convert("RGB"))
    L, old = _told(a)

    def go():
        G = _scaled(_made(spec, seed, round(W / H, 2), 10.0), doc)
        page = _polys([[(-1, -1), (W + 1, -1), (W + 1, H + 1), (-1, H + 1)]])
        parts, least = [], (0.0045 * G.m) ** 2
        for _name, shapes in doc.layers:
            for q in shapes:
                if not q.fill or q.fill == "none":
                    continue
                x0, y0, x1, y1 = q.path.bbox()
                if (x1 - x0) * (y1 - y0) < least:                             # (too small to be seen in a ball)
                    continue
                P = [[(int(x * SC), int(y * SC)) for x, y in p] for p in subpaths(q.path, 3) if len(p) > 2]
                P = _clip(P, page, AND) if P and (x0 < 0 or y0 < 0 or x1 > W or y1 > H) else P
                if P:
                    parts.append((P, q.fill))
        if len(parts) > MANY_ or sum(len(p) for P, _c in parts for p in P) > 12 * MANY_:
            parts = _coarse(a, H)
        B, bare = G.now(0.0), doc.background or "#000000"
        if _lit(L, spec):
            lift = lambda c: "#%02X%02X%02X" % tuple(round(255 - (255 - int(c[i:i + 2], 16)) * (1 - e / 255)) for i, e in zip((1, 3, 5), ROOM_))
            parts, bare = [(P, lift(c)) for P, c in parts], lift(bare)
        behind = G.behind(0.0) if L.calm or L.told else set()
        far = [q for q in B if q[3] in behind]
        if far:
            if L.calm:
                D = (np.abs(a.astype(np.int16) - L.page.astype(np.int16)).max(2) > 42).astype(np.float32)
                near = np.asarray(Image.fromarray(L.M.astype(np.float32)).resize(D.shape[::-1], Image.BILINEAR)) > 0.02
                letters = area(D * near, 0.5, H / D.shape[0], 1)
            else:
                letters = area(L.M.astype(np.float32), 0.5, H / L.M.shape[0], 3)
            count = {i: len(q[1]) for i, q in enumerate(doc.layers)}
            _flat(doc, parts, far, G, bare, False)
            for i, (_name, shapes) in enumerate(doc.layers):                  # what these have drawn is cut where a letter stands before it
                new = shapes[count.get(i, 0):]
                del shapes[count.get(i, 0):]
                for q in new:
                    P = [[(int(x * SC), int(y * SC)) for x, y in p] for p in subpaths(q.path, 3) if len(p) > 2]
                    P = _clip(pc.SimplifyPolygons(P, pc.PFT_EVENODD if q.evenodd else pc.PFT_NONZERO), letters, SUB) if P else P
                    if P:
                        shapes.append(Shape(_to_path(P), fill=q.fill, evenodd=True))
        _flat(doc, parts, [q for q in B if q[3] not in behind], G, bare, False)
        _tell(L, old, G, 0.0)
    _within(spec, 10.0, go)
    return doc


def _scaled(G, doc):
    """The same balls on a page of this size."""
    import copy
    q = copy.copy(G)
    q.W, q.H, q.m = doc.width, doc.height, min(doc.width, doc.height)
    return q
