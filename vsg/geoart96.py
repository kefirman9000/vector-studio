"""Our own pictures as an offset press prints them when its inks will not stay in step (own designs): clowns, creatures, animals, flowers
and words, taken apart into cyan, magenta, yellow and black (vsg/geoart94.py), each ink on its own way and back.
  wave  - a slow swell runs through the picture, and reaches each ink a little later
  orbit - the inks circle round their place, drift apart and meet again
  pulse - rings run out from the middle, ink after ink"""
import contextvars
import math
import random

import numpy as np

from . import anim, flags, params  # noqa: F401  (flags first: it brings geoart94 in)
from .geoart import _out
from .geoart94 import CMYK, Press, _look, _spots, printed, split

TAU = math.tau
FROM = {
    "ink_clowns": ["clown_pop", "clown_pop", "melt_wax", "clown_melt", "shaded_clown", "facet_clown", "clown_hose", "clown_toons", "shaded_melt", "facet_melt"],
    "ink_friends": ["black_light", "glow_aliens", "facet_pets", "facet_wild", "shaded_jungle", "shaded_ocean", "toon_melt", "toon_jumble", "toon_tiles", "groove_gang", "shaded_still", "pattern_still"],
    "ink_words": ["letter_blocks", "letter_blocks", "letter_blocks", "cartoon_word"]}
SAY = {"clown_pop": "Pop Art Clown", "melt_wax": "Melting Clown", "clown_melt": "Melting Clown", "shaded_clown": "Circus Clown Portrait", "facet_clown": "Low Poly Clown", "clown_hose": "Vintage Cartoon Clown", "clown_toons": "Cartoon Clowns", "shaded_melt": "Melting Circus Clown",
       "facet_melt": "Melting Low Poly Clown", "black_light": "Alien And UFO", "glow_aliens": "Alien Heads", "facet_pets": "Animal Portrait", "facet_wild": "Wild Animal Portrait", "shaded_jungle": "Jungle Animals", "shaded_ocean": "Ocean Animals", "toon_melt": "Melting Cartoon Creatures",
       "toon_jumble": "Funny Cartoon Creatures", "toon_tiles": "Retro Cartoon Characters", "groove_gang": "Groovy Walking Mascots", "shaded_still": "Flowers And Fruit Still Life", "pattern_still": "Folk Still Life", "letter_blocks": "3D Block Lettering", "cartoon_word": "Cartoon Lettering"}
FINE = ("shaded_jungle", "shaded_ocean", "shaded_still", "pattern_still", "clown_toons", "shaded_clown", "shaded_melt", "facet_melt")      # small parts: small dots, and the inks stay closer
_PLATES = {}


def _still(key, seed, W, H):
    """The picture itself: it stands still, whatever moment of a video is being drawn."""
    from . import retro3d
    from .export import render

    def go():
        anim._T.set(None)
        anim.QUICK.set(False)
        return retro3d.GENERATORS[key](random.Random(seed), W, H)
    doc, inf = contextvars.copy_context().run(go)
    doc.layers = [q for q in doc.layers if q[0] != "Sparks"]                  # (so small that the dots make specks of them)
    return render(doc, 2000), inf


def _plates(key, seed, W, H):
    k = (key, seed, W, H, repr(params.get()))
    if k not in _PLATES:
        img, inf = _still(key, seed, W, H)
        T = split(img)
        _PLATES.clear()
        _PLATES[k] = [np.ascontiguousarray(T[..., i]) for i in range(4)], inf
    return _PLATES[k]


class Drift(Press):
    """A press whose inks each see the picture through a swell of their own."""

    def __init__(o, rng, W, H, T, how, move, size, fine=False):
        o.W, o.H, o.m, o.r, o.how, o.full = W, H, min(W, H), 1.0, how, False
        o.T, o.move, o.size = T, move, size * min(W, H)
        o.lpi, o.bend, o.spots = rng.choice([64, 72, 82]) + (18 if fine else 0) if how == "dots" else rng.choice([58, 66]), rng.uniform(0, TAU), _spots()
        o.a, o.k = rng.uniform(0, TAU), rng.choice([1.0, 1.4, 1.9])
        o.p, o.turn = rng.uniform(0, TAU), rng.choice([-1, 1])

    def tone(o, i, w, h):
        t = anim.t()
        n = anim.per_loop(3.4) if t is not None else 1                        # rounds in the video: one takes a few seconds
        t = TAU * (t or 0.0) * n
        px = o.W / w
        U, V = np.meshgrid(((np.arange(w) + 0.5) * px).astype(np.float32), ((np.arange(h) + 0.5) * px).astype(np.float32))
        u, v = (U - o.W / 2) / o.m, (V - o.H / 2) / o.m
        late = (0.0, 1.0, 2.0, 0.5)[i]
        A = o.size
        if o.move == "wave":
            c, s = math.cos(o.a), math.sin(o.a)
            q = (u * c + v * s) * TAU * o.k + 0.9 * np.sin((v * c - u * s) * TAU * 0.6 + o.p)
            z = np.sin(q - t - late * 0.62)
            q = np.cos(q * 0.7 + 1.3 - t - late * 0.62) if n else z
            dx, dy = A * 1.6 * (z * -s + 0.45 * q * c), A * 1.6 * (z * c + 0.45 * q * s)
        elif o.move == "orbit":
            a = o.turn * t + late * TAU / 3 + o.p
            r = A * (0.62 + 0.62 * math.sin(t + 0.6)) if i < 3 else 0.0
            dx, dy = r * math.cos(a) * np.ones_like(U), r * math.sin(a) * np.ones_like(U)
        else:
            d = np.sqrt(u * u + v * v) + 1e-4
            z = A * 1.5 * np.sin(d * TAU * o.k * 1.15 - t - late * 0.62) * np.minimum(1.0, d * 5)
            dx, dy = z * u / d, z * v / d
        z = 1.0 + 3.4 * A / o.m                                               # a little nearer, so that no edge of it comes in
        x, y = ((U + dx) / o.W - 0.5) / z + 0.5, ((V + dy) / o.H - 0.5) / z + 0.5
        return np.clip(_look(o.T[i], x, y), 0, 1), x, y, U, V


def _ink(key):
    def make(rng, W, H, pal=None):
        ch, v = rng.choice, rng.uniform
        src = ch(FROM[key])
        T, was = _plates(src, rng.randrange(10 ** 6), W, H)
        how, move = ch(["dots", "dots", "dots", "lines"]) if src not in FINE else "dots", ch(["wave", "wave", "orbit", "orbit", "pulse"])
        paper = ch(["#FFFFFF", "#F8F3E8", "#FFFDF6"])
        doc = printed(Drift(rng, W, H, T, how, move, v(0.0120, 0.0180) * (0.5 if src in FINE else 1.0), src in FINE), W, H, paper)
        what, ink = SAY[src], "Halftone Dots" if how == "dots" else "Halftone Lines"
        title = ch([f"{what} In CMYK {ink}, Misregistered Cyan Magenta Yellow Print, Retro Pop Art Background",
                    f"{what} Printed In Cyan Magenta Yellow And Black, {ink}, Vintage Offset Print Effect"])
        tags = [q for q in (was.get("tags") or was.get("keywords") or []) if isinstance(q, str)][:14]
        inf = _out(key, f"{what} CMYK print", title, [f"{what} CMYK Print", f"{what} Halftone Pop Art"], f"{what}, in four inks that drift out of step and back.",
                   ["cmyk", "halftone", "misregistration", "pop art", "offset print", "print effect", "retro", "overprint"] + tags + what.lower().split(), CMYK[:3], paper)
        inf["own_page"] = True
        return doc, inf
    make.__name__ = key
    return make


STYLES = {"ink_clowns": "Clowns in drifting CMYK inks", "ink_friends": "Aliens, animals and creatures in drifting CMYK inks", "ink_words": "Big words in drifting CMYK inks (type a word)"}
GENERATORS = {k: _ink(k) for k in STYLES}
