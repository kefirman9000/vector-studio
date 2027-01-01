"""One look, many versions: the settings for other versions of a finished design (colors, zoom, background, look), and which of them are different
enough to be worth having. Used by the window "One look, many versions" (more_ui.py)."""
import random

from . import batch, bolts, clay, compliance, geoart110, glitches, params, press

WHAT = {"colors": "Colors", "zoom": "Size and zoom", "back": "Background", "look": "Look and effects"}
LAVA = ("lava_lines", "lava_ribbons", "lava_etched")
CLAY = ("dither_blobs", "blob_orbit", "blob_tumble")


def _ways(category, style):
    """What can be changed about this style: {what: [settings to try]}."""
    out = {"colors": [{}], "zoom": [{"scale": 0.65}, {"scale": 1.5}, {"density": 1.6}, {"density": 0.6}], "back": [{"background": q} for q in ("dark", "light", "white")], "look": []}
    name = batch.CATEGORIES[category][1].__name__
    if style in LAVA and name.endswith(".retro3d"):
        out["zoom"] = [{"lava_zoom": z} for z in ("0.55", "0.8", "1.15", "1.7", "2.5")]
        if style == "lava_lines":
            out["back"] = [{"lava_back": b, "lava_on": o} for b in geoart110.BACKS if b != "auto" for o in ("same", "plain")]
        out["look"] = [{"lava_glow": c} for c in clay.GLOWS] + [{"lava_glow": "none", "fx_b_mix": m} for m in ("each", "broken", "print", "pixels")]
    elif style in CLAY and name.endswith(".retro3d"):
        out["zoom"] = [{"blob_roll": k} for k in ("barrel", "heap", "planet", "tornado", "screw", "bingo", "wave", "train")] if style == "blob_tumble" else [{"blob_group": k} for k in ("heap", "planet", "ring", "helix")] if style == "blob_orbit" else []
        out["look"] = [{"blob_look": k} for k in clay.LOOKS if k.startswith("glow") and k != "glow_any"] + [{"blob_look": "clay", "fx_b_mix": m} for m in ("each", "broken", "print", "clean", "pixels")]
    else:
        kind = batch.CATEGORIES[category][0]
        if kind not in ("pattern", "icons") and press.takes(style):
            out["look"] = [{"fx_all": k} for k in ("pixel", "cmyk", "lines", "mosaic", "bit")]
        if geoart110.can_top(name, style):
            out["look"] += [{"lava_top": k} for k in ("wax", "stripes", "glow", "mix", "jpeg")]
        if name.rsplit(".", 1)[-1] not in bolts.ON and bolts.can(name, style):
            out["look"] += [{"bolt_top": k, "bolt_color": c} for k, c in (("storm", "ice"), ("strike", "white"), ("arcs", "purple"), ("storm", "green"))]
        if name.rsplit(".", 1)[-1] in bolts.ON:
            out["look"] += [{"bolt_top": k, "bolt_color": c} for k, c in (("storm", "ice"), ("arcs", "purple"), ("strike", "white"), ("burst", "orange"), ("arcs", "green"))]
            out["look"] += [{"bolt_top": "storm", "bolt_look": k} for k in ("dither", "pixel", "dots", "ink", "glitch", "jpeg", "mosh", "mix")]
            out["look"] += [{"bolt_top": k} for k in ("balls", "web", "laser")] + [{"fire_top": "auto", "fire_color": c, "fire_look": k} for c, k in (("fire", "glow"), ("blue", "glow"), ("green", "dither"), ("fire", "flat"), ("purple", "pixel"))] + [{"fx_logo": "mosh", "fx_mosh_way": k} for k in ("drip", "burst", "swirl", "lost", "balls", "smear", "zoom")] + [{"fx_logo": k} for k in glitches.NAMES] + [{"fx_page": k} for k in ("mosh", "sort", "vhs", "ascii", "kaleido", "slit", "heat")]
    return {k: v for k, v in out.items() if v}


def plans(category, style, p, what, seed=None):
    """Settings for one version after another, without an end. p: the settings of the design; what: keys of WHAT that may change."""
    g, ways = random.Random(seed), _ways(category, style)
    can = [k for k in what if k in ways] or ["colors"]
    left = {}

    def draw(k):                                                              # every way once before any comes back
        if not left.get(k):
            left[k] = g.sample(ways[k], len(ways[k]))
        return left[k].pop()
    n = 0
    while True:
        q = dict(p)
        for i, k in enumerate(g.sample(can, len(can))):
            if i == 0 or g.random() < 0.45:
                q.update(draw(k))
                if k == "colors":
                    q.update(color_seed=g.randrange(1, 10 ** 7), picks="")
        if "colors" in can and n % 2:
            q["color_seed"] = g.randrange(1, 10 ** 7)
        n += 1
        yield q


def sign(img):
    th = img.convert("RGB")
    th.thumbnail((360, 360))
    return compliance.dhash(th), compliance.color_sig(th)


def alike(a, others):
    """Too much like one of these: the same picture in nearly the same colors."""
    return compliance.too_similar(a, others, hash_thresh=16, color_thresh=40.0)
