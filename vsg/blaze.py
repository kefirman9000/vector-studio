"""Metal logos made of fire: the letters glow like embers, with flames that lick up from every stroke. The flames are those of flames.py."""
import math
import random
import types

import numpy as np
from PIL import Image, ImageDraw

from . import anim, bolts, flames, params, press, volt
from .core import Doc, Shape, polygon

TAU = math.tau
TYPES = {"auto": "Random", "strokes": "Bold burning strokes", "outline": "Burning thorny letters"}
LOOKS = {"auto": "Random", **{k: v for k, v in flames.LOOKS.items() if k != "auto"}}
SKIES = {"auto": "Random", "smoke": "Rising smoke", "glow": "Glow of the fire", "black": "Plain black"}


class Blaze:
    def __init__(o, rng, W, H):
        p = params.get()
        o.v = v = volt.Volt(rng, W, H, p.blaze_type if p.blaze_type in ("strokes", "outline") else "auto")
        o.W, o.H, o.w, o.word, o.seed = W, H, W / H, v.word, v.seed
        g = random.Random(f"blaze{o.seed}")
        o.look = p.blaze_look if p.blaze_look in LOOKS and p.blaze_look != "auto" else g.choice(["glow"] * 6 + ["flat", "flat", "dither", "dither", "pixel"])
        o.fire = "soft" if o.look == "glow" and p.word_set >= 17 else o.look      # (those made before burn as they did)
        o.col = p.blaze_color if p.blaze_color in flames.HEAT else g.choice(["fire"] * 6 + list(flames.HEAT))
        many = p.blaze_many if p.blaze_many in ("few", "some", "many") else g.choice(["few", "some", "some", "many"])
        o.k = ("few", "some", "many").index(many)
        o.sky = p.blaze_sky if p.blaze_sky in SKIES and p.blaze_sky != "auto" else g.choice(["smoke", "smoke", "glow", "black"])
        o.cols = flames.HEAT[o.col]
        o.wide = 0.150 * v.high                                               # of a stroke
        o.kept = {}
        low = 0.035                                                           # room for the flames
        v.P = [[(x, y + low) for x, y in r] for r in v.P]
        v.box = v.box[0], v.box[1] + low, v.box[2], v.box[3] + low

    def cover(o, w, h):
        if o.v.closed:
            z = 2 if h < 700 else 1
            M = o.v.fill(w * z, h * z)
            return np.asarray(Image.fromarray((M * 255).astype(np.uint8)).resize((w, h), Image.BOX), np.float32) / 255
        if (w, h) not in o.kept:
            z = 2
            im = Image.new("L", (w * z, h * z))
            D = ImageDraw.Draw(im)
            r = o.wide * h * z / 2
            for P in o.v.P:
                Q = [(x * h * z, y * h * z) for x, y in P]
                D.line(Q, fill=255, width=max(2, round(2 * r)))
                for x, y in Q:
                    D.ellipse((x - r, y - r, x + r, y + r), fill=255)
            o.kept = {(w, h): np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255}
        return o.kept[w, h]

    def heat(o, t, secs):
        """(how hot it is round the letters, how hot in them, the sparks), 220 rows high."""
        R = flames.ROWS
        C = round(R * o.w)
        M = o.cover(C, R) > 0.45
        tall = min(0.20, max(0.055, o.v.high * (0.32, 0.55, 0.85)[o.k])) * R if not o.v.closed else (0.07, 0.11, 0.17)[o.k] * R
        H = flames._burn(M, tall, o.seed, t, secs) * 0.70
        secs = secs or 10.0
        y = np.arange(R)
        T = 0.0 if t is None else t
        rise = lambda size, high, speed, no: flames._noise(C, high, (o.seed + no) % 2 ** 31, size)[(y + round(T * max(1, round(secs * speed)) * high)) % high]
        N = 0.6 * rise(16, 248, 0.45, 21) + 0.4 * rise(8, 156, 0.9, 22)
        L = types.SimpleNamespace(w=o.w)
        S = flames._sparks(L, (14, 30, 55)[o.k], o.seed, t, secs, M)
        return H.astype(np.float32), np.clip(0.58 + 0.56 * N, 0, 1).astype(np.float32), S

    def back(o, w, h, t, secs):
        y, x = (np.mgrid[0:h, 0:w].astype(np.float32) + 0.5) / h
        base = np.broadcast_to(np.array([7, 5, 7], np.float32), (h, w, 3)).copy()
        if o.sky == "black":
            return base
        a, b = bolts._rgb(o.cols[0]), bolts._rgb(o.cols[1])
        x0, y0, x1, y1 = o.v.box
        d = np.hypot((x - o.w / 2) / (0.62 * o.w), (y - (y0 + y1) / 2) / 0.60)
        glow = np.exp(-(d * 1.3) ** 2)[..., None]
        if o.sky == "glow":
            return base + glow * (0.55 * a + 0.16 * b)
        N = volt._clouds(o.seed)
        T = 0.0 if t is None else t
        at = lambda z, k, up: N[((y * z * 0.75 + T * k + up) * 512).astype(np.int32) % 512, ((x / 3.2 * z + up) * 1024).astype(np.int32) % 1024]
        n = max(1, round((secs or 10.0) / 9.0))
        c = np.clip((0.6 * at(1.0, n, 0.2) + 0.4 * at(1.0, 2 * n, 0.7) - 0.36) * 2.2, 0, 1)[..., None] ** 1.4
        return base + c * (0.35 + 0.9 * glow) * (0.62 * a + 0.13 * b + 16) + glow * 0.25 * a


_KEPT = {}


def metal_blaze(rng, W, H, pal=None):
    state = (rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        _KEPT.update(key=state, made=Blaze(rng, W, H), after=rng.getstate())
    rng.setstate(_KEPT["after"])
    o = _KEPT["made"]
    if anim.TILT.get():
        import copy
        o = copy.copy(o)
        o.v, o.kept = o.v.turned(anim.TILT.get()), {}
    t, secs = anim.t(), anim.seconds()
    base = "#070507"
    doc = Doc(W, H, base)
    around, inside, S = o.heat(t, secs)
    gone = params.get().fx_bare == "logo"                                     # (only what is behind them)
    if gone:
        around, inside, S = around * 0, inside * 0, []
    page = bolts._rgb(base) if o.sky == "black" else bolts._rgb(base) + bolts._rgb(o.cols[0]) * 0.25
    L = types.SimpleNamespace(w=o.w, light=False, calm=True, page=page)
    cells = o.look in ("dither", "pixel")
    if cells:                                                                 # letters and flames in one
        M = o.cover(around.shape[1], around.shape[0]) > 0.45
        around = np.where(M, inside, around * 0.85)
    if t is not None or anim.QUICK.get() and anim.opencv() is not None:
        z = min(W, H) * 1e-5 * (1 + (t or 0.0))
        doc.layer("Fire")
        doc.add("Fire", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill="#FFFFFF"))

        def paint(w, h):
            r = 240
            sky = np.clip(o.back(max(2, round(r * w / h)), r, t, secs), 0, 255).astype(np.uint8)
            a = np.asarray(Image.fromarray(sky).resize((w, h), Image.BICUBIC))
            a = flames.lay_frame(a, L, around, S, o.fire, o.cols, np.zeros((h, w), np.float32))
            if not cells and not gone:
                m = o.cover(w, h)[..., None]
                F = np.asarray(Image.fromarray(inside).resize((w, h), Image.BICUBIC))
                k = np.stack([bolts._rgb(c) for c in o.cols])
                if o.look == "flat":
                    c = k[2 + (F > 0.72) + (F > 0.90).astype(int)]
                else:
                    c = np.stack([np.interp(F, flames.STOPS, k[:, i]) for i in range(3)], -1)
                a = np.clip(a + (c - a) * m + 0.5, 0, 255).astype(np.uint8)
            return Image.fromarray(np.ascontiguousarray(a))
        doc.paint = paint
    else:
        if o.sky != "black":
            from .geoart103 import _shapes
            doc.background = _shapes(doc, np.clip(o.back(round(300 * W / H), 300, None, secs), 0, 255), W, H, 24)
        flames.lay(doc, L, around, S, o.fire, o.cols, [])
        if not cells:
            import pyclipper as pc

            from .geoart import AND
            from .overprint import SC, _clip, _to_path
            big = lambda P: [(int(x * H * SC), int(y * H * SC)) for x, y in P]
            if o.v.closed:
                G = pc.SimplifyPolygons([big(P[:-1]) for P in o.v.P], pc.PFT_EVENODD)
            else:
                f = pc.PyclipperOffset(2.0, 0.25 * SC)
                for P in o.v.P:
                    f.AddPath(big(P), pc.JT_ROUND, pc.ET_OPENROUND)
                G = f.Execute(o.wide * H * SC / 2)
            tone = lambda q: flames.tone(o.cols, q)
            steps = [(0.72, o.cols[3]), (0.90, o.cols[4])] if o.look == "flat" else [(q, tone(q)) for q in (0.58, 0.64, 0.70, 0.76, 0.82, 0.88, 0.94)]
            doc.add("Burning letters", Shape(_to_path(G), fill=o.cols[2] if o.look == "flat" else tone(0.52), evenodd=True))
            for q, c in steps:
                A = _clip(flames.area(inside, q, H / flames.ROWS), G, AND)
                if A:
                    doc.add("Burning letters", Shape(_to_path(A), fill=c, evenodd=True))
    bolts.tell(W, H, None, o.cover)
    if press.wanted():
        press.over(doc, press.plan(state[0], True), o.cover, [])
    from .geoart import _out
    word = o.word.title()
    tint = {"fire": "Orange", "blue": "Blue", "green": "Green", "purple": "Purple", "pink": "Pink", "white": "White"}[o.col]
    made = {"glow": "Glowing", "flat": "Cartoon", "dither": "Dithered", "pixel": "Pixel Art"}[o.look]
    where = {"smoke": "Rising Smoke", "glow": "Dark Glow", "black": "Black Background"}[o.sky]
    inf = _out("metal_blaze", f"{word} Fire Lettering", f"{word} Lettering Made Of Fire, {tint} {made} Flames And Flying Sparks, Heavy Metal Typography, {where}",
               [f"{word} Burning Lettering", "Flame Typography", "Burning Metal Logo"], f"The word {word} in letters that burn.",
               ["fire", "flames", "burning", "metal", "lettering", "typography", "hot", "blaze", "inferno", "sparks", "embers", "heat", "glow", "heavy metal", "rock", "smoke", tint.lower(), made.lower()], [o.cols[2], o.cols[3], o.cols[1]], base)
    inf["own_page"] = True
    return doc, inf


METAL = {"metal_blaze": "Letters made of fire"}
METALS = {"metal_blaze": metal_blaze}
