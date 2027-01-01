"""Batch generation: build, check, de-duplicate, export, and write Adobe CSV."""
import contextvars
import copy
import csv
import datetime
import json
import math
import os
import random
import re
import shutil
import tempfile
import threading

from .unhurried import quietly
from . import logos, valentines, holidays, params, tech, finance, cyber, maps, science, ai, sale, kids, eco, food, botanical, school, music, travel, sports, beauty, tools, gaming, cultures, kawaii, textures, retro, iso, infographics, calendars, planners, objects, cards, brand, geometric, fantasy, worksheets, wedding, posters, fields, fantasyfb, labels, zodiac, social, three_d, modern, elements, news, xmas, papercut, japan, flags, people_scenes, pop_figures, abstract_faces, characters, element_sets, spring_hol, casino, family, hobbies, retro3d, metal, graffiti, underground, bling, glitter, gangglit, holofoil, backgrounds, patterns, icons, ornaments, palettes, metadata, compliance
from .export import to_svg, to_eps, render, EXPORT_SS
from .core import Doc, Path, Shape
from . import fonts as F

CATEGORIES = {
    "Abstract backgrounds": ("background", backgrounds),
    "Tech & digital": ("background", tech),
    "Finance & business": ("background", finance),
    "Cybersecurity": ("background", cyber),
    "AI & futuristic": ("background", ai),
    "Medical & science": ("background", science),
    "World maps": ("background", maps),
    "Sale banners & tags": ("background", sale),
    "Eco & green energy": ("background", eco),
    "Food & drink": ("background", food),
    "Botanical": ("background", botanical),
    "Back to school": ("background", school),
    "Music": ("background", music),
    "Kids": ("background", kids),
    "Travel & summer": ("background", travel),
    "Sports & fitness": ("background", sports),
    "Beauty & spa": ("background", beauty),
    "Tools & construction": ("background", tools),
    "Video games": ("background", gaming),
    "World cultures": ("background", cultures),
    "Kawaii": ("background", kawaii),
    "Textures": ("background", textures),
    "Retro & love": ("background", retro),
    "Isometric": ("background", iso),
    "Infographic elements": ("infographic", infographics),
    "Calendars": ("calendar", calendars),
    "Planners & lists": ("calendar", planners),
    "Seamless patterns": ("pattern", patterns),
    "Icon sets": ("icons", icons),
    "Badges, frames, dividers": ("ornament", ornaments),
    "Collections & stickers": ("ornament", objects),
    "Cards & invitations": ("ornament", cards),
    "Emblems & certificates": ("ornament", brand),
    "Mandalas & geometric": ("ornament", geometric),
    "Fantasy & treasure maps": ("ornament", fantasy),
    "Kids worksheets": ("calendar", worksheets),
    "Wedding stationery": ("ornament", wedding),
    "Retro posters": ("calendar", posters),
    "Sports fields & plays": ("infographic", fields),
    "Fantasy football": ("background", fantasyfb),
    "Packaging labels": ("ornament", labels),
    "Zodiac & astrology": ("ornament", zodiac),
    "Social media highlights": ("ornament", social),
    "3D icons & shapes": ("ornament", three_d),
    "Modern abstract backgrounds": ("background", modern),
    "Tech news": ("background", news),
    "Borders & design elements": ("ornament", elements),
    "Christmas": ("background", xmas),
    "Holidays (paper cut)": ("background", papercut),
    "Japanese New Year & seasons": ("calendar", japan),
    "Flags of the world": ("ornament", flags),
    "People & concept scenes": ("background", people_scenes),
    "Pop graffiti figures": ("background", pop_figures),
    "Abstract face art": ("background", abstract_faces),
    "Character styles": ("background", characters),
    "Trending element sets": ("background", element_sets),
    "Spring holidays": ("background", spring_hol),
    "Casino & games": ("ornament", casino),
    "Family & baby": ("ornament", family),
    "Hobbies & lifestyle": ("ornament", hobbies),
    "Retro 3D & dither": ("background", retro3d),
    "Logo symbols": ("ornament", logos),
    "Metal band logos": ("ornament", metal),
    "Graffiti writing": ("background", graffiti),
    "Bling lettering": ("background", bling),
    "Glitter graphics (2000s)": ("background", glitter),
    "Gangster glitter": ("background", gangglit),
    "Holographic foil": ("background", holofoil),
    "Underground": ("background", underground),
    "Valentine's Day": ("background", valentines),
    "Holiday scenes": ("background", holidays),
}

# Every preset is 15-65 MP and inside Adobe's per-category side limits.
SIZES = {
    "background": [("5600 x 3150  (16:9, 17.6 MP)", 5600, 3150), ("4800 x 3200  (3:2, 15.4 MP)", 4800, 3200),
                   ("6000 x 4000  (3:2, 24 MP)", 6000, 4000), ("4800 x 4800  (1:1, 23 MP)", 4800, 4800),
                   ("3600 x 5400  (2:3 portrait, 19.4 MP)", 3600, 5400)],
    "pattern": [("4800 x 4800  (1:1, 23 MP)", 4800, 4800), ("4000 x 4000  (1:1, 16 MP)", 4000, 4000)],
    "icons": [("4800 x 4800  (1:1, 23 MP)", 4800, 4800), ("4800 x 3600  (4:3, 17.3 MP)", 4800, 3600),
              ("4000 x 4000  (1:1, 16 MP)", 4000, 4000)],
    "infographic": [("4800 x 3200  (3:2, 15.4 MP)", 4800, 3200), ("4800 x 3600  (4:3, 17.3 MP)", 4800, 3600),
                    ("4800 x 4800  (1:1, 23 MP)", 4800, 4800)],
    "calendar": [("3400 x 4800  (portrait, 16.3 MP)", 3400, 4800), ("4800 x 3400  (landscape, 16.3 MP)", 4800, 3400),
                 ("4800 x 4800  (1:1, 23 MP)", 4800, 4800)],
    "ornament": [("4800 x 3600  (4:3, 17.3 MP)", 4800, 3600), ("4800 x 4800  (1:1, 23 MP)", 4800, 4800),
                 ("3600 x 4800  (3:4 portrait, 17.3 MP)", 3600, 4800)],
}

# what the Aspect ratio menu offers, for every category
RATIOS = {"Auto": None, "16:9 wide": 16 / 9, "3:2 wide": 3 / 2, "4:3 wide": 4 / 3, "1:1 square": 1.0, "4:5 tall": 4 / 5, "3:4 tall": 3 / 4, "2:3 tall": 2 / 3, "9:16 phone": 9 / 16, "2:1 banner": 2.0, "3:1 banner": 3.0, "Random mix": "random"}
# seamless patterns repeat a whole number of times both ways, so two of the shapes are a hair different
_TILED = {16 / 9: 7 / 4, 9 / 16: 4 / 7}


def size_for(category, ratio=None, seed=None):
    """(W, H) for a category in an aspect ratio: None = its usual size, "random" = one of its own sizes."""
    kind = CATEGORIES[category][0]
    if ratio is None or ratio is False or ratio == "":
        return SIZES[kind][0][1:]
    if ratio is True or ratio == "random":                       # (1.0 is the square, not True)
        return random.Random(seed).choice(SIZES[kind])[1:]
    if kind == "pattern":
        ratio = min((r for r in RATIOS.values() if isinstance(r, float)), key=lambda r: abs(math.log(r / ratio)))     # shapes that hold whole tiles
        ratio = _TILED.get(ratio, ratio)
    for _n, W, H in SIZES[kind]:
        if abs(W / H / ratio - 1) < 0.01:
            return W, H
    area = min(SIZES[kind][0][1] * SIZES[kind][0][2], 18e6)
    q = {3 / 2: (3, 2), 2 / 3: (2, 3), 4 / 3: (4, 3), 3 / 4: (3, 4), 4 / 5: (4, 5), 7 / 4: (7, 4), 4 / 7: (4, 7), 16 / 9: (16, 9), 9 / 16: (9, 16)}.get(ratio, (ratio, 1))
    u = max(1, round((area / (q[0] * q[1])) ** 0.5 / 10)) * 10                  # whole steps, so the shape is exact
    return round(u * q[0]), round(u * q[1])


ADOBE_CATEGORY_GRAPHIC_RESOURCES = 8
# Sheets of small elements on a plain background look alike to a coarse hash,
# so they use a tighter (less eager) duplicate threshold.
SIM_THRESH = {"background": 14, "pattern": 14, "icons": 8, "ornament": 7, "infographic": 8, "calendar": 3}


RANDOM_SEASON = "random"
SOME_SEASON = "some"         # about a third of the designs get a random holiday, the rest none


def pick_season(season, seed):
    """season "random": a holiday picked from the design's seed (the same seed always gets the same one).
    season "some": the same, but only for about a third of the seeds."""
    if season == SOME_SEASON:
        season = RANDOM_SEASON if random.Random(seed * 11 + 5).random() < 0.35 else None
    if season == RANDOM_SEASON:
        from .seasons import SEASONS
        return random.Random(seed * 7 + 3).choice(list(SEASONS))
    return season



def _fill_iso(doc, W, H, core="Isometric scene"):
    """Isometric scenes that came out small (well under the frame) are scaled up to fill it. Full-frame backdrop
    layers (sky, gradients) stay put; everything else moves with the scene. Big scenes are left alone."""
    names = [n for n, _ in doc.layers]
    if core not in names:
        return
    def bb(shapes):
        bs = [sh.bbox() for sh in shapes]
        bs = [b for b in bs if b]
        if not bs:
            return None
        return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)
    sc = bb([sh for n, ss in doc.layers if n == core for sh in ss])
    if not sc:
        return
    x0, y0, x1, y1 = sc
    cover = max((x1 - x0) / W, (y1 - y0) / H)
    if cover >= 0.62:
        return
    k = min(1.6, 0.84 * W / (x1 - x0), 0.84 * H / (y1 - y0))
    if k <= 1.05:
        return
    ox, oy = W / 2 - (x0 + x1) / 2 * k, H / 2 - (y0 + y1) / 2 * k
    for n, ss in doc.layers:
        lb = bb(ss)
        if lb is None or (lb[2] - lb[0] >= W * 0.95 and lb[3] - lb[1] >= H * 0.9):
            continue                                            # a backdrop: leave it
        for sh in ss:
            sh.path = sh.path.map(lambda x, y: (x * k + ox, y * k + oy))
            if getattr(sh, "width", None):
                sh.width = sh.width * k

ONCE = contextvars.ContextVar("vector_studio_once", default=None)      # a dict in here: the next design is drawn once and kept, for the same one cut to its page


def _twin(doc):
    """The design once more, so that what is done to one leaves the other as it is."""
    new, paths = copy.copy(doc), {}

    def shape(s):
        t = copy.copy(s)
        p = paths.get(id(s.path))
        if p is None:
            p = paths[id(s.path)] = Path(list(s.path.cmds))
        t.path = p
        return t
    new.layers = [type(q)((q[0], [shape(s) for s in q[1]])) for q in doc.layers]
    return new


@quietly
def make_one(kind_mod, style, seed, W, H, mood, season=None, rp=None):
    """Build one design. rp: RenderParams (scale, density, stroke, colors...)."""
    season = pick_season(season, seed)
    if kind_mod in (calendars, planners):     # their own color schemes: a holiday would only mislabel them
        season = None
    rp = rp if isinstance(rp, params.RenderParams) else params.RenderParams.from_dict(rp or {})
    if params.MADE.get() is not None:
        params.MADE.get().clear()
    if rp.fx_all == "auto" or rp.fx_pool:
        from . import press
        rp = press.settle(rp, style, seed)
    if rp.blend:                                 # two genres in one picture
        from . import fusion
        both = fusion.make(kind_mod, style, seed, W, H, mood, season, rp)
        if both:
            return both
    if kind_mod not in (backgrounds, tech, finance, cyber, ai, science, maps, sale, kids, eco, food, botanical, school, music, travel, sports, beauty, tools,
                        gaming, cultures, kawaii, textures, retro, iso, news) and (rp.copy_space != "none" or rp.mix_style):
        rp = params.RenderParams.from_dict(dict(rp.to_dict(), copy_space="none", mix_style=""))  # backgrounds only
    token = params.use(rp)
    from . import fonts as _fonts
    ftoken = _fonts.activate(_fonts.choose(kind_mod.__name__, style, rp.font, random.Random(seed ^ 0x5F3759)), min(W, H))
    try:
        rng = random.Random(seed)
        rng.seed_no = seed                           # logo symbols: the seed is the mark's own code
        if style == "festive" and not season:
            from .seasons import SEASONS
            season = rng.choice(list(SEASONS))
        allow_dark = (style not in ("frame",)) or rp.background != "palette"
        pal = palettes.choose(rng, mood, allow_dark=allow_dark, season=season)
        if rp.color_seed:       # colors re-rolled on their own: the layout's random stream is untouched
            pal = palettes.choose(random.Random(rp.color_seed), mood, allow_dark=allow_dark, season=season)
        palettes.apply_overrides(pal, rp, rng)
        if rp.picks:
            from . import picks
            picks.palette(pal)
        if kind_mod.__name__.endswith(".icons") and rp.icon_ready and pal.dark_bg:
            # transparent icons are shown on white: pick colors that read on a light background
            palettes.apply_overrides(pal, params.RenderParams(background="white"), rng)
        state, pal_ = rng.getstate(), copy.deepcopy(pal)

        def as_still():
            r = random.Random()
            r.setstate(state)
            r.seed_no = seed
            iso.set_view(rp.iso_turn, rp.iso_tilt)
            try:
                d = kind_mod.GENERATORS[style](r, W, H, copy.deepcopy(pal_))[0]
            finally:
                iso.set_view(0.0, 1.0)
            _fill_iso(d, W, H)
            return d

        def like():
            return recolor.still((kind_mod.__name__, style, seed, W, H, mood, repr(season), repr(rp)), as_still)
        iso.set_view(rp.iso_turn, rp.iso_tilt)       # isometric scenes can be seen from another angle (classic by default)
        try:
            by_hand = None
            if rp.picks:
                from . import picks
                by_hand = []
                ptoken = picks.ASKED.set(by_hand)
            try:
                from . import bolts
                bolts.SEEN.clear()                         # (it tells where its balls and letters are, if it knows)
                once = ONCE.get() if not rp.picks else None
                own = (kind_mod.__name__, style, seed, W, H, mood, repr(season), repr(dict(rp.to_dict(), trim=False))) if once is not None else None
                if once and own in once:
                    doc, info, state_, pal, seen = once.pop(own)
                    rng.setstate(state_)
                    bolts.SEEN.update(seen)
                else:
                    doc, info = kind_mod.GENERATORS[style](rng, W, H, pal)
                    if once is not None:
                        once[own] = _twin(doc), {k: copy.copy(v) for k, v in info.items()}, rng.getstate(), copy.deepcopy(pal), dict(bolts.SEEN)
            finally:
                if by_hand is not None:
                    picks.ASKED.reset(ptoken)
        finally:
            iso.set_view(0.0, 1.0)
        _fill_iso(doc, W, H)
        from . import recolor
        by_hand = by_hand == []                                               # picked colours, and a style that doesn't know them: it gets them now
        if style not in recolor.AUTO:
            recolor._late()
        if style in recolor.NEVER or rp.picks and not by_hand:
            pass
        elif mood == "valentine" and (style in recolor.FIXED or style in recolor.AUTO or style in recolor.LOVE_TOO):
            recolor.remap(doc, info, pal, seed=rp.color_seed or seed, mode=recolor.AUTO.get(style, ""), like=like())       # each main colour goes to a pink, red, cream or gold
        elif style in recolor.FIXED and (by_hand or rp.color_seed or mood not in (None, "", "random") or random.Random(seed ^ 0xC010).random() < 0.4):
            recolor.apply(doc, info, pal, seed=rp.color_seed or seed, like=like())       # designs with their own colour scheme still follow the chosen palette
        elif style in recolor.AUTO and (by_hand or rp.color_seed or mood not in (None, "", "random")):
            if style in recolor.REMAP:
                k = 0
                while not by_hand and rp.color_seed and mood in (None, "", "random") and k < 12 and not recolor.lively(pal):      # a grey palette only when asked for
                    k += 1
                    pal = palettes.choose(random.Random(rp.color_seed + k * 7919), mood, allow_dark=allow_dark, season=season)
                recolor.remap(doc, info, pal, seed=rp.color_seed or seed, mode=recolor.AUTO[style], like=like())
            else:
                recolor.apply(doc, info, pal, seed=rp.color_seed or seed, mode=recolor.AUTO[style], auto=True, like=like())
        elif by_hand and not getattr(doc, "paint", None) and not picks.used(like() or doc, pal):
            recolor.remap(doc, info, pal, seed=seed, like=like())
        if info.get("noun", "x") == "" and info.get("kind") == "background":      # full pictures, not design elements
            info["size_class"] = "large_digital"
        info.setdefault("themed", kind_mod not in (backgrounds, tech, patterns, icons, ornaments, infographics))
        if rp.mix_style and info.get("kind") == "background":
            _mix(doc, info, rp, seed, W, H, pal, style)
        if rp.copy_space != "none" and info.get("kind") == "background":
            info["tags"] = ["copy space"] + list(info.get("tags", []))
            info["copy_space"] = rp.copy_space
        if rp.stroke != 1.0 and not info.get("fixed_stroke"):     # hairline art keeps its exact widths
            for _, shapes in doc.layers:
                for sh in shapes:
                    if sh.stroke and sh.width > 0 and not (sh.fill and sh.fill == sh.stroke):  # keep seam hairlines
                        sh.width *= rp.stroke
        if not getattr(rp, "max_colors", 0):
            from .bands import fill
            fill(doc)                  # gradients get all their shades: no steps
        if rp.trim:
            from .trim import trim_doc
            trim_doc(doc)
        if rp.background != "palette" and kind_mod not in (icons, calendars, planners, maps, textures, cards, brand, fantasy, worksheets, wedding, posters, fields, fantasyfb, labels, zodiac, social, three_d, modern, metal, graffiti, bling, glitter, gangglit) and doc.background \
                and doc.background.upper() != pal.bg.upper():
            _force_background(doc, info, pal.bg)
        finish(doc, info, rp)
        from .smoothing import refine
        refine(doc, style)             # curves drawn with too few points get rounded off
        if rp.trim:                    # and what the rounding pushed over the edge is cut again
            trim_doc(doc)
        from . import anim, elements_fx, press
        parts = elements_fx.start(doc, rp) if anim.t() is None and (rp.fx_e_own or elements_fx.ASKED.get()) else None      # (parts picked by hand)
        if press.wanted(rp) and anim.t() is None and press.takes(style) and info.get("kind") not in ("pattern", "icons"):      # (a tile has to go on at its edges)
            press.dress(doc, info, style, seed)      # pixels, dots or lines that were asked for
        if parts:
            elements_fx.lay(doc, info, parts, style, seed)
        if style.startswith("brick_") and anim.t() is None:
            from .bricks9 import charged
            rp = charged(rp, style, seed)  # letters of bricks may bring their own fire and lightning
        if rp.ride != "none" and anim.t() is None:
            from . import riders
            top = riders.asked(rp, kind_mod.__name__, style, seed)
            if top:
                riders.dress(doc, info, top, seed)         # eyeballs and the like round a logo
        if rp.fire_top != "none" and anim.t() is None:
            from . import flames
            top = flames.asked(rp, press.home(kind_mod.__name__, style))
            if top:
                flames.dress(doc, info, top, seed)         # fire on a logo
        if rp.lava_top != "none" and anim.t() is None:
            from . import geoart110
            top = geoart110.asked(rp, kind_mod.__name__, style)
            if top:
                geoart110.dress(doc, info, top, seed)      # liquid wax on top of a logo
        if rp.bolt_top != "none" and anim.t() is None:
            from . import bolts
            top = bolts.asked(rp, press.home(kind_mod.__name__, style), style)
            if top:
                bolts.dress(doc, info, top, seed)          # lightning on it
        doc.guard_all()                # the hole rule: letters, rings and badges never get their holes filled
        kinds = _fonts.used_kinds()
        if kinds:                      # the lettering style is worth a keyword or two
            info["fonts"] = _fonts.used_fonts()
            extra = [w for k in kinds if k != "sans" for w in _fonts.STYLE_WORDS[k][:2]]
            info["tags"] = list(info.get("tags", [])) + [w for w in extra if w not in info.get("tags", [])]
        info["season"] = season
        info["palette"] = f"{pal.mood} / {pal.name}"
        meta = metadata.build(info, rng)
        if params.MADE.get() is not None:
            info["made"] = params.noted((style, seed, W, H, season, repr(rp)))
        return doc, info, meta
    finally:
        _fonts.reset(ftoken)
        params.reset(token)


# ---------------------------------------------------------------- avoiding "too similar" rejections
# Adobe Stock turns down designs it finds too close to what a contributor has already sent, even when the pixels
# differ: ten sports-ball patterns over a month read as one idea sent ten times. Two answers, both settings:
SET_N = 0           # 4, 6 or 9: put that many variations of one style on one sheet ("Set of 4 ..."), one submission
SET_BACKGROUNDS = False   # the generic background categories below come as sets of 4-9 (each tile its own colours)
GENERIC_BG = {"Abstract backgrounds", "Modern abstract backgrounds", "Textures", "Seamless patterns"}
STYLE_LIMIT = 4     # skip a style already exported this many times in the last STYLE_DAYS days (0 = off)
STYLE_DAYS = 30
SKIP_SIMILAR = False      # leave out designs that look like one made before or another one in the batch (a setting; the owner has it off)
_SET_GRID = {4: (2, 2), 6: (3, 2), 9: (3, 3)}


def make_set(kind_mod, style, seed, W, H, mood, season=None, rp=None, n=4):
    """n variations of one style, each made at tile size, trimmed to its tile, and laid out on one light sheet with
    even gaps. Each tile gets its own mixed-up look (layout, scale, detail), so the sheet shows real variety."""
    from .core import rect as _rect
    cols, rows = _SET_GRID.get(n, (2, 2))
    if n == 6 and H > W:
        cols, rows = 2, 3
    g = min(W, H) * 0.03
    tw, th = int((W - g * (cols + 1)) / cols), int((H - g * (rows + 1)) / rows)
    base = rp.to_dict() if isinstance(rp, params.RenderParams) else dict(rp or {})
    sheet = Doc(W, H, "#F4F4F2")
    sheet.layer("Tiles")
    infos = []
    # every tile its own colours: a palette whose name, ground and lead colour all differ from the tiles before
    used, crng = [], random.Random(seed * 31 + 7)

    def far(a, b, d=70):
        ra, rb = palettes.hex_to_rgb(a), palettes.hex_to_rgb(b)
        return sum((x - y) ** 2 for x, y in zip(ra, rb)) ** 0.5 > d
    color_seeds = []
    for k in range(n):
        cs = None
        for _ in range(60):
            c_ = crng.randrange(1, 10 ** 9)
            p_ = palettes.choose(random.Random(c_), mood, season=season)
            lead = p_.colors[0] if p_.colors else p_.bg
            if all(p_.name != q.name and (far(p_.bg, q.bg) or far(lead, q.colors[0] if q.colors else q.bg)) for q in used):
                cs = c_
                used.append(p_)
                break
        color_seeds.append(cs or crng.randrange(1, 10 ** 9))
    for k in range(n):
        sk = 10 ** 6 + (seed * 7 + k * 104729) % (9 * 10 ** 6)
        rp_k = params.RenderParams.from_dict(dict(mix_params(random.Random(sk * 13 + 1), base), trim=True, color_seed=color_seeds[k]))
        d, info, _m = make_one(kind_mod, style, sk, tw, th, mood, season, rp_k)
        if k == 0 and _is_collection(info):
            # already a sheet of many things (icons, element sets, ornaments): a set of sheets makes no sense,
            # so this style stays a single design
            return make_one(kind_mod, style, seed, W, H, mood, season, rp)
        x0 = g + (k % cols) * (tw + g)
        y0 = g + (k // cols) * (th + g)
        if d.background:
            sheet.add("Tiles", Shape(_rect(x0, y0, tw, th), fill=d.background))
        for name, shapes in d.layers:
            for sh in shapes:
                sh.path = sh.path.translate(x0, y0)
                sheet.add(name, sh)
        infos.append(info)
    info = dict(infos[0])
    kind = info.get("kind")
    plural = {"background": "Backgrounds", "pattern": "Seamless Patterns"}.get(kind, "Designs")
    subject = info.get("subject", style.replace("_", " ").title())
    subject = re.sub(r"\b(Seamless )?(Background|Pattern)s?\b", "", subject, flags=re.I)     # the plural goes on the end
    if "Seamless" in plural:
        subject = re.sub(r"\bSeamless\b", "", subject, flags=re.I)
    subject = re.sub(r"\s{2,}", " ", subject).strip(" ,")
    subject = _decolor(subject)
    info.update(subject=f"Set of {n} {subject} {plural} In {n} Colorways", short_subject=f"Set of {n} {subject} {plural}", noun="", themed=True,
                kind="background" if kind in ("background", "pattern") else kind, set_n=n)
    info["tags"] = list(dict.fromkeys(list(info.get("tags") or []) + ["colorways", "color variations"]))
    info.pop("repeats", None)                 # a sheet of swatches is not itself a repeating tile
    tp = info.pop("title_parts", None)        # a design that writes its own title: make that title a set's
    if tp:
        t0, shorts, desc = tp
        head, _, tail = t0.partition(", ")
        head = re.sub(r"\b(Seamless )?(Background|Pattern)s?\b", "", head, flags=re.I).strip(" ,")
        if "Seamless" in plural:
            head = re.sub(r"\s{2,}", " ", re.sub(r"\bSeamless\b", "", head, flags=re.I)).strip(" ,")
        head, tail = _decolor(head), _decolor(tail)
        info["title_parts"] = (f"Set of {n} {head} {plural} In {n} Colorways" + (f", {tail}" if tail else ""),
                               [f"Set of {n} {_decolor(re.sub(r'(Background|Pattern)s?$', '', x)).strip()} {plural}" for x in shorts],
                               f"A set of {n} variations, each in its own colours. " + desc)
    info["tags"] = ["set", "collection", "bundle"] + [t for t in info.get("tags", []) if t not in ("set", "collection", "bundle")]
    meta = metadata.build(info, random.Random(seed))
    for key in ("title", "adobe_title"):                    # each tile has its own colours: name none of them
        if meta.get(key):
            t = _decolor(meta[key])
            t = re.sub(r"\b(On|With|And)\s+(Background|Backdrop)\b", "", t, flags=re.I)
            meta[key] = re.sub(r"\s{2,}", " ", re.sub(r"\s+([,.])", r"\1", t)).strip(" ,")
    if meta.get("description"):
        meta["description"] = re.sub(r"\bin ([a-z ]+, )*[a-z ]+ and [a-z ]+(?=[ .,])", f"in {n} colorways", meta["description"], count=1)
    info["colors"] = list(dict.fromkeys(c for i_ in infos for c in i_.get("colors", [])))[:8]
    extra = [w for w in palettes.color_names(info["colors"], 8) if w and w not in meta["keywords"]]
    if extra and isinstance(meta.get("keywords"), list):  # every tile's colours still help people find it
        keep = max(0, 49 - len(extra[:6]))
        meta["keywords"] = meta["keywords"][:keep] + extra[:6]
    return sheet, info, meta


_COLOR_WORDS = None


def _decolor(text):
    """Take colour words out of a title (a set's tiles each have their own colours, so 'In Blue And Orange' or
    'Teal And Navy' would describe only the first tile)."""
    global _COLOR_WORDS
    if _COLOR_WORDS is None:
        words = {n for n, _ in palettes.COLOR_NAMES} | {"blue", "green", "orange", "purple", "pink", "yellow", "brown", "teal",
                                                         "navy", "gold", "golden", "silver", "lime", "mint", "lavender", "lilac",
                                                         "turquoise", "magenta", "peach", "sage", "mustard", "olive", "indigo",
                                                         "violet", "rose", "crimson", "emerald", "pastel", "neon", "warm", "cool",
                                                         "light", "dark", "bright", "soft", "vibrant", "muted", "vintage",
                                                         "detailed", "fresh", "stylish", "bold", "deep", "rich", "sand", "rust"}
        alt = "|".join(sorted((re.escape(w) for w in words), key=len, reverse=True))
        _COLOR_WORDS = re.compile(rf"(?:\bIn\s+)?(?:\b(?:{alt})\b[\s-]*)+(?:(?:And|&)\s+(?:\b(?:{alt})\b[\s-]*)+)?(?:Colou?rs?\b)?", re.I)
    out = _COLOR_WORDS.sub(" ", text)
    out = re.sub(r"\s+([,.])", r"\1", re.sub(r"\s{2,}", " ", out)).strip(" ,")
    return re.sub(r",\s*,", ",", out)


def _is_collection(info):
    subj = (info.get("subject") or "").lower()
    tp = info.get("title_parts")
    if tp and str(tp[0]).lower().startswith("set of"):
        return True
    return (info.get("kind") in ("icons", "ornament")
            or (info.get("size_class") == "design_elements" and info.get("kind") != "pattern")
            or subj.startswith("set of") or " set" in subj or "collection" in subj or "swatches" in subj)


def build(kind_mod, c, rp=None):
    """Make the design a candidate stands for: one design, or a set sheet when it was planned as one."""
    rp = rp if rp is not None else c.get("params")
    if c.get("set_n"):
        return make_set(kind_mod, c["style"], c["seed"], c["W"], c["H"], c["mood"], c["season"], rp, c["set_n"])
    return make_one(kind_mod, c["style"], c["seed"], c["W"], c["H"], c["mood"], c["season"], rp)


def _style_hist_path(root):
    return os.path.join(root, "style_history.json")


def load_style_history(root):
    try:
        with open(_style_hist_path(root)) as f:
            return [tuple(x) for x in json.load(f)]
    except Exception:
        return []


def note_styles(root, items):
    """Remember exported (category, style) pairs with the time, for the style limit."""
    import time as _t
    hist = load_style_history(root) + [(c, st, int(_t.time())) for c, st in items]
    cut = _t.time() - 120 * 86400
    hist = [h for h in hist if h[2] >= cut][-20000:]
    try:
        with open(_style_hist_path(root), "w") as f:
            json.dump(hist, f)
    except OSError:
        pass


def recent_style_counts(root, days=None):
    import time as _t
    cut = _t.time() - (days or STYLE_DAYS) * 86400
    out = {}
    for c, st, t in load_style_history(root):
        if t >= cut:
            out[(c, st)] = out.get((c, st), 0) + 1
    return out


def _page_shows(doc):
    """How much of the page is bare background, 0 to 1, and a function that says how much of a colour's edge lies on the bare
    page (from a small render on a colour no design uses)."""
    import numpy as np
    from .export import render
    old = doc.background
    try:
        doc.background = "#FE01FD"
        a = np.asarray(render(doc, 640, supersample=1).convert("RGB")).astype(int)
    finally:
        doc.background = old
    page = np.abs(a - (254, 1, 253)).sum(2) < 12

    def touch(c):
        m = np.abs(a - [int(c[i:i + 2], 16) for i in (1, 3, 5)]).sum(2) < 9
        if not m.any():
            return 1.0                                                        # too fine to see: a hairline or a speck
        on = other = 0
        for ax, d in ((0, 2), (0, -2), (1, 2), (1, -2)):
            q, g = np.roll(m, d, ax), np.roll(page, 0, ax)
            on += int((q & g & ~m).sum())
            other += int((q & ~g & ~m).sum())
        return on / max(1, on + other)
    return float(page.mean()), touch


def _force_background(doc, info, bg):
    """A style that picks its own background color gets the one the user asked for; colors that would
    disappear against it are pushed away from it. A picture that fills the page has no background to change, and a drawing
    with many shades keeps them all: moving a few of them would break its light and shadow."""
    from .core import contrast, luminance, mix
    if info.get("own_page") or {"cmyk", "overprint", "riso", "risograph"} & {str(q).lower() for q in info.get("tags", [])}:
        return                                                                # printed inks mix with their paper; some styles see to the page themselves
    shows, touch = _page_shows(doc)
    if shows < 0.12:
        return
    old = doc.background
    many = len({c for _, shapes in doc.layers for sh in shapes for c in (sh.fill, sh.stroke) if c}) > 48
    doc.background = bg
    away = "#FFFFFF" if luminance(bg) < 0.3 else "#1A1A1A"
    fixed = {}
    rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]

    def fix(c):
        if not c or not c.startswith("#") or len(c) != 7:
            return c
        if c not in fixed:
            out = c
            near = max(abs(x - y) for x, y in zip(rgb(c), rgb(old)))
            if c.upper() == old.upper():
                out = bg if not many or touch(c) > 0.3 else c
            elif contrast(c, old) < 1.3 and near < 40 and touch(c) > 0.3:   # decoration tinted from the old background: retint it to the new one
                out = mix(bg, away, 0.06 + 0.25 * (contrast(c, old) - 1))
            elif not many and contrast(c, bg) < 1.6 and touch(c) > 0.25:      # it would vanish into the new page
                t = 0.0
                while contrast(out, bg) < 1.6 and t < 0.6 + 0.3 * (luminance(bg) < 0.3):
                    t += 0.15
                    out = mix(c, away, t)
            fixed[c] = out
        return fixed[c]
    for _, shapes in doc.layers:
        for sh in shapes:
            sh.fill, sh.stroke = fix(sh.fill), fix(sh.stroke)
    info["bg"] = bg


def _mix(doc, info, rp, seed, W, H, pal, style):
    """Layer a second background style over or under the main one, in the same palette."""
    try:
        group, st2 = rp.mix_style.split(":", 1)
    except ValueError:
        return
    mod2 = {"bg": backgrounds, "tech": tech, "fin": finance, "cyber": cyber, "ai": ai}.get(group)
    if not mod2 or st2 not in mod2.GENERATORS or st2 == style:
        return
    doc2, info2 = mod2.GENERATORS[st2](random.Random(seed * 31 + 7), W, H, pal)
    layers2 = [(f"Mix - {n}", s) for n, s in doc2.layers]
    if rp.mix_mode == "under":
        doc.background = doc2.background
        doc.layers[:0] = layers2
    else:
        doc.layers.extend(layers2)
    info["motifs"] = list(info.get("motifs", []))[:3] + list(info2.get("motifs", []))[:3] + list(info.get("motifs", []))[3:]
    info["tags"] = list(info.get("tags", [])) + list(info2.get("tags", []))[:3]
    info["subject"] = f"{info['subject']} and {info2['subject']}"
    info["colors"] = list(dict.fromkeys(list(info.get("colors", [])) + list(info2.get("colors", []))))
    if info2.get("tech"):
        info["tech"] = True


def finish(doc, info, rp):
    """Final clean-up: Adobe-style icons (transparent, outlined, merged) and optional outlining."""
    if info.get("kind") == "icons" and rp.icon_ready:
        doc.background = None
        from .outline import outline_doc
        outline_doc(doc)
    elif rp.outline:
        from .outline import outline_doc
        outline_doc(doc)
    return doc


def slug(title, seed):
    words = re.sub(r"[^a-z0-9 ]", "", title.lower()).split()
    words = [w for w in words if w not in metadata.SMALL and w != "vector"][:6]
    return "-".join(words) + f"-{seed}"


def load_history(root):
    p = os.path.join(root, "similarity_history.json")
    try:
        with open(p) as f:
            return [(int(h), c) for h, c in json.load(f)]
    except Exception:
        return []


def save_history(root, hist):
    p = os.path.join(root, "similarity_history.json")
    with open(p, "w") as f:
        json.dump([[str(h), c] for h, c in hist[-5000:]], f)


def mix_params(rng, rp):
    """'Mix it up': vary size, detail, randomness and layout per design. Only knobs still at their default
    are changed, so anything set by hand stays as set."""
    d = params.RenderParams()
    base = rp.to_dict() if isinstance(rp, params.RenderParams) else dict(rp or {})
    out = dict(d.to_dict(), **base)
    pick = {"scale": round(rng.uniform(0.72, 1.4), 2),
            "density": round(rng.choice([rng.uniform(0.65, 1.0), rng.uniform(1.0, 1.7)]), 2),
            "variation": round(rng.uniform(0.55, 1.7), 2),
            "rotation": rng.choice(["auto", "auto", "upright", "slight", "random"]),
            "layout": rng.choice(["auto", "auto", "scatter", "grid", "rows", "border", "corners", "diagonal", "wreath"]),
            "pattern_layout": rng.choice(["auto", "auto", "tossed", "grid", "brick", "halfdrop", "rows", "tilted", "ditsy"]),
            "max_colors": rng.choice([0, 0, 0, 2, 3, 4]),
            "background": rng.choice(["palette"] * 5 + ["light", "white", "dark"])}
    for k, v in pick.items():
        if out.get(k) == getattr(d, k):
            out[k] = v
    return out


def _palette_pool(mood, season):
    if season in (RANDOM_SEASON, SOME_SEASON):
        return 200
    if season:
        from .seasons import SEASONS
        return len(SEASONS[season]["palettes"])
    if mood == "random":
        return len(palettes.CURATED) + 10
    return max(1, sum(1 for m, _, _ in palettes.CURATED if m == mood))



def _design_failed(category, style, seed, W, H, e, log):
    """Note a design that crashed (in the log and in the error report) so a batch can carry on without it."""
    import sys as _sys
    log(f"  skipped one {category} / {style} design (seed {seed}, {W}x{H}): {type(e).__name__}: {e}")
    try:
        from . import report
        report.note_error(type(e), e, _sys.exc_info()[2] or e.__traceback__, f"design {category} / {style} seed {seed} {W}x{H}")
    except Exception:
        pass

_one_at_a_time = threading.Lock()          # drawing in this process: the design code keeps things in its modules


def _try_one(category, style, seed, W, H, mood, season, rp, n_set, thumb):
    """One candidate for plan(), in a worker or right here: (meta, palette, sig, picture), or a text when it can't be made."""
    said = []
    try:
        mod = CATEGORIES[category][1]
        if n_set:
            doc, info, meta = make_set(mod, style, seed, W, H, mood, season, rp, n_set)
        else:
            doc, info, meta = make_one(mod, style, seed, W, H, mood, season, rp)
    except Exception as e:               # one design that breaks is skipped (and noted), not the whole batch
        _design_failed(category, style, seed, W, H, e, lambda msg="", **k: said.append(msg))
        return said
    img = render(doc, thumb)
    return meta, info["palette"], (compliance.dhash(img), compliance.color_sig(img)), img


def plan(category, styles, count, W, H, mood="random", season=None, seed=None, spread=True,
         check_history=True, out_root="output", progress=None, should_stop=lambda: False, thumb=360, rp=None, mix=False,
         rand_size=False, set_n=None, style_limit=None, words=()):
    """Make `count` distinct candidates (in memory, nothing written). rand_size: every design gets a random
    size preset of its kind (landscape, square or portrait).

    Variety rules when `spread` is on: styles rotate and no style exceeds an even
    share; a palette is reused only once the palette pool is used up; any design
    too similar to another candidate or to past exported work is skipped.
    """
    kind, mod = CATEGORIES[category]
    styles = [st for st in (styles or []) if st in mod.GENERATORS]     # a saved pick of a style that was removed is skipped
    if not styles:
        styles = [st for st in mod.STYLES if st not in ASKED_ONLY]
        tied = getattr(mod, "SEASON_STYLES", {})      # styles made for one holiday only fit batches for that holiday
        if tied and season and season not in ("random", "some"):
            styles = [st for st in styles if st not in tied or season in tied[st]] or styles
        styles = [st for st in styles if random.Random(f"{seed}{st}").random() < SELDOM.get(st, 1.0)] or styles
    master = random.Random(seed)
    set_n = SET_N if set_n is None else set_n
    style_limit = STYLE_LIMIT if style_limit is None else style_limit
    log = progress or (lambda *a, **k: None)
    recent = recent_style_counts(out_root) if check_history else {}
    if style_limit and recent and check_history:
        # styles already sent a lot lately are held back (Adobe turns down repeats of one idea), unless that would
        # leave nothing: then only the least-sent ones are kept
        ok = [st for st in styles if recent.get((category, st), 0) < style_limit]
        if not ok:
            low = min(recent.get((category, st), 0) for st in styles)
            ok = [st for st in styles if recent.get((category, st), 0) == low]
        held = [st for st in styles if st not in ok]
        if held:
            log(f"  held back {len(held)} style(s) you've sent {style_limit}+ times in the last {STYLE_DAYS} days: "
                f"{', '.join(mod.STYLES.get(st, st) for st in held[:6])}{'...' if len(held) > 6 else ''}")
        styles = ok
    history = load_history(out_root) if check_history and SKIP_SIMILAR else []
    sigs = []
    style_cap = math.ceil(count / len(styles)) if spread else count
    pal_cap = max(1, math.ceil(count / _palette_pool(mood, season))) if spread else count
    style_n, pal_n = {}, {}
    cands, skipped, attempts = [], {"similar": 0, "variety": 0}, 0
    order = styles[:]
    master.shuffle(order)        # rotate from a random style: a batch asking a category for 1-2 designs must not always get its first styles
    order.sort(key=lambda st: recent.get((category, st), 0))     # styles sent least lately come first
    seeds = []

    def job(k, used):
        """What the k-th try draws, when each style was used so often."""
        while len(seeds) <= k:
            seeds.append(master.randrange(10 ** 6, 10 ** 7))
        avail = [s for s in order if used.get(s, 0) < style_cap] or order
        style, s = avail[k % len(avail)], seeds[k]
        # a style used again in this batch always gets a mixed-up look, so repeats differ in layout, not just colour
        rp_c = mix_params(random.Random(s * 13 + 1), rp) if (mix or used.get(style, 0) >= 1) else rp
        if words:                        # from a search: what it shows is what was asked for
            rp_c = find.dress(category, style, words, rp_c, s)
        w, h = size_for(category, rand_size, s * 17 + 9) if rand_size else (W, H)      # True: any of its sizes; a number: that aspect ratio
        n_set = set_n if set_n and set_n > 1 else 0
        if not n_set and SET_BACKGROUNDS and category in GENERIC_BG:
            n_set = random.Random(s * 3 + 5).choice([4, 4, 4, 6, 9])
        return category, style, s, w, h, mood, pick_season(season, s), rp_c, n_set, thumb

    from . import find, prefetch
    ahead = {}                           # try -> (what it draws, its Future): drawn by the workers before their turn

    def drawn(k):
        """The k-th try, and the ones that come next when all goes well are begun. A try that turns out to need another style is asked again."""
        used = dict(style_n)
        for j in range(k, min(count * 12, k + min(count - len(cands), prefetch.at_once()))):
            want = job(j, used)
            used[want[1]] = used.get(want[1], 0) + 1
            if j not in ahead or ahead[j][0] != want:
                if j in ahead:
                    ahead[j][1].cancel()
                ahead[j] = want, prefetch.side_job(_try_one, *want)
        want = job(k, style_n)
        if k in ahead:
            try:
                return want, ahead.pop(k)[1].result()
            except Exception:            # the workers are gone: draw it here
                pass
        with _one_at_a_time:
            return want, _try_one(*want)

    while len(cands) < count and attempts < count * 12:
        if should_stop():
            log("Stopped by user.")
            break
        attempts += 1
        (_c, style, s, W, H, _m, season_c, rp_c, n_set, _t), got = drawn(attempts - 1)
        if isinstance(got, list):
            for msg in got:
                log(msg)
            skipped['errors'] = skipped.get('errors', 0) + 1
            continue
        meta, pkey, sig, img = got
        if words and attempts < count * 5 and not find.shows(category, style, words, meta, rp_c):
            skipped["other"] = skipped.get("other", 0) + 1
            continue
        if spread and not pkey.startswith("harmony") and pal_n.get(pkey, 0) >= pal_cap:
            skipped["variety"] += 1
            continue
        if SKIP_SIMILAR and compliance.too_similar(sig, history + sigs, hash_thresh=SIM_THRESH[kind]):
            skipped["similar"] += 1
            continue
        # recolor guard: Adobe allows up to three meaningful variations and color swaps don't count,
        # so at most 3 designs may share the same shapes (near-identical layout, any colors)
        if SKIP_SIMILAR and spread and sum(1 for o in sigs if bin(o[0] ^ sig[0]).count("1") <= max(4, SIM_THRESH[kind] // 2)) >= 3:
            skipped["recolor"] = skipped.get("recolor", 0) + 1
            continue
        sigs.append(sig)
        style_n[style] = style_n.get(style, 0) + 1
        pal_n[pkey] = pal_n.get(pkey, 0) + 1
        cand = {"category": category, "style": style, "seed": s, "season": season_c, "mood": mood,
                "params": (rp_c.to_dict() if isinstance(rp_c, params.RenderParams) else (rp_c or {})),
                "W": W, "H": H, "palette": pkey, "meta": meta, "sig": sig, "thumb": img, "keep": True,
                "set_n": n_set}
        cands.append(cand)
        log(f"  candidate {len(cands)}/{count}: {style}, {pkey}", candidate=cand, done=len(cands), total=count)
    for _want, f in ahead.values():
        f.cancel()
    log(f"Made {len(cands)} candidates ({skipped['similar']} too similar, {skipped['variety']} skipped for variety, "
        f"{skipped.get('recolor', 0)} recolors held back).",
        done=len(cands), total=count)
    return cands


def every_flag(style, codes, W, H, seed=None, same=True, rp=None, mood="random"):
    """One design for each flag, all in one style, ready for export(). same: the same angle, folds and sky for all of them."""
    import unicodedata
    base = rp.to_dict() if isinstance(rp, params.RenderParams) else dict(rp or {})
    seed = seed or random.randrange(10 ** 6, 10 ** 7)
    out = []
    for i, code in enumerate(codes):
        name = unicodedata.normalize("NFKD", flags.info(code)[0]).encode("ascii", "ignore").decode()
        name = re.sub(r"[^a-z0-9]+", "-", re.sub(r"\(.*", "", name).lower()).strip("-")
        out.append({"category": "Flags of the world", "style": style, "seed": seed if same else seed + 7919 * (i + 1), "season": None, "mood": mood,
                    "params": dict(base, countries=code), "W": W, "H": H, "palette": "", "meta": {}, "keep": True, "sig": (0, [0] * 48),
                    "file_name": f"{name}-{code.lower()}-{style.replace('flag_', '')}"[:60]})
    return out


_NEEDS = ("category", "style", "seed", "season", "mood", "params", "W", "H", "sig", "set_n", "file_name", "meta_override")


def _save_part(c, n, total, folder, args):
    """Runs in a worker: write the files of one design to a folder of its own. Returns what export() needs to add them to the batch."""
    said = []
    got = export([c], progress=lambda msg="", **kw: said.append((msg, kw)), check_history=False, _part=(folder, n, total), **args)
    return dict(got, said=said)


def _move_in(src, dst):
    """Move the files of one design into the batch's folders."""
    import shutil
    import time as _t
    for d, _dirs, files in os.walk(src):
        to = os.path.normpath(os.path.join(dst, os.path.relpath(d, src)))
        os.makedirs(to, exist_ok=True)
        for f in files:
            a, b = os.path.join(d, f), os.path.join(to, f)
            if f in ("Fonts used.txt", "Credits.txt") and os.path.exists(b):          # a list all designs add to
                with open(a, encoding="utf-8") as fh:
                    new = fh.read().splitlines()
                with open(b, encoding="utf-8") as fh:
                    have = set(fh.read().splitlines())
                with open(b, "a", encoding="utf-8") as fh:
                    fh.writelines(ln + "\n" for ln in new if ln not in have)
                continue
            for k in range(6):
                try:
                    os.replace(a, b)
                    break
                except PermissionError:                             # a virus scanner is looking at it
                    if k == 5:
                        shutil.copyfile(a, b)
                    else:
                        _t.sleep(0.1 * (k + 1))
    shutil.rmtree(src, ignore_errors=True)


def _parts(cands, out, args, should_stop):
    """Have the app's drawing processes save the designs, several at a time. Yields (n, what _save_part gave) in order; None in place of
    that when it didn't work: the caller makes that design itself. Nothing at all when there are no such processes."""
    from . import prefetch
    most = prefetch.at_once()
    if not most or len(cands) < 2:
        return
    waiting, nxt = {}, 0
    for i in range(len(cands)):
        while nxt < len(cands) and len(waiting) < most and not should_stop():
            c = {k: cands[nxt][k] for k in _NEEDS if k in cands[nxt]}
            try:
                waiting[nxt] = prefetch.side_job(_save_part, c, nxt, len(cands), os.path.join(out, ".parts", str(nxt)), args)
            except Exception:                                       # the processes are gone
                waiting[nxt] = None
            nxt += 1
        if i not in waiting:                                        # stopped: the ones that were begun are in
            return
        f = waiting.pop(i)
        try:
            yield i, f.result() if f is not None else None
        except Exception:
            yield i, None


def export(cands, fmt="eps", out_root="output", embed_xmp=True, progress=None, should_stop=lambda: False,
           check_history=True, sites=("adobe",), split_icons=False, swatches=False, formats=None, _part=None):
    """Write the kept candidates for the chosen sites, plus previews and a report. Every design is saved once: one EPS,
    one JPG (and a ZIP of both where a site wants that) in shared folders that all sites upload from: sites/EPS,
    sites/JPG, sites/ZIP and each site's spreadsheet in sites/CSV.

    fmt: the format for Adobe Stock (eps or svg). Every other site gets what it requires (EPS, with a JPG
    preview or a ZIP where the site asks for one; trimmed to the artboard for Vecteezy).
    formats: extra files for your own use or other shops, saved under "files/":
      {"png": [1000, 2000, "full"], "jpg": [2000], "svg": True, "pdf": True, "eps": True}
    and export options (all optional):
      "png_custom": "1500, 3000"   extra PNG sizes in px
      "jpg_q": 92                  JPG quality for extra JPGs and previews
      "naming": "code" | "title" | "prefix", "prefix": "myshop"   file names
      "folders": "batch" | "day" | "category"   where each batch folder goes
      "pack": True                 also one ZIP to hand over to customers (see handover.py)
      "zip_sites": True            also zip the files, one ZIP for all sites that take the same ones
      "kw_max": 49                 keywords per design (fewer = only the strongest)
      "titles": "long" | "short"   long SEO titles or the short version
      "editable": True             also an SVG with real, editable text (for templates)"""
    from . import sites as S_
    cands = [c for c in cands if c.get("keep", True)]
    log = progress or (lambda *a, **k: None)
    sites = [s for s in S_.SITE_ORDER if s in (sites or ["adobe"])] or ["adobe"]
    if not cands:
        log("Nothing to export.")
        return None, []
    category = cands[0]["category"]
    kind, mod = CATEGORIES[category]
    mixed = len({c["category"] for c in cands}) > 1     # Simple mode can keep designs from several categories
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    seasons_used = {c.get("season") for c in cands}
    tag = "mixed" if mixed else (f"{kind}_{cands[0]['season']}" if len(seasons_used) == 1 and cands[0].get("season")
                                 else (f"{kind}_holidays" if any(seasons_used) else kind))
    fm = formats or {}
    from . import handover, neat
    if fm.get("pack"):
        fm = handover.wanted(fm)
    ready = neat.asked(fm)
    root = out_root
    if fm.get("folders") == "day":
        root = os.path.join(out_root, datetime.date.today().isoformat())
    elif fm.get("folders") == "category":
        root = os.path.join(out_root, re.sub(r"[^A-Za-z0-9 _-]", "", "Mixed" if mixed else category).strip().replace(" ", "_") or "batch")
    if not _part:
        os.makedirs(root, exist_ok=True)
    out_root_files = root
    out = os.path.join(root, f"{tag}_{stamp}")
    k = 2
    while os.path.exists(out):
        out = os.path.join(out_root_files, f"{tag}_{stamp}_{k}")
        k += 1
    if _part:                       # one design of a batch (see _save_part)
        out = _part[0]
    pv_dir = os.path.join(out, "previews")
    os.makedirs(pv_dir, exist_ok=True)
    pack = os.path.join(out, "sites")
    csv_dir = os.path.join(pack, "CSV")
    need = {k for s in sites for k in S_.kinds(s, fmt)}
    for k_ in need | {"CSV"}:
        os.makedirs(os.path.join(pack, k_), exist_ok=True)
    trim_all = any(S_.SITES[s]["trim"] for s in sites)                # one site wants it cut to the artboard: then all get that file
    plain_names = any(S_.SITES[s].get("safe_names") for s in sites)    # and names every site accepts
    history = load_history(out_root) if check_history else []
    records = []
    extras_dir = os.path.join(out, "extras")

    files_dir = os.path.join(out, "files")
    jpg_q = max(60, min(100, int(fm.get("jpg_q") or 92)))
    png_sizes = list(fm.get("png") or [])
    for tok in re.split(r"[ ,;]+", str(fm.get("png_custom") or "")):
        if tok.isdigit() and 200 <= int(tok) <= 8000 and int(tok) not in png_sizes:
            png_sizes.append(int(tok))
    kw_max = int(fm.get("kw_max") or 0)
    used_names = set()

    def base_name(info, meta, c, n):
        """File name stem: the short code, a slug of the title, or your prefix and a number."""
        code = os.path.splitext(S_.short_name(info, c["seed"], "x"))[0]
        how = fm.get("naming", "code")
        if c.get("file_name"):
            stem = c["file_name"]
        elif how == "title":
            slug = re.sub(r"[^a-z0-9]+", "-", (meta.get("adobe_title") or meta["title"]).lower()).strip("-")[:60].rstrip("-")
            stem = f"{slug}-{str(c['seed'])[-5:]}"
        elif how == "prefix":
            pre = re.sub(r"[^A-Za-z0-9_-]+", "-", (fm.get("prefix") or "design").strip()).strip("-") or "design"
            stem = f"{pre}-{n:03d}"
        else:
            stem = code
        cand, k = stem, 2
        while cand in used_names:
            cand = f"{stem}-{k}"
            k += 1
        used_names.add(cand)
        return cand

    def write_files(doc, meta, base):
        """Extra formats chosen in Sites & output (PNG/JPG sizes, SVG, PDF, EPS) for other shops or your own use."""
        def sub(name):
            d = os.path.join(files_dir, name)
            os.makedirs(d, exist_ok=True)
            return d
        if fm.get("editable"):
            from .export import to_svg_editable
            ed = to_svg_editable(doc, meta)
            if ed:
                folder = sub("SVG editable text")
                with open(os.path.join(folder, base + ".svg"), "w", encoding="utf-8") as fh:
                    fh.write(ed)
                fams = sorted({F.font(t["font"]).FAMILY for t in getattr(doc, "texts", []) if t.get("font")})
                if fams:
                    note = os.path.join(folder, "Fonts used.txt")
                    have = set(open(note, encoding="utf-8").read().splitlines()) if os.path.exists(note) else set()
                    lines = [f"{fam}  -  free for commercial use: https://fonts.google.com/specimen/{fam.replace(' ', '+')}"
                             for fam in fams]
                    with open(note, "a", encoding="utf-8") as fh:
                        if not have:
                            fh.write("Install these free fonts so the editable text shows in the right typeface:\n")
                        for ln in lines:
                            if ln not in have:
                                fh.write(ln + "\n")
        if not (png_sizes or any(fm.get(k) for k in ("jpg", "svg", "pdf", "eps"))):
            return
        from .export import to_pdf, to_png
        for size in png_sizes:
            px = min(6000, max(doc.width, doc.height)) if size == "full" else int(size)
            to_png(doc, px, os.path.join(sub("PNG full size" if size == "full" else f"PNG {px}px"), base + ".png"))
        for size in fm.get("jpg") or []:
            px = min(6000, max(doc.width, doc.height)) if size == "full" else int(size)
            img = render(doc, px, supersample=EXPORT_SS)
            from .bands import save_jpg
            save_jpg(img, os.path.join(sub("JPG full size" if size == "full" else f"JPG {px}px"), base + ".jpg"), jpg_q)
        if fm.get("svg"):
            with open(os.path.join(sub("SVG"), base + ".svg"), "w", encoding="utf-8") as f:
                f.write(to_svg(ready(doc), meta))
        if fm.get("pdf"):
            with open(os.path.join(sub("PDF"), base + ".pdf"), "wb") as f:
                f.write(to_pdf(ready(doc), meta))
        if fm.get("eps"):
            with open(os.path.join(sub("EPS"), base + ".eps"), "w", encoding="utf-8", newline="\n") as f:
                f.write(to_eps(ready(doc), meta, embed_xmp))

    def write_own(doc, info, meta, base):
        """A design based on somebody else's work: its files go to 'files', with the credit beside them, and not to the stock sites."""
        from .brickfree import credit
        from .export import to_png
        for name in ("SVG", "EPS", "PNG 3000px"):
            os.makedirs(os.path.join(files_dir, name), exist_ok=True)
        with open(os.path.join(files_dir, "SVG", base + ".svg"), "w", encoding="utf-8") as f:
            f.write(to_svg(ready(doc), meta))
        with open(os.path.join(files_dir, "EPS", base + ".eps"), "w", encoding="utf-8", newline="\n") as f:
            f.write(to_eps(ready(doc), meta, embed_xmp))
        to_png(doc, 3000, os.path.join(files_dir, "PNG 3000px", base + ".png"))
        note = os.path.join(files_dir, "Credits.txt")
        new = not os.path.exists(note)
        with open(note, "a", encoding="utf-8") as f:
            if new:
                f.write("Put the credit of a design where you sell or show it (CC BY asks for that, CC0 does not). Don't send these to Adobe Stock.\n")
            f.write(f"{base}  -  {credit(info['by'])}\n")

    def write_design(doc, info, meta, base, c, rp, eps_for, sig):
        from .bands import save_jpg
        prev = render(doc, 1600)
        save_jpg(prev, os.path.join(pv_dir, base + ".jpg"), jpg_q)
        rec = {"base": base, "seed": c["seed"], "style": c["style"], "season": c["season"], "palette": info.get("palette", ""),
               "category": c["category"], "mood": c["mood"], "params": rp.to_dict(), "W": doc.width, "H": doc.height,
               "megapixels": round(doc.megapixels, 1), "shapes": doc.shape_count(), "single_icon": bool(info.get("single")),
               "title": meta["title"], "adobe_title": meta.get("adobe_title") or "", "description": meta["description"], "keywords": meta["keywords"],
               "adobe_category": info.get("adobe_category") or (S_.ADOBE_TECH_CATEGORY if info.get("tech") else S_.ADOBE_CATEGORY.get(info.get("kind"), 8)),
               "ss_categories": S_.ss_categories(info), "dt_categories": S_.dt_categories(info), "files": {}, "problems": {}, "picked": None,
               "sig": [str(sig[0]), sig[1]]}
        if info.get("by"):                                         # no files for the sites: the spreadsheets and the Upload tab pass it by
            write_own(doc, info, meta, base)
            rec["by"] = info["by"]
            records.append(rec)
            return rec, prev
        sbase = S_.site_stem("pond5", base) if plain_names else base
        at = lambda folder, ext: os.path.join(pack, folder, f"{sbase}.{ext}")
        d_eps = doc
        if "SVG" in need:
            with open(at("SVG", "svg"), "w", encoding="utf-8", newline="\n") as f:
                f.write(to_svg(ready(doc), meta))
        with tempfile.TemporaryDirectory() as tmp:
            eps = jpg = None
            if need & {"EPS", "ZIP"}:
                d_eps, data = eps_for(trim_all)
                eps = at("EPS", "eps") if "EPS" in need else os.path.join(tmp, sbase + ".eps")
                with open(eps, "w", encoding="utf-8", newline="\n") as f:
                    f.write(data)
            side = S_.shared_side(sites, doc.width, doc.height)
            if side:
                jpg = at("JPG", "jpg") if "JPG" in need else os.path.join(tmp, sbase + ".jpg")
                S_.jpeg_with_xmp(render(doc, side, supersample=EXPORT_SS), jpg, meta)
            if "ZIP" in need:
                S_.zip_pair(at("ZIP", "zip"), eps, jpg)
            checks = {s: compliance.check_site(s, doc if s == "adobe" and "SVG" in need else d_eps, info, meta,
                                               at("SVG", "svg") if s == "adobe" and "SVG" in need else eps) for s in sites}
        for site in sites:
            rule = S_.SITES[site]
            ks = S_.kinds(site, fmt)
            sent = f"{sbase}.zip" if rule["zip"] else f"{sbase}.jpg" if rule.get("jpg_main") else f"{sbase}.{ks[0].lower()}"
            probs = list(checks[site])
            if rule["zip"] and os.path.getsize(at("ZIP", "zip")) > rule["max_mb"] * 1024 * 1024:
                probs.append(f"ZIP is over {rule['max_mb']} MB")
            rec["files"][site] = sent
            notes = [p[6:] for p in probs if p.startswith("note: ")]
            probs = [p for p in probs if not p.startswith("note: ")]
            if probs:
                rec["problems"][site] = probs
            if notes:
                rec.setdefault("notes", {})[site] = notes
        records.append(rec)
        return rec, prev

    used_titles = set()
    sent_styles = []
    first, total = (_part[1], _part[2]) if _part else (0, len(cands))
    done = _parts(cands, out, dict(fmt=fmt, out_root=out_root, embed_xmp=embed_xmp, sites=sites, split_icons=split_icons, swatches=swatches,
                                   formats=formats), should_stop) if not _part else iter(())
    for i, c in enumerate(cands, first):
        part = next(done, None)
        if part is None and should_stop():
            log("Stopped by user.")
            break
        if part and part[1]:                                        # a worker made it
            got = part[1]
            if not (used_titles & got["titles"] or used_names & got["names"]):
                _move_in(os.path.join(out, ".parts", str(i)), out)
                used_titles |= got["titles"]
                used_names |= got["names"]
                records += got["records"]
                history += got["history"]
                sent_styles += got["styles"]
                for msg, kw in got["said"]:
                    log(msg, **kw)
                continue
        try:
            rp = params.RenderParams.from_dict(c.get("params") or {})
            mod = CATEGORIES[c["category"]][1]
            once = {} if trim_all and need & {"EPS", "ZIP"} else None     # some sites want it cut to its page: that is done on a copy, not by drawing it all again
            kept = ONCE.set(once)
            try:
                doc, info, meta = build(mod, c, rp)
            finally:
                ONCE.reset(kept)
            for k in range(1, 9):              # no two designs in a batch get the same title
                if meta["title"] not in used_titles:
                    break
                meta = metadata.build(info, random.Random(c["seed"] * 31 + k))
            if meta["title"] in used_titles:   # titles a design writes itself don't vary: name its colors
                from .palettes import color_names as _cn
                names = [n.title() for n in _cn(info.get("colors", []) + [info.get("bg") or ""], 3) if n]
                extra = " and ".join(dict.fromkeys(names)) if names else f"Variation {len(used_titles) + 1}"
                head, _, tail = meta["title"].partition(", ")
                meta = dict(meta, title=metadata.title_case(f"{head} in {extra}, {tail}" if tail else f"{head} in {extra}"))
            used_titles.add(meta["title"])
            if c.get("meta_override"):        # edited in the metadata editor
                ov = {k: v for k, v in c["meta_override"].items() if v}
                if "title" in ov and ov["title"] != meta.get("title") and "adobe_title" not in ov:
                    meta = dict(meta, adobe_title="")      # an edited title becomes the Adobe title too
                meta = dict(meta, **ov)
            if fm.get("titles") == "short" and meta.get("adobe_title"):
                meta = dict(meta, title=meta["adobe_title"])
            if kw_max and len(meta.get("keywords", [])) > kw_max:
                meta = dict(meta, keywords=meta["keywords"][:kw_max])
            base = base_name(info, meta, c, i + 1)
            eps_cache = {}

            def eps_for(trim, doc=doc, meta=meta, c=c, rp=rp, cache=eps_cache, once=once):
                if trim not in cache:
                    d = doc
                    if trim:
                        rp2 = params.RenderParams.from_dict(rp.to_dict())
                        rp2.trim = True
                        kept = ONCE.set(once)
                        try:
                            d, _, _ = build(mod, c, rp2)
                        finally:
                            ONCE.reset(kept)
                            (once or {}).clear()
                    cache[trim] = (d, to_eps(ready(d), meta, embed_xmp))
                return cache[trim]
            rec, prev = write_design(doc, info, meta, base, c, rp, eps_for, c["sig"])
            write_files(doc, meta, base)
            history.append(c["sig"])
            sent_styles.append((c["category"], c["style"]))
            made = 1
            if split_icons and (info.get("kind") == "icons" or hasattr(mod, "singles")):
                from .icons import single_icons
                token = params.use(rp)
                try:
                    singles = single_icons(info) if info.get("kind") == "icons" else mod.singles(info)
                finally:
                    params.reset(token)
                for k, (sdoc, sinfo) in enumerate(singles):
                    finish(sdoc, sinfo, rp)
                    sinfo["palette"] = info.get("palette", "")
                    smeta = metadata.build(sinfo, random.Random(c["seed"] + k))
                    if fm.get("titles") == "short" and smeta.get("adobe_title"):
                        smeta = dict(smeta, title=smeta["adobe_title"])
                    if kw_max and len(smeta.get("keywords", [])) > kw_max:
                        smeta = dict(smeta, keywords=smeta["keywords"][:kw_max])
                    sdata = {}

                    def s_eps(trim, d=sdoc, m=smeta, cache=sdata):
                        if "e" not in cache:
                            cache["e"] = (d, to_eps(ready(d), m, embed_xmp))
                        return cache["e"]
                    simg = render(sdoc, 240)
                    write_design(sdoc, sinfo, smeta, f"{base}-{k + 1}", c, rp, s_eps,
                                 (compliance.dhash(simg), compliance.color_sig(simg)))
                    write_files(sdoc, smeta, f"{base}-{k + 1}")
                    made += 1
            if swatches and info.get("kind") == "pattern":
                os.makedirs(extras_dir, exist_ok=True)
                rp1 = params.RenderParams.from_dict(rp.to_dict())
                rp1.repeats = 1
                tdoc, tinfo, tmeta = make_one(mod, c["style"], c["seed"], min(c["W"], c["H"]), min(c["W"], c["H"]), c["mood"], c["season"], rp1)
                with open(os.path.join(extras_dir, base + "-tile.svg"), "w", encoding="utf-8") as f:
                    f.write(to_svg(ready(tdoc), tmeta))
                with open(os.path.join(extras_dir, base + "-tile.eps"), "w", encoding="utf-8", newline="\n") as f:
                    f.write(to_eps(ready(tdoc), tmeta, embed_xmp))
                render(tdoc, 1200).save(os.path.join(extras_dir, base + "-tile.jpg"), quality=90)
            status = "OK, in 'files' with its credit, not for the stock sites" if rec.get("by") else ("OK" + (" (notes: " + "; ".join(f"{S_.SITES[s]['short']}: {', '.join(n)}" for s, n in rec.get("notes", {}).items()) + ")"
                              if rec.get("notes") else "")) if not rec["problems"] else "CHECK: " + "; ".join(f"{S_.SITES[s]['short']}: {', '.join(p)}" for s, p in rec["problems"].items())
            log(f"[{i + 1}/{total}] {base}  ({rec['shapes']} shapes{f', +{made - 1} single icons' if made > 1 else ''})  {status}",
                preview=prev, meta=meta, done=i + 1, total=total)
        except Exception as e:           # skip a design whose files can't be made; the rest of the batch goes on
            _design_failed(c.get('category'), c.get('style'), c.get('seed'), c.get('W'), c.get('H'), e, log)
            continue
    if _part:
        return {"titles": used_titles, "names": used_names, "records": records, "history": history, "styles": sent_styles}
    if os.path.isdir(os.path.join(out, ".parts")):
        import shutil
        shutil.rmtree(os.path.join(out, ".parts"), ignore_errors=True)
    made_at = datetime.datetime.now()
    for site in sites:
        fname, head, rows = S_.csv_for(site, records)
        S_.write_csv(os.path.join(csv_dir, S_.stamped(csv_dir, fname, made_at)), head, rows)
    if fm.get("zip_sites"):
        import zipfile
        for folders, who in S_.same_files(sites, fmt):
            zp = os.path.join(pack, " + ".join(S_.SITES[s]["label"].replace(" / ", " ") for s in who)[:120] + ".zip")
            with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
                for k_ in folders:
                    for fn in sorted(os.listdir(os.path.join(pack, k_))):
                        z.write(os.path.join(pack, k_, fn), f"{k_}/{fn}" if len(folders) > 1 else fn)
    if fm.get("pack"):
        try:
            if handover.make(out, records):
                log("Customer pack.zip is ready in the batch folder.")
        except OSError as e:
            log(f"The customer pack could not be written: {e}")
    with open(os.path.join(out, "metadata.json"), "w", encoding="utf-8") as f:
        from .version import __version__
        json.dump({"app": __version__, "sites": sites, "format": fmt, "records": records}, f, indent=2)
    bad = [r for r in records if r["problems"]]
    with open(os.path.join(out, "report.txt"), "w", encoding="utf-8") as f:
        W, H = cands[0]["W"], cands[0]["H"]
        sizes = {(c["W"], c["H"]) for c in cands}
        size_txt = f"{W} x {H} px ({W * H / 1e6:.1f} MP)" if len(sizes) == 1 else f"{len(sizes)} different sizes"
        f.write(f"Vector Studio report  {stamp}\n")
        f.write(f"Category: {'mixed' if mixed else category}   Season: {cands[0]['season'] or 'none'}   Size: {size_txt}\n")
        f.write(f"Sites: {', '.join(S_.SITES[s]['label'] for s in sites)}   Designs: {len(records)}   Needing attention: {len(bad)}\n\n")
        f.write("Every design is saved once in 'sites' and shared by all the sites (the Upload tab sends each site its own part):\n")
        for folders, who in S_.same_files(sites, fmt):
            f.write(f"  - {' + '.join(folders)}: {', '.join(S_.SITES[s]['label'] for s in who)}\n")
        f.write("The spreadsheets are in 'CSV'. After uploading:\n")
        for s in sites:
            f.write(f"  - {S_.SITES[s]['label']}: {S_.SITES[s]['after']}\n")
        if swatches and kind == "pattern":
            f.write("\n'extras' holds a single repeat tile of each pattern (SVG, EPS, JPG) for marketplaces like Etsy or\n"
                    "Creative Market or your own swatch library. Don't upload them to the stock sites: they're the same design.\n")
        f.write("\nThese designs are drawn procedurally by this app, not by a generative AI model.\n\n")
        for r in records:
            f.write(f"{r['base']}\n  {r['title']}\n  {len(r['keywords'])} keywords   {r['megapixels']} MP   ")
            f.write("OK\n" if not r["problems"] else "; ".join(f"{S_.SITES[s]['label']}: {', '.join(p)}" for s, p in r["problems"].items()) + "\n")
    if check_history:
        save_history(out_root, history)
    note_styles(out_root, sent_styles)       # for the style limit: styles sent a lot lately are held back next time
    log(f"Done: {len(records)} designs for {len(sites)} site(s) in {out}  ({len(bad)} need attention)",
        done=len(records), total=len(cands), folder=out)
    return out, records


def run(category, styles, count, W, H, mood="random", fmt="eps", out_root="output", embed_xmp=True,
        seed=None, progress=None, should_stop=lambda: False, check_history=True, season=None, spread=True,
        sites=("adobe",), rp=None, split_icons=False, swatches=False, formats=None, mix=False, rand_size=False):
    """Plan + export in one go (no review step)."""
    cands = plan(category, styles, count, W, H, mood, season, seed, spread, check_history, out_root, progress,
                 should_stop, rp=rp, mix=mix, rand_size=rand_size)
    return export(cands, fmt, out_root, embed_xmp, progress, should_stop, check_history, sites, split_icons, swatches, formats)


def _write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Filename", "Title", "Keywords", "Category", "Releases"])
        w.writerows(rows)


def pick_today(batch_folder, k=20, progress=None):
    """Copy a varied, not-yet-picked subset of an exported batch into upload_today_<date>/<site>/ with each
    site's own spreadsheet. Picks round-robin across styles and palettes, favouring designs that look least
    alike; picked designs are remembered so the next pick takes different ones."""
    from . import sites as S_
    log = progress or (lambda *a, **kw: None)
    meta_path = os.path.join(batch_folder, "metadata.json")
    with open(meta_path, encoding="utf-8") as f:
        data = json.load(f)
    records = data["records"] if isinstance(data, dict) else data
    sites = data.get("sites", ["adobe"]) if isinstance(data, dict) else ["adobe"]
    pool = [r for r in records if not r.get("picked") and not r.get("problems") and not r.get("by")]
    if not pool:
        log("Every design in this batch has already been picked (or needs attention).")
        return None, []

    def sig(r):
        return (int(r["sig"][0]), r["sig"][1]) if r.get("sig") else (0, [0] * 48)

    def dist(a, b):
        (ha, ca), (hb, cb) = sig(a), sig(b)
        cd = (sum((x - y) ** 2 for x, y in zip(ca, cb)) / max(1, len(ca))) ** 0.5
        return bin(ha ^ hb).count("1") + cd / 4

    chosen = []
    rng = random.Random()
    while pool and len(chosen) < k:
        used_styles = {r["style"] for r in chosen}
        used_pals = {r["palette"] for r in chosen}

        def score(r):
            fresh = (r["style"] not in used_styles) * 100 + (r["palette"] not in used_pals) * 40
            return fresh + min((dist(r, c) for c in chosen), default=50) + rng.random()
        best = max(pool, key=score)
        chosen.append(best)
        pool.remove(best)
    today = datetime.date.today().strftime("%Y%m%d")
    dest = os.path.join(batch_folder, f"upload_today_{today}")
    n = 2
    while os.path.exists(dest):
        dest = os.path.join(batch_folder, f"upload_today_{today}_{n}")
        n += 1
    from . import uploader
    csvs = os.path.join(dest, "CSV")
    os.makedirs(csvs, exist_ok=True)
    for site in sites:
        for r in chosen:
            for src in uploader.design_files(batch_folder, site, r):       # shared files are copied once
                folder = "ZIP" if src.lower().endswith(".zip") else "SVG" if src.lower().endswith(".svg") else "EPS" if src.lower().endswith(".eps") else "JPG"
                os.makedirs(os.path.join(dest, folder), exist_ok=True)
                to = os.path.join(dest, folder, os.path.basename(src))
                if not os.path.exists(to):
                    shutil.copy2(src, to)
        fname, head, rows = S_.csv_for(site, chosen)
        S_.write_csv(os.path.join(csvs, S_.stamped(csvs, fname)), head, rows)
    for r in chosen:
        r["picked"] = today
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    left = sum(1 for r in records if not r.get("picked") and not r.get("problems"))
    log(f"Picked {len(chosen)} varied designs into {dest} for {len(sites)} site(s) "
        f"({len(set(r['style'] for r in chosen))} styles, {len(set(r['palette'] for r in chosen))} palettes). "
        f"{left} left for later days.", folder=dest)
    return dest, chosen


# One-click holiday packs: a holiday and the categories that suit it (weights share out the batch)
HOLIDAY_PACKS = {
    "valentine": ("Valentine's Day", "Feb 14 - upload by mid January",
                  {"Cards & invitations": 4, "Borders & design elements": 2, "Seamless patterns": 3, "Abstract backgrounds": 2, "Sale banners & tags": 2,
                   "Retro & love": 2, "Badges, frames, dividers": 1}),
    "lunar_new_year": ("Lunar New Year (Year of the Goat)", "Feb 6 - upload now",
                       {"Cards & invitations": 4, "Borders & design elements": 2, "Seamless patterns": 2, "Abstract backgrounds": 2, "Sale banners & tags": 2,
                        "Badges, frames, dividers": 1, "World cultures": 1}),
    "st_patricks": ("St Patrick's Day", "Mar 17 - upload by mid February",
                    {"Cards & invitations": 3, "Borders & design elements": 2, "Seamless patterns": 3, "Abstract backgrounds": 2, "Sale banners & tags": 2,
                     "Badges, frames, dividers": 1}),
    "easter": ("Easter and spring", "Easter is Mar 28 - upload by late February",
               {"Cards & invitations": 3, "Borders & design elements": 2, "Seamless patterns": 3, "Abstract backgrounds": 2, "Sale banners & tags": 2,
                "Collections & stickers": 2, "Botanical": 1, "Kids worksheets": 1}),
    "mothers_day": ("Mother's Day", "May 9 - upload by early April",
                    {"Cards & invitations": 4, "Borders & design elements": 2, "Seamless patterns": 2, "Abstract backgrounds": 2, "Sale banners & tags": 2,
                     "Botanical": 1, "Badges, frames, dividers": 1}),
    "graduation": ("Graduation", "May and June - upload by April",
                   {"Cards & invitations": 3, "Borders & design elements": 2, "Emblems & certificates": 3, "Badges, frames, dividers": 2, "Abstract backgrounds": 1,
                    "Seamless patterns": 1, "Sale banners & tags": 1}),
}


def allocate(count, cats=None, seed=None):
    """How many designs each category gets. cats is a list (even mix) or {category: weight}; weights are shared out
    exactly (largest remainder), so 40% finance in a batch of 10 is 4 finance designs. Unknown or zero-weight
    categories are left out."""
    if isinstance(cats, dict):
        w = {c: float(v) for c, v in cats.items() if c in CATEGORIES and v and float(v) > 0}
    else:
        w = {c: 1.0 for c in (cats or CATEGORIES) if c in CATEGORIES}
    if not w:
        w = {c: 1.0 for c in CATEGORIES}
    r = random.Random(seed)
    tot = sum(w.values())
    exact = {c: count * v / tot for c, v in w.items()}
    out = {c: int(x) for c, x in exact.items()}
    left = count - sum(out.values())
    order = sorted(w, key=lambda c: (-(exact[c] - out[c]), r.random()))
    for c in order[:left]:
        out[c] += 1
    return {c: k for c, k in out.items() if k}


def mix_summary(cats, top=4):
    """'Finance & business 40%, Cards & invitations 20%, 6 more 40%' for a weight dict; '' for an even mix."""
    if not isinstance(cats, dict):
        return ""
    w = {c: float(v) for c, v in cats.items() if c in CATEGORIES and v and float(v) > 0}
    if not w or (len(w) == len(CATEGORIES) and len(set(w.values())) == 1):
        return ""
    tot = sum(w.values())
    items = sorted(w.items(), key=lambda kv: -kv[1])
    parts = [f"{c} {round(100 * v / tot)}%" for c, v in items[:top]]
    if len(items) > top:
        parts.append(f"{len(items) - top} more {round(100 * sum(v for _, v in items[top:]) / tot)}%")
    return ", ".join(parts)


# Icons rest for now: nothing that picks by itself takes them, and Dreamstime gets none. Whoever asks for them by name still gets them.
ICONS = {("Icon sets", None), ("3D icons & shapes", "icons_3d"), ("Isometric", "icon_set"), ("Sports & fitness", "equipment_icons"), ("Fantasy football", "ff_icons"),
         ("Casino & games", "casino_icons"), ("Family & baby", "fathers_day_icons"), ("Family & baby", "baby_icons"), ("Hobbies & lifestyle", "western_set")}


def icons_rest():
    """Are icons on hold? (Said through the environment: the processes that draw see it too.)"""
    return os.environ.get("VS_ICONS") != "1"


def is_icon(cat, style=None):
    return (cat, None) in ICONS or (cat, style) in ICONS


PC_ONLY = {"bling_pour", "head_drank"}      # liquid that is worked out with OpenCV: not on the phone page, which has none
ASKED_ONLY = {"brick_free"}      # work based on other people's models: only when picked by name, never by chance


def awake(cats, season=None):
    """{category: its styles} without the icons - unless nothing else was asked for."""
    full = {c: eligible_styles(c, season) for c in cats if c in CATEGORIES}
    if not icons_rest():
        return full
    out = {c: [s for s in L if not is_icon(c, s)] for c, L in full.items()}
    return {c: L for c, L in out.items() if L} or full


def eligible_styles(cat, season=None):
    """The styles of a category that suit a batch: holiday-only styles only for their holiday, 'festive' only with one."""
    mod = CATEGORIES[cat][1]
    sts = [st for st in mod.STYLES if st in mod.GENERATORS and st not in ASKED_ONLY and (st != "festive" or season)]
    tied = getattr(mod, "SEASON_STYLES", {})
    if tied and season and season not in ("random", "some"):
        sts = [st for st in sts if st not in tied or season in tied[st]] or sts
    return sts


# Batch options for mixed batches (set by the app from its More options box):
#   fresh: styles made least so far (in the output folder) come up more; skip_down: styles rated down are left out;
#   max_style: no style more than this many times in one batch (0 = no limit)
PICK = {"fresh": False, "skip_down": False, "max_style": 0}


def style_counts(out_root):
    """{(category, style): designs made} from the batches in the output folder."""
    n = {}
    try:
        from . import uploader
        for b in uploader.find_batches(out_root):
            for r in uploader.batch_records(b):
                if r.get("category") and r.get("style"):
                    k = (r["category"], r["style"])
                    n[k] = n.get(k, 0) + 1
    except Exception:
        pass
    return n


def pick_weights(out_root, opts=None):
    """{(category, style): factor} for random_picks: ratings, then the batch options (a factor of 0 leaves a style out)."""
    opts = {**PICK, **(opts or {})}
    try:
        from . import ratings
        w = dict(ratings.style_weights())
    except Exception:
        w = {}
    if opts.get("skip_down"):
        w = {k: (0.0 if v < 0.6 else v) for k, v in w.items()}
    if opts.get("fresh"):
        made = style_counts(out_root)
        for k, n in made.items():
            if w.get(k, 1.0) > 0:
                w[k] = w.get(k, 1.0) / (1.0 + n) ** 0.6
    return w


SELDOM = {"bling_chain": 0.2, "bling_medal": 0.2, "bling_tags": 0.2}          # styles that come up less often where nobody has asked for them (all others: 1)


def random_picks(count, cats=None, season=None, seed=None, weights=None, avoid=(), max_style=None):
    """[(category, style)] for "Anything": every style in the app is equally likely (so a category with 60 styles
    comes up 20 times as often as one with 3), no style twice until every style has had a turn. cats: a list of
    categories to draw from, or {category: weight} for the user's own category mix (the category is drawn by weight,
    then a style in it evenly). weights: {(cat, style): factor} from ratings. avoid: recent picks to skip if possible."""
    r = random.Random(seed)
    weights = {**{("Bling lettering", st): v for st, v in SELDOM.items()}, **(weights or {})}
    avoid = set(avoid)
    cap = PICK.get("max_style", 0) if max_style is None else max_style
    if isinstance(cats, dict):
        w = {c: float(v) for c, v in cats.items() if c in CATEGORIES and v and float(v) > 0}
        if w:
            out, used, n_of = [], set(), {}
            of = awake(w, season)
            w = {c: v for c, v in w.items() if c in of}
            cs = [c for c in w if any(weights.get((c, x), 1.0) > 0 for x in of[c])] or list(w)
            for _ in range(count):
                pick = None
                for _try in range(24):
                    c = r.choices(cs, [w[x] for x in cs])[0]
                    sts = [x for x in of[c] if weights.get((c, x), 1.0) > 0] or of[c]
                    st = r.choices(sts, [max(1e-6, weights.get((c, x), 1.0)) for x in sts])[0]
                    if cap and n_of.get((c, st), 0) >= cap:
                        continue
                    pick = (c, st)
                    if (c, st) not in used and (c, st) not in avoid:
                        break
                if pick is None:              # every style that could come up is at its cap
                    break
                used.add(pick)
                n_of[pick] = n_of.get(pick, 0) + 1
                out.append(pick)
            return out
    pool = [(c, st) for c, L in awake(cats or CATEGORIES, season).items() for st in L]
    pool = [p for p in pool if weights.get(p, 1.0) > 0] or pool          # styles rated down are left out (option)
    out = []
    rounds = 0
    while len(out) < count and pool and (not cap or rounds < cap):
        rounds += 1
        fresh = [p for p in pool if p not in avoid] if len(out) == 0 else pool
        fresh = fresh or pool
        # weighted sampling without replacement (Efraimidis-Spirakis keys): ratings tilt the odds, nothing repeats
        keyed = sorted(fresh, key=lambda p: -r.random() ** (1.0 / max(1e-6, weights.get(p, 1.0))))
        out += keyed[:count - len(out)]
    return out


def plan_mixed(count, mood="random", season=None, seed=None, check_history=True, out_root="output", progress=None,
               should_stop=lambda: False, rp=None, mix=False, cats=None, rand_size=False, words=()):
    """Candidates from random categories (each in its first size preset), for "Anything" batches.
    cats: a list of categories (even mix), {category: weight} for a weighted mix, or {(category, style): weight} from a search."""
    r = random.Random(seed)
    rw = pick_weights(out_root)
    by_cat = {}
    if isinstance(cats, dict) and cats and isinstance(next(iter(cats)), tuple):
        picks = r.choices(list(cats), [w * rw.get(k, 1.0) + 1e-6 for k, w in cats.items()], k=count)
    else:
        picks = random_picks(count, cats, season, r.randrange(10 ** 9), rw)
    for c, st in picks:
        by_cat.setdefault(c, []).append(st)
    seeds = {cat: r.randrange(10 ** 9) for cat in by_cat}

    def one(cat):
        if should_stop():
            return []
        W, H = SIZES[CATEGORIES[cat][0]][0][1:]
        sts = by_cat[cat]
        return plan(cat, list(dict.fromkeys(sts)), len(sts), W, H, mood, season, seeds[cat], True, check_history,
                    out_root, progress, should_stop, rp=rp, mix=mix, rand_size=rand_size, words=words)
    from . import prefetch
    k = prefetch.at_once()
    if k > 1 and len(by_cat) > 1:        # the categories don't depend on one another: the workers draw for several
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(k) as threads:
            made = list(threads.map(one, by_cat))
    else:
        made = [one(cat) for cat in by_cat]
    cands = [c for some in made for c in some]
    r.shuffle(cands)
    return cands


def run_mixed(count, mood="random", fmt="eps", out_root="output", embed_xmp=True, seed=None, progress=None,
              should_stop=lambda: False, check_history=True, season=None, sites=("adobe",), rp=None, split_icons=False,
              swatches=False, formats=None, mix=False, cats=None, rand_size=False, words=()):
    cands = plan_mixed(count, mood, season, seed, check_history, out_root, progress, should_stop, rp, mix, cats, rand_size, words)
    return export(cands, fmt, out_root, embed_xmp, progress, should_stop, check_history, sites, split_icons, swatches, formats)

