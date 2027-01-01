"""Valentine's Day for the lettering styles: bling, airbrush, foil balloons, graffiti and the logos of metal bands, each with words, colours and things of its own."""
import dataclasses
import math
import random

import numpy as np

from . import params
from .core import Shape, mix
from .metalfin import off
from .overprint import SC

TAU = math.tau
_s = lambda t: [q.strip() for q in t.replace("\n", " ").split(",")]
SWEET = _s("""BE MINE, TRUE LOVE, FOREVER, MY LOVE, XOXO, LOVE, SWEETHEART, MI AMOR, TE AMO, LOVE YOU, KISS ME, HUG ME, CRUSH, MY BOO, BAE, YOU AND ME, ALWAYS, ALL YOURS, MY VALENTINE, VALENTINE, BE MY VALENTINE, CUTIE PIE, HEARTBREAKER, LOVE BUG, HONEY, DARLING, MWAH,
    SOULMATE, MY PERSON, LOVER BOY, LOVER GIRL, DATE NIGHT, SAY YES, LOVE ALWAYS, HEAD OVER HEELS, CRAZY FOR YOU, GALENTINES, SELF LOVE, LOVE WINS, BESTIES, FEBRUARY 14""")
RICH = _s("""ICED OUT LOVE, LOVE IS PRICELESS, RICH IN LOVE, HEART OF GOLD, DIAMOND HEART, PUT A RING ON IT SOON, SPOIL ME, SPOILED, MY QUEEN, MY KING, KING AND QUEEN, TROPHY WIFE, WIFEY, HUBBY, LOVE DONT COST, LOVE LOVES ME, SUGAR DADDY DIET, SUGAR MAMA, RIDE OR DIE, HEART THROB, LOYALTY, POWER COUPLE, LOVE MONEY,
    CHOCOLATE AND CHILL, SINGLE AND PAID, SELF PAID VALENTINE, MY OWN VALENTINE, LUCKY IN LOVE""")
RICH = [q for q in RICH if q not in ("PUT A RING ON IT SOON", "LOVE DONT COST", "SUGAR DADDY DIET")]
LOUD = _s("""LOVE, LUV, XOXO, KISS, CRUSH, MWAH, BABE, BAE, HUGS, BE MINE, MY BOO, CUTIE, SWEET, LOVER, TRUE LOVE, AMOR, SMOOCH, HONEY, KISSES, ADORE, SWOON, TE AMO""")


def _as(**kw):
    """Draw with other settings; what the user has set himself stays."""
    p = params.get()
    plain = params.RenderParams()
    return params.use(dataclasses.replace(p, **{k: v for k, v in kw.items() if k == "word" or getattr(p, k) == getattr(plain, k)}))


def _say(rng, *pools):
    own = params.get().word.strip()
    return own or rng.choice(rng.choice(pools))


def _call(gen, style, name, rng, W, H, pal, tags=(), **kw):
    token = _as(**kw)
    try:
        doc, info = gen(rng, W, H, pal)
    finally:
        params.reset(token)
    return doc, _told(info, style, name, tags)


def _told(info, style, name, tags):
    """The same words for the shop, with the day in them."""
    info = dict(info, style=style)
    full, shorts, desc = info["title_parts"]
    a, *rest = full.split(", ")
    full = ", ".join([a, "Valentine's Day " + name, *rest])
    info["title_parts"] = (full, [f"{q} for Valentine's Day" for q in shorts], desc.rstrip(".") + ", for Valentine's Day.")
    info["tags"] = ["valentines day", "valentine", "love", "romantic", "heart", *tags, *[q for q in info.get("tags", ()) if q not in ("valentine", "love", "heart", "romantic")]]
    info["must"] = ["valentine", "love"]
    return info


def bling_love(rng, W, H, pal=None):
    from . import bling as B, walls
    g = random.Random(rng.getrandbits(40))
    sub = g.choice(["bling_diamond"] * 4 + ["bling_gold"] * 3 + ["bling_glitter"] * 3 + ["bling_halves", "bling_plate", "bling_lines", "bling_giant"])
    metal = g.choice(["holo"] * 4 + ["gold"] * 3 + ["rose"] * 3 + ["silver"] * 2)
    back = g.choice(["rosewall"] * 4 + ["petals"] * 4 + ["silk"] * 3 + ["hologram"] * 3 + ["curtain", "curtain", "leather", "leather", "riches", "lights"])
    token = walls.LOVE.set(True)
    try:
        return _call(B.GENERATORS[sub], "bling_love", "Romantic Typography", rng, W, H, pal, ("roses" if back in ("rosewall", "petals") else "luxury", "jewelry"), word=_say(rng, RICH, SWEET, SWEET), bl_metal=metal, bl_stone=g.choice(["ruby"] * 4 + ["pink"] * 4 + ["diamond"] * 3), bl_back=back,
                     bl_balls=g.choice(["heart"] * 4 + ["love"] * 4 + ["none"] * 3), bl_rain=g.choice(["none"] * 5 + ["petals", "petals", "hearts"]) if back not in ("petals", "rosewall") else "none", bl_sign="none", bl_syrup="none", bl_side=g.choice(["metal", "metal", "metal", "amber" if metal == "gold" else "purple"]))
    finally:
        walls.LOVE.reset(token)


def love_air(rng, W, H, pal=None):
    from . import airbrush
    g = random.Random(rng.getrandbits(40))
    back = g.choice(["hearts"] * 4 + ["roses"] * 3 + ["teddy"] * 3 + ["lips"] * 3 + ["winged"] * 3 + ["locket"] * 3 + ["cherries"] * 2 + ["wings", "lowrider", "lowrider", "shore", "heart"])
    look = g.choice(["fade"] * 4 + ["ice"] * 4 + ["pen"] * 3 + ["chrome"] * 2)
    cloth = g.choice(["white"] * 5 + ["pink"] * 4 + ["heather", "cream", "black", "black"])
    return _call(airbrush.bling_air, "bling_loveair", "Romantic T-Shirt Design", rng, W, H, pal, ("couple", "t shirt design"), word=_say(rng, SWEET), ab_back=back, ab_look=look, ab_cloth=cloth, ab_color=g.choice(["love"] * 6 + ["holo"] * 4))


def love_holo(rng, W, H, pal=None):
    from . import holo
    g = random.Random(rng.getrandbits(40))
    foil = g.choice(["holo"] * 5 + ["candy"] * 5 + ["ember"] * 4 + ["pink"] * 2 + ["red"] * 3 + ["oil"] * 2 + ["opal", "silver", "gold"])
    page = g.choice({"red": ["pastel", "blush", "peach", "swirl", "swirl"], "ember": ["blush", "pastel", "black", "swirl"], "oil": ["hot", "blush", "pastel", "swirl"], "opal": ["hot", "blush", "black"], "pink": ["pastel", "blush", "black", "swirl"],
                     "silver": ["hot", "blush", "swirl"]}.get(foil, ["pastel", "blush", "blush", "peach", "hot", "black", "night"]))
    behind = g.choice(["none"] * 5 + ["heart"] * 4 + ["two", "butterfly", "lips"])
    token = holo.LOVE.set(True)
    try:
        return _call(holo.bling_holo, "bling_lovefoil", "Cute Love Typography", rng, W, H, pal, ("balloon", "stickers"), word=_say(rng, SWEET, LOUD), hl_foil=foil, hl_page=page, hl_behind=behind, hl_heart="yes" if g.random() < 0.55 else "no",
                 hl_stick=g.choice(["love", "love", "things", "things", "things", "balloons", "balloons"] if behind == "none" else ["things", "love", "balloons", "none"]))
    finally:
        holo.LOVE.reset(token)


from .holoart import LOVE_GENERATORS, LOVE_STYLES  # noqa: E402
STYLES = {"bling_love": "Bling love words, hearts and roses", "bling_loveair": "Airbrushed love T-shirt", "bling_lovefoil": "Foil balloon love words", **LOVE_STYLES}
GENERATORS = {"bling_love": bling_love, "bling_loveair": love_air, "bling_lovefoil": love_holo, **LOVE_GENERATORS}
