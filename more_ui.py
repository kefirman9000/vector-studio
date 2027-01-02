"""Extras of the Create page: favorite and hidden styles, undo, "More like this", and the small rows of options that only some
styles have (motion illusions, soft blobs)."""
import tkinter as tk
from tkinter import colorchooser, ttk

from PIL import Image, ImageTk

from vsg import params as params_
from vsg import anim, batch, blaze, blobfx, bling, gangglit, glitter, metalholo, bolts, brickfree, bricks, bricks2, bricks3, bricks4, bricks5, bricks6, bricks7, bricks9, bricks10, bricks11, bricks12, bricks13, bricks14, bricks15, bricks16, bricks17, clay, codec, elements_fx, flames, fractals, geoart52, geoart53, geoart67, geoart76, geoart98, geoart102, geoart103, geoart104, geoart107, geoart108, geoart109, geoart110, groups, holofoil, neon90, moneyrain, mosh, orbs, picks, press, radiant, radiant2, radiant3, ratings, riders, sway, trippy, underground, versions, volt

FAVORITES = "Favorites"
OWN_LOGO = ("metal_own", "metal_holo", "phantom_grind", "grind_haze", "grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes", "grind_lofi", "grind_lava", "grind_drip", "grind_slime", "grind_pour", "grind_fractal", "metal_volt", "metal_laser", "metal_blaze", "liquid_mind", "bling_diamond", "bling_glitter", "bling_tour", "bling_cover", "bling_chain", "bling_gold", "brick_drift", "brick_volt", "brick_fire", "brick_surge", "brick_orbit", "brick_isles", "brick_echo", "brick_burst", "brick_skyline", "brick_train", "brick_sea", "brick_rows", "brick_balloons", "brick_cake", "brick_bloom", "brick_parade", "brick_fireworks", "toy_plush", "toy_treats", "toy_domino", "toy_beads", "toy_pegs", "toy_balls", "toy_cubes", "bling_medal", "bling_duo", "bling_sign", "bling_tags", "bling_label", "bling_plate", "bling_lines", "bling_halves", "bling_giant", "bling_script", "bling_burn", "bling_bars", "bling_lens", "bling_initial", "bling_floor", "bling_pour")
ILLUSIONS = set(anim.TURNING) | {"orb_illusion", "orb_motion", "grind_marbles", "haze_marbles", "grind_mirrors"}
# option rows that only some styles have: (styles, [(setting, what it is called, {name: value})])
_ILLU = [("illu_speed", "Speed", {"Auto": "auto", "Slower": "slow", "Normal": "normal", "Faster": "fast"}),
         ("illu_way", "Direction", {"As designed": "auto", "The other way": "back"}),
         ("illu_colors", "Colors of the illusion", {"Auto": "auto", **{v[0]: k for k, v in geoart76.ASK.items()}})]
_turn = lambda names: {v: k for k, v in names.items()}
# the window of the metal logos: (what it is about, [(setting, what it is called, {name: value} or (lowest, highest))])
_LIQUID = ("grind_lava", "grind_drip", "grind_slime", "grind_pour")


class Ticks(dict):
    """Names to tick, any number of them; the setting holds the keys, "jpeg,pixel"."""


def _first(names):
    return 1.0 if isinstance(names, tuple) else "" if isinstance(names, Ticks) else next(iter(names))


_POOL = lambda fx, parts: [("fx_pool", "Use these (tick one or more)", Ticks({v: k for k, v in fx.items() if k not in ("none", "random", "mix")})),
                           ("fx_on", "The ticked ones go on", {"Chance decides": "auto", "The whole picture": "all", **parts, "Every part gets its own": "each"})]
_LIQ = [("lq_finish", "What it is like", _turn(geoart104.FINISHES)), ("lq_letters", "What the letters are like", _turn(geoart104.LETTERS)), ("lq_look", "Picture", _turn(geoart104.PICTURE)),
        ("lq_many", "How much", (0.2, 3.0)), ("lq_size", "How thick", (0.3, 3.0)), ("lq_speed", "How fast (video)", (0.25, 4.0)), ("lq_shine", "Shine", (0.0, 2.5)), ("lq_high", "Depth", (0.2, 2.5)), ("lq_shade", "Shadow", (0.0, 2.0)),
        ("lq_pool", "Pools at the edges", _turn(geoart104.POOLS)), ("lq_way", "It runs", _turn(geoart104.WAYS)), ("lq_drops", "Loose drops", _turn(geoart104.DROPS)), ("lq_orbit", "Blobs that go round it", _turn(geoart104.ORBITS)), ("lq_path", "Their way", _turn(geoart104.PATHS)), ("lq_ball", "Their size", (0.4, 2.5)), ("lq_soak", "Colors run together", _turn(geoart104.SOAK)), ("lq_back", "Behind it", _turn(geoart104.BACKS))]
# which styles have what of the liquid; what isn't named here all liquid letterings have
_LIQ_IN = {"lq_orbit": _LIQUID, "lq_path": _LIQUID, "lq_ball": _LIQUID, "lq_way": ("grind_drip", "grind_slime", "grind_pour"), "lq_drops": ("grind_slime",), "lq_many": ("grind_lava", "grind_drip", "grind_slime", "grind_pour", "grind_fractal"),
           "lq_size": ("grind_lava", "grind_drip", "grind_slime", "grind_pour", "grind_fractal", "grind_lofi"), "lq_speed": ("grind_lava", "grind_drip", "grind_slime", "grind_pour", "grind_fractal", "grind_lofi")}
KNOBS = [("scale", "Shape size", (0.35, 2.8)), ("density", "How many", (0.35, 2.8)), ("stroke", "Line thickness", (0.2, 3.5)), ("variation", "Randomness", (0.0, 2.5))]
_KNOB = {"scale": "s", "density": "d", "stroke": "l", "variation": "v"}
_FIRE = ("Fire", [("fire_top", "Fire", _turn(flames.KINDS)), ("fire_look", "Its look", _turn(flames.LOOKS)), ("fire_color", "Its color", _turn(flames.COLORS)), ("fire_many", "How high", _turn(flames.MANY))])
_BOLT = ("Lightning", [("bolt_top", "Lightning", _turn(bolts.KINDS)), ("bolt_look", "Its look", _turn(bolts.LOOKS)), ("bolt_color", "Its color", _turn(bolts.COLORS)), ("bolt_many", "How much", _turn(bolts.MANY)),
                       *((f"bolt_{k}", lab, bolts.DIALS[k]) for k, lab in (("size", "Thickness"), ("glow", "Glow"), ("jag", "Jaggedness"), ("twigs", "Branches"), ("speed", "Liveliness (video)")))])
_ZAP = ("Lightning", [("bolt_top", "Lightning", _turn({k: bolts.KINDS[k] for k in ("none", "auto", "storm", "strike")} | {"arcs": "Arcs along its edges", "burst": bolts.KINDS["burst"]})), *_BOLT[1][1:]])      # scenes and posters have no balls it could come from
_MOVE = ("How the logo moves (videos)", [("logo_far", "How far", (0.3, 1.5)), ("logo_speed", "How fast", (0.4, 2.5))])
_MOVED = _MOVE
_MELT = ("fx_mosh", "Glitch effects: how strong", (0.3, 2.5))
_MOSH = ("Datamoshing", [("fx_mosh_way", "How it melts", _turn(mosh.WAYS)), ("fx_mosh_when", "When (videos)", _turn(mosh.WHEN)), ("fx_mosh_rot", "Its colors", _turn(mosh.ROT)), ("fx_mosh_size", "Its blocks", _turn(mosh.SIZE))])
_CODEC = ("Real datamosh (videos only)", [("fx_codec", "Torn by a video codec", _turn(codec.PARTS)), ("fx_codec_way", "How it is pulled", _turn(codec.WAYS)), ("fx_codec_hits", "How often", _turn(codec.HITS)),
                                         ("fx_codec_show", "What shows through", _turn(codec.SHOW)), ("fx_codec_hard", "How hard", (0.4, 2.0))])
_BLING = ("💎 Bling it out (plain logos)", [("bling_on", "Set it with stones", _turn(bling.SET)), ("bl_stone", "Stones", _turn(bling.STONES)), ("bl_metal", "Metal", _turn(bling.METALS)), ("bl_lean", "Block", _turn(bling.LEANS)), ("bl_back", "Behind it", _turn(bling.BACKS)), ("bl_balls", "Hovering round it", _turn(orbs.KINDS)), ("bl_more", "And also", _turn(orbs.MORE)), ("bl_finish", "Hovering signs are", _turn(orbs.things.FINISH)), ("bl_skull", "Hovering skulls are", _turn(orbs.things._skulls.HUES)), ("bl_rain", "Falling round it", _turn(moneyrain.KINDS))])
METAL = (("Balls (any logo)", [("ride", "Logos without their own get them", _turn(riders.WHEN)), ("ball_kind", "Kind", _turn(geoart98.KINDS)), ("ball_move", "What they do", _turn(geoart98.MOVES)),
                                            ("eye_look", "Eyes", _turn(geoart98.LOOKS)), ("eye_sync", "Eyes together?", _turn(geoart98.SYNCS)), ("ball_many", "How many", {"Random": "auto", "Few": "few", "Some": "some", "Many": "many"})]),
         _BLING, ("Effects", _POOL(press.LOGO_FX, {"The logo": "logo", "The balls or liquid": "balls", "The background": "page"}) + [("fx_quality", "Low quality: saved at", (0.2, 8.0)), _MELT, ("fx_all", "Whole picture", {"Random (mostly as drawn)": "auto", **_turn(press.LOGO_FX), "A mix, every part its own": "mix"}), ("fx_logo", "Logo", _turn(press.LOGO_FX)), ("fx_balls", "Balls", _turn(press.BALL_FX)),
                      ("fx_page", "Background", _turn(press.LOGO_FX)), ("fx_grain", "Dots and pixels", {"Medium": "medium", "Fine": "fine", "Coarse": "coarse"})]),
         ("Liquid", _LIQ),
         _MOSH, _CODEC,
         _MOVE,
         _BOLT,
         _FIRE,
         ("Liquid blobs on top", [("lava_top", "Blobs over the logo", _turn(geoart110.TOPS)), ("lava_zoom", "Their size", _turn(geoart110.TOP_ZOOMS)), ("lava_colors", "Their colors", _turn(geoart110.COLORS))]),
         ("Size", [("logo_size", "Logo", (0.2, 1.6)), ("ball_scale", "Balls", (0.2, 3.5))]))
_TOP = ("Liquid blobs on top", [("lava_top", "Blobs over the design", _turn(geoart110.TOPS)), ("lava_zoom", "Their size", _turn(geoart110.TOP_ZOOMS)), ("lava_colors", "Their colors", _turn(geoart110.COLORS))])
_GRAIN = ("fx_grain", "Dots and pixels", {"Medium": "medium", "Fine": "fine", "Coarse": "coarse"})
_ALL = ("fx_all", "Whole picture", {**_turn(press.LOGO_FX), "A mix, every part its own": "mix"})
_LOW = ("fx_quality", "Low quality: saved at", (0.2, 8.0))
BRICK = (("Effects", _POOL(press.LOGO_FX, {"The letters": "logo", "The balls": "balls", "The background": "page"}) + [_LOW, _MELT, ("fx_all", "Whole picture", {**_turn(press.LOGO_FX), "A mix, every part its own": "mix"}),
                                 ("fx_logo", "Letters", _turn(press.LOGO_FX)), ("fx_balls", "Balls", _turn(press.LOGO_FX)), ("fx_page", "Background", _turn(press.LOGO_FX)), _GRAIN]),
         _BOLT, _FIRE, _MOSH, _TOP, ("Size", [("logo_size", "Letters", (0.35, 1.6)), ("ball_scale", "Balls", (0.3, 2.5)), ("ball_many", "How many balls", {"Random": "auto", "Few": "few", "Some": "some", "Many": "many"})]))      # letters of toy bricks
GRAF = (("Effects", _POOL(press.LOGO_FX, {"The writing": "logo", "The background": "page"}) + [_LOW, _MELT, ("fx_all", "Whole picture", {**_turn(press.LOGO_FX), "A mix, every part its own": "mix"}), ("fx_logo", "Writing", _turn({**press.LOGO_FX, "mix": press.PIECE_FX["mix"]})), ("fx_page", "Background", _turn(press.LOGO_FX)), _GRAIN]), _MOSH, _MOVE, _BOLT, _FIRE, _TOP, ("Size", [("logo_size", "Writing", (0.2, 1.6))]))
BLING = GRAF[:1] + (("What hovers round it", [("ball_move", "What they do", {("Random" if k != "auto" else "Fill the space"): k for k in ("auto",)} | {v: k for k, v in geoart98.MOVES.items() if k != "auto"}), ("ball_trail", "Tail behind them", _turn(orbs.TRAILS)), ("ball_many", "How many", {"Random": "auto", "Few": "few", "Some": "some", "Many": "many"}),
                                           ("ball_scale", "How large", (0.3, 2.5)), ("eye_look", "Eyes", _turn(geoart98.LOOKS)), ("eye_sync", "Eyes together?", _turn(geoart98.SYNCS))]),) + GRAF[1:]
SCENE = (("Effects", _POOL(press.LOGO_FX, {"The hearts and shapes": "logo", "The background": "page"}) + [_LOW, _MELT, _ALL, ("fx_logo", "Hearts and shapes", _turn({**press.LOGO_FX, "mix": press.PIECE_FX["mix"]})), ("fx_page", "Background", _turn(press.LOGO_FX)), _GRAIN]), _MOSH, _ZAP, _TOP, ("Shapes and lines", KNOBS))
ONE = (("Effects", _POOL(press.LOGO_FX, {})[:1] + [_LOW, _MELT, ("fx_all", "Or this one", _turn(press.LOGO_FX)), _GRAIN]), _MOSH, _ZAP, _TOP, ("Shapes and lines", KNOBS))          # any other style: one picture all over

_MANY = {"None": "none", "One blob": "1", "Two blobs": "2", "Three blobs": "3", "A few (one in five)": "few", "Half of them": "half"}
BLOBS = (("Single blobs", [("fx_b_mix", "Ready-made mix", _turn(blobfx.MIXES))] + [("fx_b_" + k, v, _MANY) for k, v in press.BLOB_FX.items() if k not in ("none", "random")] + [("fx_b_time", "In videos", _turn(blobfx.TIMES)), ("fx_b_who", "Which ones", {"Any": "auto", "Any (2nd pick)": "b", "Any (3rd pick)": "c", "Any (4th pick)": "d", "The largest": "big", "The smallest": "small"})]),
         ("Effects", [("fx_balls", "All other blobs", _turn({**press.BLOB_FX, "mix": press.PIECE_FX["mix"]})), ("fx_page", "The background", _turn(press.BLOB_FX)), _LOW, _MELT, _GRAIN]), _MOSH)


def _parted(style, _kept={}):
    """The rows of a style that tells its parts itself: an effect for every one of them."""
    if style not in _kept:
        if style in press.SINGLE:
            return BLOBS
        parts = press.parted()[style]
        _kept[style] = (("Effects", _POOL(press.LOGO_FX, {v: k[3:] for k, v in parts.items()}) + [_LOW, _MELT, _ALL] + [(k, v, _turn(press.LOGO_FX)) for k, v in parts.items()] + [_GRAIN]), _MOSH, _ZAP, _TOP, ("Shapes and lines", KNOBS))
    return _kept[style]


_MOVE = ("ball_move", "Balls: what they do", _turn(geoart98.MOVES))
_HOW_MANY = ("ball_many", "Balls: how many", {"Random": "auto", "Few": "few", "Some": "some", "Many": "many"})
_BALLS = [("ball_kind", "Balls", _turn(geoart98.KINDS)), _MOVE, _HOW_MANY, ("eye_look", "Eyeballs look about", _turn(geoart98.LOOKS)), ("eye_sync", "Eyes together?", _turn(geoart98.SYNCS))]
_LOFI_ROWS = [("lofi_with", "What is with it", {"Random": "auto", "Balls": "balls", "Lava": "lava", "Lava and balls": "both", "Nothing": "none"}),
              ("lofi_scene", "Behind it", {"Random": "auto", "Trippy": "trip", "Sky": "sky", "Sunset": "sun", "City": "city", "Clouds": "clouds", "Planet": "planet", "Checkered floor": "check"})]
_GLOW = ("blob_look", "Look", _turn(clay.LOOKS))
LOOKS = (
    *((styles, [(key, lab, _turn(names)) for key, lab, names in rows]) for styles, rows in radiant.OPTIONS + radiant2.OPTIONS + radiant3.OPTIONS + trippy.OPTIONS + underground.OPTIONS + bling.OPTIONS + glitter.OPTIONS + metalholo.OPTIONS + gangglit.OPTIONS + holofoil.OPTIONS + neon90._options() + fractals.OPTIONS + geoart52.OPTIONS + geoart53.OPTIONS + bricks.OPTIONS + bricks2.OPTIONS + bricks3.OPTIONS + brickfree.OPTIONS + bricks5.OPTIONS + bricks6.OPTIONS + bricks7.OPTIONS + bricks9.OPTIONS + bricks10.OPTIONS + bricks11.OPTIONS + bricks12.OPTIONS + bricks13.OPTIONS + bricks14.OPTIONS + bricks15.OPTIONS + bricks16.OPTIONS + bricks17.OPTIONS + bricks4.OPTIONS),
    (("fractal_dive",), [("dive_shape", "Shape", _turn(geoart108.SHAPES)), ("dive_look", "Look", _turn(geoart108.LOOKS)), ("dive_color", "Colors", _turn(geoart108.COLORS)), ("dive_pulse", "How strong the pulses are", _turn(geoart108.PULSES)),
                         ("dive_speed", "Speed (video)", _turn(geoart108.SPEEDS)), ("dive_way", "We fly (video)", _turn(geoart108.WAYS)), ("dive_turn", "The view turns (video)", _turn(geoart108.TURNS))]),
    (("lava_classic",), [("lamp_wax", "Wax", _turn(geoart107.WAXES)), ("lamp_metal", "Metal", _turn(geoart107.METALS)), ("lamp_dots", "Base", _turn(geoart107.DOTS)), ("lamp_room", "Where it stands", _turn(geoart107.ROOMS)),
                         ("lamp_many", "How many", _turn(geoart107.MANY)), ("lamp_look", "Look", _turn(geoart107.LOOKS))]),
    (("stripe_cloth",), [("stripe_move", "Movement (video)", _turn(geoart67.STRIPE_MOVES))]),
    (("metal_blaze",), [("blaze_type", "The letters", _turn(blaze.TYPES)), ("blaze_look", "Look", _turn(blaze.LOOKS)), ("blaze_color", "Color", _turn(flames.COLORS)), ("blaze_many", "How high it burns", _turn(flames.MANY)), ("blaze_sky", "Behind it", _turn(blaze.SKIES))]),
    (("metal_volt", "metal_laser"), [("volt_type", "The letters", _turn(volt.TYPES)), ("volt_look", "Look", _turn({k: v for k, v in bolts.LOOKS.items() if k != "jpeg"})), ("volt_color", "Color", _turn(volt.COLORS)), ("volt_sky", "The sky", _turn(volt.SKIES))]),
    (("dot_eyes",), _ILLU[:2] + [_MOVE, _HOW_MANY]),
    (("grind_marbles", "haze_marbles", "grind_mirrors"), _BALLS),
    (("grind_lofi", "graf_lofi"), _BALLS + _LOFI_ROWS),
    (("eye_swarm", "clay_eyes"), [("eye_look", "The eyes (video)", _turn(geoart98.LOOKS)), ("eye_sync", "Eyes together?", _turn(geoart98.SYNCS))] + _ILLU[:2]),
    (ILLUSIONS, _ILLU),
    (geoart103.ALL, [("fr_look", "Look", {"Random": "auto", "Smooth neon": "neon", "Flat colors": "pop", "Glowing paper": "paper", "Dithered": "dither"}),
                     ("fr_petals", "Petals", {"Random": "auto", "Few": "few", "Some": "some", "Many": "many"}),
                     ("fr_pulse", "Light pulse", {"Normal": "auto", "Soft": "soft", "Strong": "strong", "Off": "none"}),
                     ("fr_speed", "Zoom speed", {"Normal": "auto", "Slow": "slow", "Fast": "fast"}),
                     ("fr_front", "In front", {"Random": "auto", "Nothing": "none", "Lava": "lava", "Glass marbles": "glass", "Mirror balls": "mirror", "Bubbles": "bubble", "Eyeballs": "eye", "Colored glass": "tint", "Gold balls": "gold", "A mix": "mixed"}),
                     _MOVE, _HOW_MANY, ("eye_look", "Eyes (video)", _turn(geoart98.LOOKS)), ("eye_sync", "Eyes together?", _turn(geoart98.SYNCS))]),
    (("lava_lines",), [("lava_back", "Behind the blobs", _turn(geoart110.BACKS)), ("lava_on", "On the blobs", _turn(geoart110.ONS)), ("lava_zoom", "Zoom", _turn(geoart110.ZOOMS)), ("lava_colors", "Blob colors", _turn(geoart110.COLORS)), ("lava_glow", "Glow in the dark", _turn(geoart110.GLOW))]),
    (("lava_ribbons", "lava_etched"), [("lava_zoom", "Zoom", _turn(geoart110.TOP_ZOOMS)), ("lava_glow", "Glow in the dark", _turn(geoart110.GLOW))]),
    (("blob_tumble",), [_GLOW, ("blob_roll", "Arrangement", _turn(geoart109.KINDS)), ("blob_morph", "Shapes change (video)", {v: k for k, v in clay.MORPHS.items()})]),
    (("blob_orbit",), [_GLOW, ("blob_group", "Arrangement", _turn(geoart102.GROUPS)), ("blob_morph", "Shapes change (video)", {v: k for k, v in clay.MORPHS.items()})]),
    (("dither_blobs",), [_GLOW, ("blob_morph", "Shapes change (video)", {v: k for k, v in clay.MORPHS.items()}), ("blob_path", "They travel (video)", {v: k for k, v in clay.PATHS.items()}), ("blob_depth", "Depth (video)", {v: k for k, v in clay.DEPTHS.items()})]),
    (clay.STYLES, [("blob_morph", "Shapes change (video)", {v: k for k, v in clay.MORPHS.items()}),
                   ("blob_path", "They travel (video)", {v: k for k, v in clay.PATHS.items()}),
                   ("blob_depth", "Depth (video)", {v: k for k, v in clay.DEPTHS.items()})]),
)

OWN_COLORS = "🎨 My own colors"
ANY_COLORS_ = "Any colors"
VIDEO_ = "Video scenes"
_LOFI = ("grind_lofi", "graf_lofi")
HAS_BALLS = ("grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes", "grind_lofi", "grind_fractal")
# what can be given a color: (styles, [(part, what it is called, how many)])
PAINT = ((_LIQUID, [("logo", "Letters", 1), ("liquid", "Liquid", 1), ("shine", "Shine", 1), ("page", "Shadows", 1), ("back", "Background", 4)]),
         (("grind_fractal",), [("logo", "Letters", 1), ("liquid", "Balls, lava", 1), ("page", "Far end", 1), ("back", "Tunnel", 4)]),
         (geoart103.ALL, [("liquid", "Balls, lava", 1), ("back", "Tunnel", 4)]),
         (tuple(bling.STYLES), [("logo", "Stones", 1), ("liquid", "Metal", 1), ("back", "Fog, night", 4), ("page", "Plain page", 1)]),
         (_LOFI, [("logo", "Letters", 1), ("liquid", "Balls, lava", 1), ("back", "Background", 4)]),
         (("grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes"), [("liquid", "Balls", 1), ("back", "Colors", 4)]),
         (ILLUSIONS, [("back", "Colors", 4)]))
_PAINT_ANY = [("back", "Colors", 4), ("page", "Background", 1)]
_PAINT_LOGO = [("logo", "Letters", 1), ("liquid", "Liquid, balls", 1), ("back", "Colors", 4), ("page", "Background", 1)]


class MoreMode:
    """Mixed into App next to SimpleMode and BrowseMode."""

    def _more_init(self):
        """Before the Create page is built."""
        self._undo = []
        self.s_like = None
        self.s_looks = {key: tk.StringVar(value=next(iter(names))) for _st, rows in LOOKS for key, _lab, names in rows}
        self.s_metal = {key: tk.DoubleVar(value=1.0) if isinstance(names, tuple) else tk.StringVar(value=_first(names)) for _t, rows in BLING + METAL + ONE + BLOBS for key, _lab, names in rows}
        self.s_looks.update({k: v for k, v in self.s_metal.items() if k in self.s_looks})          # one and the same choice, on the page and in the window
        self._s_fx_first = {k: v.get() for k, v in self.s_metal.items()}
        known = {(c, k) for c, (_kd, m) in batch.CATEGORIES.items() for k in m.STYLES}
        pairs = lambda name: [p for p in (tuple(x.split("|", 1)) for x in self.ui.get(name) or [] if isinstance(x, str) and "|" in x) if p in known]
        self.s_favs = pairs("fav_styles")
        ratings.HIDDEN = set(pairs("hidden_styles"))

    def _more_save(self):
        from vsg import jobs
        self.ui["fav_styles"] = ["%s|%s" % p for p in self.s_favs]
        self.ui["hidden_styles"] = sorted("%s|%s" % p for p in ratings.HIDDEN)
        jobs._save("ui.json", self.ui)

    @staticmethod
    def _style_name(p):
        return batch.CATEGORIES[p[0]][1].STYLES.get(p[1], p[1])

    # ------------------------------------------------------------- undo
    def _undo_push(self, text, back):
        """Remember how to take the last step back. Ctrl+Z, or ↩ Undo above the kept designs."""
        self._undo.append((text, back))
        del self._undo[:-30]
        self._undo_show()

    def _undo_kept(self, text):
        was = list(self.s_kept)

        def back():
            self.s_kept = was
            self._kept_changed()
        self._undo_push(text, back)

    def _undo_go(self):
        if not self._undo:
            self.status.configure(text="Nothing to undo")
            return
        text, back = self._undo.pop()
        back()
        self._undo_show()
        self.status.configure(text=f"↩ Undone: {text}")

    def _undo_show(self):
        lab = getattr(self, "s_undo_lbl", None)
        if lab is not None:
            (lab.pack if self._undo else lab.pack_forget)(**({"side": "right", "padx": (0, 12)} if self._undo else {}))

    # ------------------------------------------------------------- favorite and hidden styles
    def _here(self):
        """(category, style) of the design that is open, or under the pointer on the wall."""
        c = None
        if self._b_many():
            it = next((q for q in self.b_items if q["id"] == self.b_hover), None)
            c = it and it["cur"]
        else:
            c = self.s_cur
        return (c["s"]["category"], c["style"]) if c else None

    def _fav_toggle(self, p=None):
        p = p or self._here()
        if not p:
            self.status.configure(text="Point at a design first, then press F to add its style to your favorites")
            return
        was = list(self.s_favs)
        on = p not in self.s_favs
        self.s_favs = was + [p] if on else [q for q in was if q != p]
        text = f"{self._style_name(p)} {'added to' if on else 'removed from'} your favorites"

        def back():
            self.s_favs = was
            self._fav_changed()
        self._undo_push(text, back)
        self._fav_changed()
        self.status.configure(text=("🌟 " if on else "") + text)

    def _fav_changed(self):
        self._more_save()
        self._fav_show()
        if self.s_cat.get() in batch.CATEGORIES or self.s_cat.get() == FAVORITES:       # the menu lists them first
            now = self._s_style_keys.get(self.s_style.get()), self._s_style_cats.get(self.s_style.get())
            self._s_fill_styles()
            lab = next((k for k, v in self._s_style_keys.items() if v == now[0] and self._s_style_cats.get(k) == now[1]), None)
            self._s_busy_opts = True
            self.s_style.set(lab or next(iter(self._s_style_keys)))
            self._s_busy_opts = False
        if self.s_cat.get() == FAVORITES:
            self._s_fav_hint()

    def _fav_show(self):
        b = getattr(self, "s_fav_btn", None)
        if b is not None:
            p = self._here()
            b.configure(text="🌟 Favorite style ✓" if p in self.s_favs else "☆ Favorite style  F")

    def _s_fav_hint(self):
        n = len(self.s_favs)
        self.s_head_hint.configure(text=f"{n} favorite style{'s' if n > 1 else ''}" if n else "none yet: point at a design and press F. Until then, a bit of everything")

    def _fav_pools(self):
        """What Favorites draws from, in the same form as a search."""
        pools = {}
        for c, k in self.s_favs:
            pools.setdefault(c, []).append(k)
        return {"pools": pools, "weights": {p: 1.0 for p in self.s_favs}, "words": [], "countries": ""} if pools else None

    def _s_group(self):
        """The group of styles that is picked, or ""."""
        g = self.s_group.get()
        return g if g in groups.names(self.s_cat.get()) else ""

    def _s_group_text(self):
        lab = getattr(self, "s_group_say", None)
        if lab is not None and lab.winfo_exists():
            cat, g = self.s_cat.get(), self._s_group()
            n = len(groups.cut(cat, g, [k for k in batch.CATEGORIES[cat][1].STYLES if k != "festive"]))
            lab.configure(text=f"{n} styles, all in the Style menu" if g else "")

    def _s_group_turn(self):
        """Another group: its styles in the menu, and new designs from it."""
        from simple_ui import ANY_STYLE
        if self.s_like:
            self._like_end()
        self._s_fill_styles()
        self._s_group_text()
        self._s_busy_opts = True
        self.s_style.set(ANY_STYLE)
        self._s_busy_opts = False
        self._b_restart() if self._b_many() else self._simple_next()

    def _s_fill_styles(self):
        """The Style menu: favorites first. Keeps for every line which style, and in Favorites also which category, it is."""
        from simple_ui import ANY_STYLE
        cat = self.s_cat.get()
        self._s_style_keys, self._s_style_cats = {ANY_STYLE: None}, {}
        if cat == FAVORITES:
            for p in [q for q in self.s_favs if self._vid_only() is None or q[1] in self._vid_only().get(q[0], ())] or self.s_favs:
                lab = f"{self._style_name(p)}  ·  {p[0]}"
                self._s_style_keys[lab], self._s_style_cats[lab] = p[1], p[0]
        else:
            rows = [(k, lab) for k, lab in batch.CATEGORIES[cat][1].STYLES.items() if k != "festive"]
            move = set(self._vid_cut({cat: [k for k, _l in rows]})[cat])
            rows = [r for r in rows if r[0] in move]
            fav = {k for c, k in self.s_favs if c == cat}
            here = set(groups.cut(cat, self._s_group(), [k for k, _l in rows]))
            for k, lab in [r for r in rows if r[0] in fav] + [r for r in rows if r[0] not in fav]:
                if k in here:
                    self._s_style_keys[("🌟 " if k in fav else "") + lab + ("  (hidden)" if (cat, k) in ratings.HIDDEN else "")] = k
        self.s_style_cb.configure(values=list(self._s_style_keys))

    def _hide_style(self, p, on=True):
        was = set(ratings.HIDDEN)
        ratings.HIDDEN = was | {p} if on else was - {p}
        text = f"{self._style_name(p)} {'hidden' if on else 'shown again'}"

        def back():
            ratings.HIDDEN = was
            self._hide_changed()
        self._undo_push(text, back)
        self._hide_changed()
        self.status.configure(text=text + (": it won't come up by itself any more (Ctrl+Z to undo)" if on else ""))

    def _hide_changed(self):
        self._more_save()
        b = getattr(self, "s_hidden_btn", None)
        if b is not None:
            n = len(ratings.HIDDEN)
            b.configure(text=f"🚫 Hidden styles ({n})…" if n else "🚫 Hidden styles…")
        if self.s_cat.get() in batch.CATEGORIES:
            self._fav_changed()
        self._pf_key = None                                                   # designs drawn ahead may still have it

    def _hidden_dialog(self):
        """The hidden styles, each with a way back."""
        win = tk.Toplevel(self)
        win.title("Hidden styles")
        win.transient(self)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="🚫 Hidden styles", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="These don't come up by themselves, not in Create and not in random batches. You can still pick them in the Style menu. "
                          "To hide a style, right-click one of its designs.", style="Hint.TLabel", wraplength=460).pack(anchor="w", pady=(2, 8))
        box = tk.Listbox(f, height=14, width=64, selectmode="extended", activestyle="none")
        box.pack(fill="both", expand=True)
        rows = sorted(ratings.HIDDEN)

        def fill():
            box.delete(0, "end")
            for p in rows:
                box.insert("end", f"{self._style_name(p)}   ({p[0]})")

        def show(which):
            for p in which:
                rows.remove(p)
                self._hide_style(p, False)
            fill()
        fill()
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(10, 0))
        ttk.Button(br, text="Close", command=win.destroy).pack(side="right")
        ttk.Button(br, text="Show again", style="Accent.TButton", command=lambda: show([rows[i] for i in box.curselection()])).pack(side="right", padx=8)
        ttk.Button(br, text="Show all again", command=lambda: show(list(rows))).pack(side="left")
        win.bind("<Escape>", lambda e: win.destroy())

    # ------------------------------------------------------------- option rows of some styles
    def _looks_of(self, style):
        if not style and self.s_cat.get() == "Metal band logos":              # any style at all: some have balls
            return _BALLS
        return next((rows for styles, rows in LOOKS if style in styles), [])

    # ------------------------------------------------------------- colors picked by hand
    def _paint_rows(self):
        style = getattr(self, "_s_style_keys", {}).get(self.s_style.get())
        if not style and self.s_cat.get() == "Metal band logos":
            return _PAINT_LOGO
        return next((rows for styles, rows in PAINT if style in styles), _PAINT_ANY)

    def _paint_now(self):
        """The picked colors as a setting (vsg/picks.py), "" while others are chosen."""
        if self.s_mood.get() != OWN_COLORS:
            return ""
        own = self.ui.get("own_colors") or {}
        rows = {part: n for part, _lab, n in self._paint_rows()}
        if own.get("all"):                                                    # taken from a design: for every style, whatever parts it has
            rows = {**rows, "logo": 1, "liquid": 1}
        return picks.pack({part: [c for c in (own.get(part) or [])[:n] if c] for part, n in rows.items()})

    def _paint_box(self):
        """While "My own colors" is chosen: a square for every color."""
        rows = self._paint_rows() if self.s_mood.get() == OWN_COLORS else None
        old = getattr(self, "_s_paint_row", None)
        alive = bool(old is not None and old.winfo_exists())
        if self._panel_on():                                                  # the squares are in the panel
            if alive and not getattr(old, "panel", False):
                old.destroy()
                self.s_extra.configure(height=1)
            elif alive:
                self._paint_show()
            return
        if alive and getattr(old, "panel", False):
            alive = False
        if alive and old.rows is rows:
            return
        if alive:
            old.destroy()
            self._s_paint_row = None
            self.s_extra.configure(height=1)
        if not rows:
            return
        box = self._s_paint_row = ttk.Frame(self.s_extra)
        box.rows, box.cells = rows, {}
        box.pack(fill="x", pady=(8, 0))
        col = 0
        for part, lab, n in rows:
            ttk.Label(box, text=lab, style="Hint.TLabel").grid(row=0, column=col, columnspan=n, sticky="w", padx=(0, 14))
            for i in range(n):
                b = box.cells[part, i] = tk.Label(box, width=4, relief="solid", bd=1, cursor="hand2", font=("Segoe UI", 11))
                b.grid(row=1, column=col, sticky="w", padx=(0, 14 if i == n - 1 else 3))
                b.bind("<Button-1>", lambda e, p=part, i=i: self._paint_pick(p, i))
                b.bind("<Button-3>", lambda e, p=part, i=i: self._paint_set(p, i, ""))
                col += 1
        ttk.Button(box, text="↺ All random", command=self._paint_clear).grid(row=1, column=col, sticky="w")
        ttk.Label(box, text="Click a square to pick its color, right-click to leave it to chance (?).", style="Hint.TLabel").grid(row=2, column=0, columnspan=col + 1, sticky="w", pady=(3, 0))
        self._paint_show()

    def _paint_show(self):
        own = self.ui.get("own_colors") or {}
        mine = self.s_mood.get() == OWN_COLORS
        if self._s_paint_row is None or not self._s_paint_row.winfo_exists():
            return
        for (part, i), b in self._s_paint_row.cells.items():
            c = ((own.get(part) or []) + [""] * 9)[i] if mine else ""
            b.configure(text="" if c else "?", bg=c or ("#3A3F4B" if self.dark else "#E6E8EC"), fg="#A9B0BD" if self.dark else "#5A6270")

    def _paint_pick(self, part, i):
        now = (((self.ui.get("own_colors") or {}).get(part) or []) + [""] * 9)[i]
        c = colorchooser.askcolor(now or "#FF2E88", parent=self, title="Pick a color")[1]
        if c:
            self._paint_set(part, i, c.upper())

    def _paint_set(self, part, i, c):
        own = dict(self.ui.get("own_colors") or {})
        if self.s_mood.get() != OWN_COLORS:                                   # the first square: all others are left to chance
            own = {}
        q = ((own.get(part) or []) + [""] * 9)[:max(4, i + 1)]
        q[i] = c
        own[part] = q
        own.pop("all", None)
        self._paint_go(own)

    def _paint_clear(self):
        self._paint_go({})

    def _paint_turn(self):
        """The button beside the Colors menu: the squares to pick colors with, there and away."""
        if self.s_cat.get() in self._letter_cats() and not self._panel_on():
            self._panel_turn()
            return
        if self._panel_on():
            self._s_panel.winfo_children()[-1].cv.yview_moveto(0)             # (they are at its top)
            return
        self.s_mood.set(ANY_COLORS_ if self.s_mood.get() == OWN_COLORS else OWN_COLORS)

    def _paint_shuffle(self):
        """The same colors, handed out anew."""
        import random
        own = dict(self.ui.get("own_colors") or {})
        q = [c for c in own.get("back") or [] if c]
        if self.s_mood.get() != OWN_COLORS or len(q) < 2:
            return False
        was = list(q)
        while q == was:
            random.shuffle(q)
            if len(set(q)) < 2:
                return False
        own["back"] = q + [""] * (4 - len(q))
        self._paint_go(own)
        return True

    def _paint_go(self, own):
        from vsg import jobs
        self.ui["own_colors"] = own
        jobs._save("ui.json", self.ui)
        if self.s_mood.get() != OWN_COLORS:
            return self.s_mood.set(OWN_COLORS)                                # (that starts new ones, and shows the squares)
        self._paint_show()
        if self._b_many():
            return self._b_redraw({"picks": self._paint_now()})
        self._simple_opt_changed("same")

    def _simple_looks_box(self):
        self._paint_box()
        self._own_logo_box()
        self._own_build_box()
        self._fx_box()
        rows = self._looks_of(getattr(self, "_s_style_keys", {}).get(self.s_style.get()))
        self._panel_fill()
        dials = getattr(self, "_s_dial_row", None)
        if dials is not None and dials.winfo_exists() and getattr(dials, "names", None) != self._dials_of(self.s_cat.get()):      # another style, other sliders
            dials.destroy()
            self._dial_row(self.s_extra, self.s_cat.get())
        if self._panel_on():
            rows = []                                                         # they are all in the panel
        old = getattr(self, "_s_looks_row", None)
        alive = bool(old is not None and old.winfo_exists())
        if alive and old.rows is rows:
            return
        if alive:
            old.destroy()
            self._s_looks_row = None
            self.s_extra.configure(height=1)
        if not rows:
            return
        box = self._s_looks_row = ttk.Frame(self.s_extra)
        box.rows = rows
        box.pack(fill="x", pady=(8, 0))
        for i, (key, lab, names) in enumerate(rows):
            box.columnconfigure(i % 4, weight=1, uniform="look")
            ttk.Label(box, text=lab, style="Hint.TLabel").grid(row=i // 4 * 2, column=i % 4, sticky="w", padx=(0, 10))
            cb = ttk.Combobox(box, textvariable=self.s_looks[key], values=list(names), state="readonly", width=8)
            cb.grid(row=i // 4 * 2 + 1, column=i % 4, sticky="ew", padx=(0, 10))
            cb.bind("<<ComboboxSelected>>", lambda e: (self._metal_label(), self._simple_opt_changed("same")))

    def _looks_into(self, rp, style):
        """Put the row's choices into the settings of a design in that style."""
        for key, _lab, names in self._looks_of(style):
            setattr(rp, key, names.get(self.s_looks[key].get(), "auto"))
        own = self.ui.get("own_logo") or {}
        if style in OWN_LOGO and own.get("key"):
            rp.logo, rp.logo_thorns = own["key"], own.get("thorns", "some")
        if style == "brick_own":
            rp.build = (self.ui.get("own_build") or {}).get("key", "")

    def _looks_from(self, style, p):
        """A design is opened: show how it was made."""
        for key, _lab, names in self._looks_of(style):
            self.s_looks[key].set(next((n for n, v in names.items() if v == p.get(key, "auto")), next(iter(names))))

    # ------------------------------------------------------------- the metal logos: effects, balls, sizes
    def _fx_kind(self, cat=None, style=None):
        """Which window fits: (its name, its title, its rows), or None where there are no effects."""
        cat = self.s_cat.get() if cat is None else cat
        style = getattr(self, "_s_style_keys", {}).get(self.s_style.get()) if style is None else style
        if cat == "Metal band logos":
            return "metal", "Metal logos: effects, balls, size", METAL
        if cat == "Graffiti writing":
            return "graffiti", "Graffiti: effects, size", GRAF
        if cat == "Bling lettering":
            return "bling", "Bling letters: effects, size", BLING
        if cat == VIDEO_:
            return None
        if cat == "Underground":
            return "one", "Effects", [_MOVED, *ONE]
        if style in press.LETTERED:
            return "bricks", "Brick letters: effects, fire, lightning, balls", BRICK
        if style in press.scenes() - press.WHOLE:
            return "scene", "Effects", SCENE
        if style in press.parted():
            return "parts", "Effects", _parted(style)
        return "one", "Effects", ONE

    def _metal_now(self, kind=None):
        """What is chosen in the window, as settings."""
        kind = kind or self._fx_kind()
        return {key: round(self.s_metal[key].get(), 2) if isinstance(names, tuple) else self.s_metal[key].get() if isinstance(names, Ticks) else names.get(self.s_metal[key].get(), next(iter(names.values())))
                for _t, rows in (kind[2] if kind else ()) for key, _lab, names in rows}

    # ------------------------------------------------------------- looks of the user's own, by name
    def _my_looks(self):
        got = self.ui.get("my_looks")
        return got if isinstance(got, dict) else {}

    def _look_keep(self, c, name):
        """Remember how a design was made, apart from what it shows: everything that is not as it is at first."""
        first, p = params_.RenderParams().to_dict(), self._look_of(c)
        hand = list(blobfx.picked(p.get("fx_b_own", "")).values())            # blobs picked by hand are blobs of that design: as many of any other
        for k in set(hand) - {"none"}:
            n = hand.count(k)
            p["fx_b_" + k] = str(n) if n < 4 else "few"
        mine = {*self.s_metal, *self.s_looks, "picks"} - {"fx_b_own", "fx_e_own"}         # what can be picked in the options, not the chance of "Mix it up"
        look = {k: v for k, v in p.items() if k in first and v != first[k] and k in mine}
        self.ui["my_looks"] = {**self._my_looks(), name: {"category": c["s"]["category"], "style": c["style"], "mood": c["s"]["mood"], "params": look}}
        self._more_save()
        return look

    def _look_name(self, c):
        """Ask for a name, and keep the look."""
        from tkinter import simpledialog
        if not c:
            return
        name = (simpledialog.askstring("Save this look", "A name for it (the same name replaces an older one):", parent=self, initialvalue=batch.CATEGORIES[c["s"]["category"]][1].STYLES.get(c["style"], "")[:30]) or "").strip()[:40]
        if name:
            self._look_keep(c, name)
            self.status.configure(text=f"Look “{name}” saved. Put it on any design, or make new ones with it: 💾 My looks.")

    def _look_put(self, name, c=None):
        """A saved look. c: on this design; else all new designs of the chosen category or style are made with it."""
        look = self._my_looks().get(name)
        if not look:
            return
        if c is not None:
            s = dict(c["s"], params={**c["s"]["params"], **look["params"], "fx_b_own": "", "fx_e_own": ""}, mood=look.get("mood", c["s"]["mood"]))
            if c is self.s_cur and not self._b_many():
                self._look_show(dict(c, s=s))
                return self._simple_render(s, c["style"], c["seed"], 0)
            it = next((q for q in self.b_items if q["cur"] is c), None)       # from the wall: it is opened with the look on
            return self._b_open(it, dict(c, s=s))
        p = {**params_.RenderParams().to_dict(), **look["params"]}
        style = getattr(self, "_s_style_keys", {}).get(self.s_style.get())
        self._looks_from(style, p)
        if self._fx_kind():
            self._metal_from(p)
        self._look_done()
        self._b_restart() if self._b_many() else self._simple_next()
        self.status.configure(text=f"New designs are made with “{name}”, as far as the style has these options. ↺ Reset in the options takes it off.")

    def _looks_menu(self, m, c):
        """Fills a menu: save this look, put a saved one on this design, make new ones with one, forget one."""
        L = sorted(self._my_looks(), key=str.lower)
        if c:
            m.add_command(label="💾 Save this look…", command=lambda: self._look_name(c))
        if c and L:
            on = tk.Menu(m, tearoff=0)
            for n in L:
                on.add_command(label=n, command=lambda n=n: self._look_put(n, c))
            m.add_cascade(label="Put on this design", menu=on)
        if L:
            new, off = tk.Menu(m, tearoff=0), tk.Menu(m, tearoff=0)
            for n in L:
                new.add_command(label=n, command=lambda n=n: self._look_put(n))
                off.add_command(label=n, command=lambda n=n: self._look_drop(n))
            m.add_cascade(label="Make new designs with", menu=new)
            m.add_separator()
            m.add_cascade(label="Delete", menu=off)
        elif not c:
            m.add_command(label="Nothing saved yet. Open a design you like and save its look.", state="disabled")

    def _look_drop(self, name):
        self.ui["my_looks"] = {k: v for k, v in self._my_looks().items() if k != name}
        self._more_save()

    def _looks_pop(self, at):
        m = tk.Menu(self, tearoff=0)
        self._looks_menu(m, self.s_cur if not self._b_many() or self.b_focus else None)
        try:
            m.tk_popup(at.winfo_rootx(), at.winfo_rooty() + at.winfo_height())
        finally:
            m.grab_release()

    # ------------------------------------------------------------- one look, many versions
    def _versions(self):
        """Many versions of one design, side by side: tick the good ones, and they go to the kept designs, to be saved as pictures, videos or both."""
        import queue
        import threading

        from tkinter import messagebox
        c = None if self._b_many() else self.s_cur
        c = c or (self.s_kept[-1] if self.s_kept else None)
        if not c:
            messagebox.showinfo("Vector Studio", "Open one design (click it) or keep one first, then make versions of it.")
            return
        win = tk.Toplevel(self)
        win.title("One look, many versions")
        win.transient(self)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="🎛 One look, many versions", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="The same design again and again with other colors, sizes, backgrounds and looks. Versions that come out too much alike are left out. Click the ones you don't want.",
                  style="Hint.TLabel", wraplength=860).pack(anchor="w", pady=(2, 8))
        bar = ttk.Frame(f)
        bar.pack(fill="x")
        ttk.Label(bar, text="Change:").pack(side="left")
        ticks = {}
        for k, lab in versions.WHAT.items():
            ticks[k] = tk.BooleanVar(value=k in self.ui.get("versions_what", list(versions.WHAT)))
            ttk.Checkbutton(bar, text=lab, variable=ticks[k]).pack(side="left", padx=(8, 0))
        ttk.Label(bar, text="How many:").pack(side="left", padx=(20, 4))
        many = tk.StringVar(value=str(self.ui.get("versions_n", 12)))
        ttk.Combobox(bar, textvariable=many, values=["6", "12", "18", "24"], width=4, state="readonly").pack(side="left")
        ttk.Button(bar, text="🔄 Make new ones", command=lambda: start()).pack(side="right")
        cw, ch, cols = 200, 150, 6
        cv = tk.Canvas(f, width=cols * (cw + 8) + 8, height=3 * (ch + 8) + 8, highlightthickness=0, bg=self.canvas_bg, yscrollincrement=1)
        sb = ttk.Scrollbar(f, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=sb.set)
        low = ttk.Frame(f)
        low.pack(side="bottom", fill="x", pady=(10, 0))
        say = ttk.Label(low, text="", style="Hint.TLabel", wraplength=700)
        say.pack(side="left")
        go = ttk.Button(low, text="👍 Keep", style="Accent.TButton", command=lambda: keep())
        go.pack(side="right")
        ttk.Button(low, text="Close", command=win.destroy).pack(side="right", padx=6)
        sb.pack(side="right", fill="y", pady=(10, 0))
        cv.pack(fill="both", expand=True, pady=(10, 0))
        st, got = {"job": 0, "want": 0, "left_out": 0, "busy": False}, queue.Queue()
        got_items = st["items"] = []
        s0 = c["s"]
        note = "Stock sites can see many versions of one design as the same thing: send them the best few, and use the rest for posts, prints and your own shop."

        def start():
            what, n = [k for k, v in ticks.items() if v.get()] or ["colors"], int(many.get())
            self.ui.update(versions_what=what, versions_n=n)
            st.update(job=st["job"] + 1, want=n, left_out=0, busy=True)
            got_items.clear()
            job = st["job"]
            show()

            def work():
                from vsg import prefetch
                pool, plan, waiting, asked, fine = prefetch.pool(), versions.plans(s0["category"], c["style"], s0["params"], what), [], 0, 0
                seen = [versions.sign(c["img"])]
                while fine < n and asked < 5 * n + 12 and job == st["job"]:
                    while len(waiting) < 4 and asked < 5 * n + 12:
                        p = next(plan)
                        args = (s0["category"], c["style"], c["seed"], s0["W"], s0["H"], s0["mood"], c.get("season", s0["season"]), p, 560, ())
                        waiting.append((p, pool.submit(prefetch.draw, *args).result if pool is not None else (lambda a=args: prefetch.draw(*a))))
                        asked += 1
                    p, r = waiting.pop(0)
                    try:
                        img, meta, season = r()
                    except Exception as x:
                        self.q.put((f"A version couldn't be drawn: {x}", {}))
                        continue
                    sig = versions.sign(img)
                    if versions.alike(sig, seen):
                        got.put((job, None))
                        continue
                    seen.append(sig)
                    fine += 1
                    got.put((job, {"s": dict(s0, params=p), "style": c["style"], "seed": meta.pop("_seed", c["seed"]), "made": meta.pop("_made", {}), "img": img, "meta": meta, "season": season}))
                got.put((job, "done"))
            threading.Thread(target=work, daemon=True).start()

        def show():
            cv.delete("all")
            rows = -(-st["want"] // cols)
            cv.configure(scrollregion=(0, 0, cols * (cw + 8) + 8, rows * (ch + 8) + 8))
            for i in range(st["want"]):
                x, y = 8 + i % cols * (cw + 8), 8 + i // cols * (ch + 8)
                if i >= len(got_items):
                    if st["busy"]:
                        cv.create_rectangle(x, y, x + cw, y + ch, outline="", fill="#2a2a2a" if self.dark else "#e4e4e4")
                    continue
                it = got_items[i]
                cv.create_image(x + cw // 2, y + ch // 2, image=it["ph"])
                if it["on"]:
                    cv.create_rectangle(x + 1, y + 1, x + cw - 1, y + ch - 1, outline="#2fbf71", width=3)
                else:
                    cv.create_rectangle(x, y, x + cw, y + ch, fill=self.canvas_bg, stipple="gray75", outline="")
            n = sum(it["on"] for it in got_items)
            go.configure(text=f"👍 Keep {n} version{'s' * (n != 1)}", state="normal" if n else "disabled")
            text = f"{len(got_items)} of {st['want']} made" + (f", {st['left_out']} left out because they were too much alike" if st["left_out"] else "") + ("…" if st["busy"] else ". " + note)
            say.configure(text=text)

        def click(e):
            i = int(cv.canvasy(e.y) - 8) // (ch + 8) * cols + int(e.x - 8) // (cw + 8)
            if 0 <= i < len(got_items) and e.x < 8 + cols * (cw + 8):
                got_items[i]["on"] = not got_items[i]["on"]
                show()

        def poll():
            if not win.winfo_exists():
                st["job"] += 1
                return
            news = False
            while not got.empty():
                job, cur = got.get()
                if job != st["job"]:
                    continue
                news = True
                if cur == "done":
                    st["busy"] = False
                elif cur is None:
                    st["left_out"] += 1
                else:
                    im = cur["img"].convert("RGB")
                    im.thumbnail((cw, ch), Image.BILINEAR)
                    got_items.append({"cur": cur, "ph": ImageTk.PhotoImage(im), "on": True})
            if news:
                show()
            win.after(120, poll)

        def keep():
            n = 0
            for it in got_items:
                if it["on"] and not any(self._same(k, it["cur"]) for k in self.s_kept):
                    self.s_kept.append(it["cur"])
                    n += 1
            self._simple_draw_kept()
            self.s_status.configure(text=f"{n} versions kept. Choose Vectors, Videos or Both, then 💾 Save kept designs.")
            win.destroy()
        cv.bind("<Button-1>", click)
        self._s_versions = {"win": win, "state": st, "keep": keep, "click": click}
        start()
        poll()

    def _blob_click(self, e):
        """The large picture was clicked: a menu of effects for just what is under the pointer. True: it was a design that has them."""
        import sys
        import threading

        from simple_ui import params
        c, cv, ph = self.s_cur, self.s_canvas, getattr(self, "_s_photo", None)
        if c and ph and self._can_parts(c):
            return self._part_click(e, c, cv, ph)
        if not c or not ph or c["style"] not in press.SINGLE or batch.CATEGORIES[c["s"]["category"]][1].__name__ != "vsg.retro3d":
            return False
        u, v = (e.x - (cv.winfo_width() - ph.width()) / 2) / max(1, ph.width()), (e.y - (cv.winfo_height() - ph.height()) / 2) / max(1, ph.height())
        if not (0 <= u <= 1 and 0 <= v <= 1) or getattr(self, "_blob_asking", False):
            return True
        s, self._blob_asking = c["s"], True
        cv.configure(cursor="watch")

        def work():
            try:
                got = blobfx.at(batch.CATEGORIES[s["category"]][1], c["style"], c["seed"], s["W"], s["H"], s["mood"], c.get("season", s["season"]), s["params"], u, v)
            except Exception as x:
                got = x
            self.q.put((None, {"blob_at": (c, got, e.x_root, e.y_root)}))
        threading.Thread(target=work, daemon=True).start()
        return True

    # ------------------------------------------------------------- effects on parts of any other design
    @staticmethod
    def _can_parts(c):
        """Can parts of this design be picked? (In sets of logo symbols a click opens one of them.)"""
        return bool(c) and c["s"]["category"] != "Logo symbols" and elements_fx.can(c["style"], c["s"]["category"])

    def _part_click(self, e, c, cv, ph):
        """Look up what lies under the pointer; the menu comes when that is known."""
        import threading
        u, v = (e.x - (cv.winfo_width() - ph.width()) / 2) / max(1, ph.width()), (e.y - (cv.winfo_height() - ph.height()) / 2) / max(1, ph.height())
        if not (0 <= u <= 1 and 0 <= v <= 1) or getattr(self, "_blob_asking", False):
            return True
        s, self._blob_asking = c["s"], True
        cv.configure(cursor="watch")
        p = {k: q for k, q in s["params"].items() if k != "fx_e_own"}
        key = (c["style"], c["seed"], s["W"], s["H"], s["mood"], repr(c.get("season", s["season"])), repr(p))

        def work():
            try:
                if getattr(self, "_part_doc", (None,))[0] != key:             # (kept: the next click on it is answered at once)
                    self._part_doc = key, elements_fx.raw(batch.CATEGORIES[s["category"]][1], c["style"], c["seed"], s["W"], s["H"], s["mood"], c.get("season", s["season"]), p)
                got = elements_fx.at(self._part_doc[1], u, v)
            except Exception as x:
                got = x
            self.q.put((None, {"call": lambda: self._part_menu(c, got, e.x_root, e.y_root)}))
        threading.Thread(target=work, daemon=True).start()
        return True

    def _part_menu(self, c, got, x, y):
        self._blob_asking = False
        self.s_canvas.configure(cursor="")
        if c is not self.s_cur:
            return
        if isinstance(got, Exception):
            return self._log(f"Couldn't tell which part that is: {got}")
        hand = elements_fx.picked(c["s"]["params"].get("fx_e_own", ""))
        m = self._part_pop = tk.Menu(self, tearoff=0)
        m.add_command(label="Put an effect on:", state="disabled")
        for lab, part in got:
            sub = tk.Menu(m, tearoff=0)
            for k, name in press.LOGO_FX.items():
                if k in elements_fx.KINDS:
                    sub.add_command(label=("✔ " if hand.get(part) == k else "    ") + name, command=lambda k=k, part=part: self._part_set(c, {**{a: b for a, b in hand.items() if a != part}, part: k}))
            if part in hand:
                sub.add_separator()
                sub.add_command(label="    No effect of its own", command=lambda part=part: self._part_set(c, {a: b for a, b in hand.items() if a != part}))
            m.add_cascade(label=("✔ " if part in hand else "    ") + lab, menu=sub)
        if hand:
            m.add_separator()
            m.add_command(label=f"✕ Clear all {len(hand)} picked by hand", command=lambda: self._part_set(c, {}))
        try:
            m.tk_popup(x, y)
        finally:
            m.grab_release()

    def _part_set(self, c, hand):
        s = dict(c["s"], params=dict(c["s"]["params"], fx_e_own=elements_fx.told(hand)))
        self._simple_render(s, c["style"], c["seed"], 0)

    def _part_help(self):
        """The button in the options: how it is done, from wherever one is."""
        if self._b_many() or not self.s_cur:
            return self.status.configure(text="🎯 Click a design to open it. Then click any part of it to put an effect on just that part.")
        if not self._can_parts(self.s_cur) and self.s_cur["style"] not in press.SINGLE:
            return self.status.configure(text="The parts of this design can't be picked one by one; the options above are for its logo, balls and background.")
        self.status.configure(text="🎯 Now click any part of the picture: a shape, a whole piece, its layer or the background.")

    def _blob_menu(self, c, got, x, y):
        self._blob_asking = False
        self.s_canvas.configure(cursor="")
        if c is not self.s_cur:
            return
        if isinstance(got, Exception):
            return self._log(f"Couldn't tell which blob that is: {got}")
        hand = blobfx.picked(c["s"]["params"].get("fx_b_own", ""))
        m = tk.Menu(self, tearoff=0)

        def put(k):
            now = dict(hand)
            now.pop(got, None)
            if k is not None:
                now[got] = k
            self._blob_set(c, now)
        if got:
            m.add_command(label="This blob:", state="disabled")
            for k, lab in press.BLOB_FX.items():
                if k != "random":
                    m.add_command(label=("✔ " if hand.get(got) == k else "    ") + lab, command=lambda k=k: put(k))
            if got in hand:
                m.add_command(label="    Back to what the options say", command=lambda: put(None))
        else:
            m.add_command(label="Click right on a blob to give it an effect of its own", state="disabled")
        if hand:
            m.add_separator()
            m.add_command(label=f"✕ Clear all {len(hand)} picked by hand", command=lambda: self._blob_set(c, {}))
        try:
            m.tk_popup(x, y)
        finally:
            m.grab_release()

    def _blob_set(self, c, hand):
        s = dict(c["s"], params=dict(c["s"]["params"], fx_b_own=",".join(f"{a}:{k}" for a, k in hand.items())))
        self._simple_render(s, c["style"], c["seed"], 0)

    def _fx_turn(self):
        """Another category or style: its own choices come back, the window of the last one goes."""
        kind = self._fx_kind()
        name, was = (kind[0] if kind[0] in ("metal", "graffiti", "bling") else "any " + self.s_cat.get()) if kind else "", getattr(self, "_s_fx_name", "")
        if name == was:
            return
        mem = self.__dict__.setdefault("_s_fx_mem", {})
        if was:
            mem[was] = {k: v.get() for k, v in self.s_metal.items()}
        self._s_fx_name = name
        first = {key: _first(names) for _t, rows in (kind[2] if kind else ()) for key, _lab, names in rows if not isinstance(names, tuple)}
        for k, v in self.s_metal.items():
            v.set(mem.get(name, {}).get(k, first.get(k, self._s_fx_first[k])))
        win = getattr(self, "_s_metal_win", None)
        if win is not None and win.winfo_exists():
            win.destroy()
        self._s_metal_was = None

    def _fx_box(self):
        """While a motion illusion is chosen: the button for its effects."""
        self._fx_turn()
        self._metal_label()

    def _metal_from(self, p):
        kind = self._fx_kind()
        for _t, rows in kind[2] if kind else ():
            for key, _lab, names in rows:
                if isinstance(names, tuple):
                    self.s_metal[key].set(p.get(key, 1.0))
                elif isinstance(names, Ticks):
                    self.s_metal[key].set(p.get(key) or "")
                else:
                    self.s_metal[key].set(next((n for n, v in names.items() if v == p.get(key)), next(iter(names))))
        self._metal_label()

    def _metal_label(self):
        """The button tells how many things are chosen."""
        b, kind = getattr(self, "_s_metal_btn", None), self._fx_kind()
        if b is not None and b.winfo_exists() and kind:
            first = {key: _first(names) if isinstance(names, (tuple, Ticks)) else next(iter(names.values())) for _t, rows in kind[2] for key, _lab, names in rows}
            n = sum(v != first[k] for k, v in self._metal_now().items())
            some = f" ({n})" if n else ""                                     # it opens and closes the panel, and says which
            b.configure(text=f"✕ Hide the options{some}" if self._panel_on() else f"🎛 Show all options{some}: colors, effects…", style="TButton" if self._panel_on() else "Accent.TButton")
        self._panel_note()

    def _panel_note(self):
        """What is still picked goes for every new design: say so, and how many styles are left."""
        box, kind = getattr(self, "_s_panel", None), self._fx_kind()
        if box is None or not box.winfo_exists() or not kind:
            return
        first = {key: _first(names) if isinstance(names, (tuple, Ticks)) else next(iter(names.values())) for _t, rows in kind[2] for key, _lab, names in rows}
        n = sum(v != first[k] for k, v in self._metal_now().items()) + sum(abs(v.get() - 1) > 0.03 for v in self.s_dials.values()) * (self.s_cat.get() in self._letter_cats())
        n += sum(self.s_looks[key].get() != next(iter(names)) for key, _lab, names in self._looks_of(getattr(self, "_s_style_keys", {}).get(self.s_style.get())) if key not in first)
        fits = self._fits() if self.s_style.get() not in getattr(self, "_s_style_keys", {}) or not self._s_style_keys[self.s_style.get()] else None
        text = f"{n} pick{'s are' if n > 1 else ' is'} on: every new design gets {'them' if n > 1 else 'it'}." if n else ""
        if fits:
            text += f" Only {len(fits)} of {len(batch.CATEGORIES[self.s_cat.get()][1].STYLES)} styles have that, the others stay away."
        box.note.configure(text=text)
        (box.note.pack if text else box.note.pack_forget)(**({"fill": "x", "padx": (0, 8), "pady": (0, 6), "after": box.top} if text else {}))

    def _metal_changed(self, _e=None):
        self._metal_label()
        self._b_later("_metal_go", 350)

    def _metal_go(self):
        now = self._metal_now()
        if now == getattr(self, "_s_metal_was", None):
            return
        self._s_metal_was = now
        fits = self._fits()
        if self._b_many() and fits and any(it["cur"]["style"] not in fits for it in self.b_items):      # the ones on the wall can't show it: others that can
            return self._b_restart()
        if self._b_many():
            return self._b_redraw(now)
        self._simple_opt_changed("same")

    def _metal_open(self):
        """The button of the options: the panel comes or goes."""
        self._panel_turn()

    # ------------------------------------------------------------- a brick build of the user's own
    def _own_build_box(self):
        """While its style is chosen: a button to bring in a build, and which one it is."""
        old = getattr(self, "_s_build_box", None)
        alive = bool(old is not None and old.winfo_exists())
        if getattr(self, "_s_style_keys", {}).get(self.s_style.get()) != "brick_own":
            if alive:
                old.destroy()
                self.s_extra.configure(height=1)
            return
        if not alive:
            old = self._s_build_box = ttk.Frame(self.s_extra)
            old.pack(fill="x", pady=(8, 0))
        for w in old.winfo_children():
            w.destroy()
        ttk.Button(old, text="🧱 Use your own build…", command=self._own_build_pick).pack(side="left")
        own = self.ui.get("own_build") or {}
        if own.get("key"):
            ttk.Label(old, text=f"✔ {own.get('name', 'build')[:28]}").pack(side="left", padx=(10, 4))
            ttk.Button(old, text="✕", width=3, command=lambda: self._own_build_set(None)).pack(side="left")
        else:
            ttk.Label(old, text="An LDraw file (.ldr, .mpd) from BrickLink Studio or LeoCAD.", style="Hint.TLabel").pack(side="left", padx=10)

    def _own_build_set(self, own):
        self.ui["own_build"] = own
        self._more_save()
        self._own_build_box()
        self._simple_keys_win_over_buttons()
        self._simple_next()

    def _own_build_pick(self):
        """Choose a file, see what the app made of it, give it a name, and use it."""
        import os
        from tkinter import filedialog, messagebox
        path = filedialog.askopenfilename(parent=self, title="Your brick build", filetypes=[("LDraw files", " ".join("*" + k for k in bricks3.KINDS)), ("All files", "*.*")])
        if not path:
            return
        try:
            got = bricks3.read(path)
        except (bricks3.NoBuild, OSError) as e:
            messagebox.showwarning("Your brick build", str(e), parent=self)
            return
        self._own_build_window(got, bricks3.clean(os.path.splitext(os.path.basename(path))[0]))

    def _own_build_window(self, got, name):
        win = tk.Toplevel(self)
        win.title("Your brick build")
        win.transient(self)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        n, out = len(got["pieces"]), sum(got["left"].values())
        ttk.Label(f, text=f"🧱 {n} piece{'s' if n != 1 else ''} read", style="Title.TLabel").pack(anchor="w")
        if out:
            some = ", ".join(sorted(got["left"], key=lambda k: -got["left"][k])[:6])
            ttk.Label(f, text=f"{out} left out, because the app can't draw them (figures, stickers and special parts): {some}{' …' if len(got['left']) > 6 else ''}", wraplength=460).pack(anchor="w", pady=(6, 0))
        if got["plain"]:
            ttk.Label(f, text=f"{got['plain']} with special shapes will be drawn as plain blocks.", wraplength=460).pack(anchor="w", pady=(6, 0))
        if got["set"]:
            ttk.Label(f, text="⚠ This file says it is a copy of a set from a shop. Don't sell designs made with it.", wraplength=460).pack(anchor="w", pady=(6, 0))
        row = ttk.Frame(f)
        row.pack(fill="x", pady=(12, 0))
        ttk.Label(row, text="What is it?").pack(side="left")
        v = tk.StringVar(value=name)
        e = ttk.Entry(row, textvariable=v, width=34)
        e.pack(side="left", padx=8)
        ttk.Label(f, text="This goes into the title: \"Lighthouse\", \"Red Tractor\".", style="Hint.TLabel").pack(anchor="w", pady=(4, 0))
        ttk.Label(f, text="Use builds that you made yourself, or may use for work you sell.", style="Hint.TLabel", wraplength=460).pack(anchor="w", pady=(8, 0))

        def go(_e=None):
            key, nm = bricks3.keep(got, v.get())
            win.destroy()
            self._own_build_set({"key": key, "name": nm})
        last = ttk.Frame(f)
        last.pack(fill="x", pady=(14, 0))
        ttk.Button(last, text="Use it", command=go).pack(side="right")
        ttk.Button(last, text="Cancel", command=win.destroy).pack(side="right", padx=8)
        e.bind("<Return>", go)
        e.focus_set()
        return win, go

    # ------------------------------------------------------------- a logo of the user's own
    def _own_logo_box(self):
        """While a style is chosen that can take one: a button to bring in a logo, and what it is."""
        style = getattr(self, "_s_style_keys", {}).get(self.s_style.get())
        old = getattr(self, "_s_logo_box", None)
        alive = bool(old is not None and old.winfo_exists())
        if style not in OWN_LOGO:
            if alive:
                old.destroy()
                self.s_extra.configure(height=1)
            return
        if not alive:
            old = self._s_logo_box = ttk.Frame(self.s_extra)
            old.pack(fill="x", pady=(8, 0))
        for w in old.winfo_children():
            w.destroy()
        ttk.Button(old, text="🖼 Use your own logo…", command=self._own_logo_pick).pack(side="left")
        own = self.ui.get("own_logo") or {}
        if own.get("key"):
            ttk.Label(old, text=f"✔ {own.get('name', 'logo')[:28]}").pack(side="left", padx=(10, 4))
            ttk.Button(old, text="✕", width=3, command=lambda: self._own_logo_set(None)).pack(side="left")
            if style.startswith(("bling_", "brick_")):                                    # (no thorns grow on these)
                return
            ttk.Label(old, text="Thorns", style="Hint.TLabel").pack(side="left", padx=(14, 6))
            v = tk.StringVar(value={"none": "None", "lots": "Lots"}.get(own.get("thorns"), "Some"))
            cb = ttk.Combobox(old, textvariable=v, values=["None", "Some", "Lots"], state="readonly", width=7)
            cb.pack(side="left")
            cb.bind("<<ComboboxSelected>>", lambda e: self._own_logo_set(dict(own, thorns=v.get().lower())))
        else:
            ttk.Label(old, text="SVG, PNG or JPG, in place of the word.", style="Hint.TLabel").pack(side="left", padx=10)

    def _own_logo_set(self, own):
        self.ui["own_logo"] = own
        self._more_save()
        self._own_logo_box()
        self._simple_keys_win_over_buttons()
        self._simple_next()

    def _own_logo_pick(self):
        """Choose a file, look at what the app sees in it, and use it."""
        from tkinter import filedialog, messagebox
        from PIL import Image, ImageDraw, ImageTk
        from vsg import ownlogo
        path = filedialog.askopenfilename(parent=self, title="Your logo", filetypes=[("Logos", " ".join("*" + k for k in ownlogo.KINDS)), ("All files", "*.*")])
        if not path:
            return
        win = tk.Toplevel(self)
        win.title("Your own logo")
        win.transient(self)
        f = ttk.Frame(win, padding=16)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text="🖼 This is the shape the app sees", style="Title.TLabel").pack(anchor="w")
        cv = tk.Canvas(f, width=560, height=340, highlightthickness=0, bg="#0B0B0E")
        cv.pack(pady=(10, 8))
        inside, thorn, got = tk.BooleanVar(value=False), tk.StringVar(value="Some"), {}

        def show(*_a):
            cv.delete("all")
            try:
                U = got[inside.get()] = got.get(inside.get()) or ownlogo.shape_of(path, inside.get())
            except (ownlogo.NoLogo, OSError) as e:
                cv.create_text(280, 170, text=str(e), width=480, fill="#e8e8e8", justify="center", font=("Segoe UI", 11))
                use.state(["disabled"])
                return
            use.state(["!disabled"])
            T = ownlogo.thorns(U, ["None", "Some", "Lots"].index(thorn.get()), 4)
            xs, ys = [x for r in T for x, _ in r], [y for r in T for _, y in r]
            k = min(1060 / max(1, max(xs) - min(xs)), 620 / max(1, max(ys) - min(ys)))
            im = Image.new("L", (1120, 680), 0)
            dx, dy = 560 - (max(xs) + min(xs)) / 2 * k, 340 - (max(ys) + min(ys)) / 2 * k
            import pyclipper as pc
            d = ImageDraw.Draw(im)
            for r in sorted(T, key=lambda r: -abs(pc.Area(r))):               # the large first: holes lie on what they are cut from
                d.polygon([(x * k + dx, y * k + dy) for x, y in r], fill=255 if pc.Orientation(r) else 0)
            got["ph"] = ImageTk.PhotoImage(im.resize((560, 340), Image.LANCZOS), master=win)
            cv.create_image(280, 170, image=got["ph"])

        def go():
            key, name = ownlogo.keep(path, inside.get())
            win.destroy()
            self._own_logo_set({"key": key, "name": name, "thorns": thorn.get().lower()})
        row = ttk.Frame(f)
        row.pack(fill="x")
        ttk.Checkbutton(row, text="Turn it round (use the inside, not the outline)", variable=inside, command=show).pack(side="left")
        cb = ttk.Combobox(row, textvariable=thorn, values=["None", "Some", "Lots"], state="readonly", width=7)
        cb.pack(side="right")
        cb.bind("<<ComboboxSelected>>", show)
        ttk.Label(row, text="Thorns", style="Hint.TLabel").pack(side="right", padx=6)
        ttk.Label(f, text="Use logos that are yours. Stock sites turn down designs with the logo or name of a brand or a band, also when it is changed.",
                  style="Hint.TLabel", wraplength=560).pack(anchor="w", pady=(10, 0))
        br = ttk.Frame(f)
        br.pack(fill="x", pady=(12, 0))
        use = ttk.Button(br, text="Use it", style="Accent.TButton", command=lambda: self._own_try(go, win, messagebox))
        use.pack(side="right")
        ttk.Button(br, text="Cancel", command=win.destroy).pack(side="right", padx=8)
        win.bind("<Escape>", lambda e: win.destroy())
        self._own_win = win
        show()

    @staticmethod
    def _own_try(go, win, messagebox):
        try:
            go()
        except (ValueError, OSError) as e:
            messagebox.showinfo("Your own logo", str(e), parent=win)

    # ------------------------------------------------------------- the panel: all that can be picked for a lettering, in one place
    @staticmethod
    def _letter_cats():
        from simple_ui import LETTERING, SLIDERS
        return {**LETTERING, **SLIDERS}

    def _dials_of(self, cat):
        """The sliders there are: in the underground every style has its own."""
        style = getattr(self, "_s_style_keys", {}).get(self.s_style.get()) or ""
        return underground.DIALS.get(style) or self._letter_cats().get(cat, ())

    def _panel_key(self):
        return "panel_open" if self.s_cat.get() in self._letter_cats() else "panel_any"

    def _roomy(self):
        return self.winfo_width() >= 1650

    def _panel_on(self):
        """Open or not, as it was left: for the letterings, and for all else. Where it would cover the categories it only comes when asked for."""
        key = self._panel_key()
        return self.s_cat.get() != VIDEO_ and bool(self.ui.get(key, key == "panel_open" or self._roomy()))

    def _panel_turn(self):
        from vsg import jobs
        self.ui[self._panel_key()] = not self._panel_on()
        jobs._save("ui.json", self.ui)
        self._panel_sync()
        self._simple_looks_box()
        self._metal_label()

    def _panel_sync(self):
        """Show it or put it away: beside the list of categories where there is room, else in its place."""
        from app import ScrollFrame
        old = getattr(self, "_s_panel", None)
        if old is not None:
            old.destroy()
        self._s_panel = None
        rows = getattr(self, "_s_dial_row", None)
        if rows is not None and rows.winfo_exists():
            rows.destroy()
        cat, on = self.s_cat.get(), self._panel_on()
        if not on:
            if not self.s_nav_box.winfo_ismapped():
                self.s_nav_box.pack(side="left", fill="y")
            if cat in self._letter_cats():
                self._dial_row(self.s_extra, cat)
            return
        roomy = self._roomy()
        if roomy:
            self.s_nav_box.pack(side="left", fill="y")
        else:
            self.s_nav_box.pack_forget()
        box = self._s_panel = ttk.Frame(self.s_left, padding=(14, 10, 4, 10))
        box.pack(side="left", fill="y")
        if not roomy:
            ttk.Button(box, text="‹  All categories", command=self._panel_turn).pack(fill="x", padx=(0, 8), pady=(0, 8))
        hd = ttk.Frame(box)
        hd.pack(fill="x", padx=(0, 8), pady=(0, 4))
        box.top, box.note = hd, ttk.Label(box, style="Accent.TLabel", wraplength=250, justify="left")
        ttk.Label(hd, text="PICK EVERYTHING", style="Caps.TLabel").pack(side="left")
        ttk.Button(hd, text="↺ Reset", command=self._panel_reset).pack(side="right")
        mine = ttk.Button(box, text="💾 My looks…", command=lambda: self._looks_pop(mine))
        mine.pack(fill="x", padx=(0, 8), pady=(0, 4))
        sf = ScrollFrame(box)
        sf.pack(fill="both", expand=True)
        sf.cv.configure(width=262, bg=ttk.Style().lookup("TFrame", "background") or ("#1c1c1c" if self.dark else "#fafafa"))
        box.body = ttk.Frame(sf.body, padding=(0, 0, 8, 0))
        box.body.pack(fill="both", expand=True)
        box.style = None
        self._panel_fill()
        self._metal_label()

    def _dial_row(self, into, cat):
        row = self._s_dial_row = ttk.Frame(into)
        row.names = self._dials_of(cat)
        row.pack(fill="x", pady=(6, 0))
        many = self._dials_of(cat)
        wide = len(many) if len(many) <= 8 else (len(many) + 1) // 2           # (many of them: in two rows)
        for i, (key, lab) in enumerate(many):
            self._simple_dial(row, i % wide, key, lab, 2 * (i // wide))

    def _panel_fill(self):
        """The rows of the panel for the chosen style; what a style doesn't have is grey."""
        box = getattr(self, "_s_panel", None)
        if box is None or not box.winfo_exists() or not self._panel_on():
            return
        style = getattr(self, "_s_style_keys", {}).get(self.s_style.get()) or ""
        if box.style == (self.s_cat.get(), style):
            return
        box.style = (self.s_cat.get(), style)
        f = box.body
        for w in f.winfo_children():
            w.destroy()
        f.columnconfigure(0, weight=1)
        r, kind = 0, self._fx_kind()
        said = set()

        def head(text, hint=""):
            nonlocal r
            ttk.Label(f, text=text, style="Accent.TLabel").grid(row=r, column=0, sticky="w", pady=(12 if r else 0, 2))
            r += 1
            if hint:
                ttk.Label(f, text=hint, style="Hint.TLabel", wraplength=240, justify="left").grid(row=r, column=0, sticky="w")
                r += 1

        def pick(var, lab, names, go, has=True):
            nonlocal r
            ttk.Label(f, text=lab, style="Hint.TLabel").grid(row=r, column=0, sticky="w", pady=(3, 0))
            cb = ttk.Combobox(f, textvariable=var, values=list(names), state="readonly" if has else "disabled", width=10)
            cb.grid(row=r + 1, column=0, sticky="ew")
            cb.bind("<<ComboboxSelected>>", go)
            r += 2

        def ticks(key, lab, names):
            nonlocal r
            ttk.Label(f, text=lab, style="Hint.TLabel").grid(row=r, column=0, sticky="w", pady=(3, 0))
            var, on = self.s_metal[key], {}

            def go():
                var.set(",".join(k for k, v in on.items() if v.get()))
                self._metal_changed()
            for i, (name, k) in enumerate(names.items()):
                on[k] = self.__dict__.setdefault("_s_ticks", {}).setdefault((key, k), None) or tk.BooleanVar()      # (kept: they must not be thrown away by another thread)
                self._s_ticks[key, k] = on[k]
                on[k].set(k in var.get().split(","))
                ttk.Checkbutton(f, text=name, variable=on[k], command=go).grid(row=r + 1 + i, column=0, sticky="w")
            r += 1 + len(names)

        def slide(key, lab, lo, hi, has=True):
            nonlocal r
            lb = ttk.Label(f, style="Hint.TLabel")
            lb.grid(row=r, column=0, sticky="w", pady=(4, 0))
            var = self.s_metal[key]

            def moved(_v=None, by_hand=True):
                if abs(var.get() - 1) < 0.04 and var.get() != 1:              # it catches at 100 %
                    var.set(1.0)
                lb.configure(text=f"{lab}  {max(1, min(60, 5 * var.get())) if key == 'fx_quality' else var.get() * 100:.0f}%")
                if by_hand:
                    self._metal_changed()
            sc = ttk.Scale(f, from_=lo, to=hi, variable=var, command=moved)
            sc.grid(row=r + 1, column=0, sticky="ew")
            if not has:
                sc.state(["disabled"])
            moved(by_hand=False)
            r += 2
        metal = kind[0] == "metal"
        balls, wet = metal or not style or style in HAS_BALLS, not style or style in HAS_BALLS + _LIQUID
        head("Colors", "Click a square to pick its color, right-click for a random one (?).")
        old = getattr(self, "_s_paint_row", None)
        if old is not None and old.winfo_exists() and not getattr(old, "panel", False):
            old.destroy()                                                     # the row on the page makes way
            self.s_extra.configure(height=1)
        q = self._s_paint_row = ttk.Frame(f)
        q.panel, q.rows, q.cells = True, self._paint_rows(), {}
        q.grid(row=r, column=0, sticky="ew", pady=(2, 0))
        for j, (part, lab, n) in enumerate(q.rows):
            ttk.Label(q, text=lab, style="Hint.TLabel").grid(row=j, column=0, sticky="w", padx=(0, 10), pady=2)
            for i in range(n):
                b = q.cells[part, i] = tk.Label(q, width=3, relief="solid", bd=1, cursor="hand2", font=("Segoe UI", 10))
                b.grid(row=j, column=1 + i, padx=(0, 3), pady=2)
                b.bind("<Button-1>", lambda e, p=part, i=i: self._paint_pick(p, i))
                b.bind("<Button-3>", lambda e, p=part, i=i: self._paint_set(p, i, ""))
        two = ttk.Frame(q)
        two.grid(row=len(q.rows), column=0, columnspan=9, sticky="w", pady=(4, 0))
        ttk.Button(two, text="🔀 Shuffle", command=self._paint_shuffle).pack(side="left", padx=(0, 6))
        ttk.Button(two, text="↺ Random", command=lambda: self.s_mood.set(ANY_COLORS_)).pack(side="left")
        self._paint_show()
        r += 1

        def own():
            more = [q for q in self._looks_of(style or None) if q[0] not in said]
            if more:
                head("Only this style" if metal else "This style")
            for key, lab, names in more:
                pick(self.s_looks[key], lab, names, lambda e: (self._metal_label(), self._simple_opt_changed("same")))

        def dials():
            nonlocal r
            for key, lab in self._dials_of(self.s_cat.get()):
                q = ttk.Frame(f)
                q.grid(row=r, column=0, sticky="ew", pady=(4, 0))
                self._simple_dial(q, 0, key, lab)
                r += 1
        from simple_ui import SLIDERS
        if self.s_cat.get() in SLIDERS:                                       # what makes the drawing comes before what is laid over it
            own()
            head("Sliders", "100% is as designed.")
            dials()
        elif not metal:
            own()
        for title, rows in sorted(kind[2], key=lambda q: q[0] != "Liquid") if style in _LIQUID else kind[2]:      # (what it is about comes first)
            of_balls, of_liquid = title.startswith("Balls"), title == "Liquid"
            rows = [q for q in rows if not (of_balls and not balls or of_liquid and style and style not in _LIQ_IN.get(q[0], _LIQUID) or q[0] == "ball_scale" and not balls or q[0] == "fx_balls" and not wet and kind[0] != "parts" or q[0] in _KNOB and not self._knob(q[0], style) or q[0].startswith("fx_") and not self._can_fx(style) or title == _TOP[0] and not self._can_top(style) or title == _BOLT[0] and kind[2] is not BRICK and not self._can_bolt(style))]
            said.update(q[0] for q in rows)
            if not rows:                                                      # this style has nothing of the kind
                continue
            head({"Size": "Size and shape"}.get(title, "👁 Eyeballs and balls" if of_balls else title), ("What you pick stays on for every new design until you press Reset." if of_balls else "" if style or not of_liquid else "What you pick here is only made in styles that have it.") if title != "Shapes and lines" or style else "Not every style follows all of these.")
            for key, lab, names in rows:
                if key == "fx_quality":
                    slide(key, lab, *names)
                    if kind[0] == "one" or kind[2] is BLOBS:
                        continue
                    ttk.Label(f, text="Or set every part yourself:", style="TLabel").grid(row=r, column=0, sticky="w", pady=(8, 0))
                    r += 1
                elif isinstance(names, tuple):
                    slide(key, lab, *names)
                elif isinstance(names, Ticks):
                    ticks(key, lab, names)
                else:
                    pick(self.s_metal[key], {"fx_balls": "Liquid" if style in _LIQUID else "Balls or liquid" if kind[0] == "metal" else lab}.get(key, lab), names, self._metal_changed)
            if any(q[0] == "fx_grain" for q in rows) and kind[0] not in ("metal", "bling") and kind[2] is not BLOBS and (elements_fx.can(style, self.s_cat.get()) if style else self._can_fx("")):
                ttk.Button(f, text="🎯 Effects on parts I pick…", command=self._part_help).grid(row=r, column=0, sticky="ew", pady=(10, 0))
                ttk.Label(f, text="Open a design and click any part of it: one shape, a whole piece, its layer or the background.", style="Hint.TLabel", wraplength=240, justify="left").grid(row=r + 1, column=0, sticky="w", pady=(2, 0))
                r += 2
        if self.s_cat.get() not in SLIDERS:
            dials()
        if metal:
            own()
        head("Tip", "Right-click a design and choose 🎯 Use this look: its effects and choices are copied here, and all new ones get them.")

    def _knob(self, key, style):
        """Does this slider change anything about the style (or about any style of the category)? See vsg/knobs.py."""
        from vsg import knobs
        cat, q = self.s_cat.get(), _KNOB[key]
        if style:
            cat = getattr(self, "_s_style_cats", {}).get(self.s_style.get()) or cat
            return q in knobs.of(cat, style)
        return cat not in batch.CATEGORIES or any(q in knobs.of(cat, k) for k in batch.CATEGORIES[cat][1].STYLES)

    def _can_top(self, style):
        cat = self.s_cat.get()
        if style:
            cat = getattr(self, "_s_style_cats", {}).get(self.s_style.get()) or cat
        return cat not in batch.CATEGORIES or geoart110.can_top(batch.CATEGORIES[cat][1].__name__, style or None)

    def _can_bolt(self, style):
        cat = self.s_cat.get()
        if style:
            cat = getattr(self, "_s_style_cats", {}).get(self.s_style.get()) or cat
        return cat not in batch.CATEGORIES or bolts.can(batch.CATEGORIES[cat][1].__name__, style or None)

    def _can_fx(self, style):
        """Effects go on almost anything: not on flags, and not on tiles, which have to go on at their edges, or icons."""
        cat = self.s_cat.get()
        if style:
            cat = getattr(self, "_s_style_cats", {}).get(self.s_style.get()) or cat
        kind, mod = batch.CATEGORIES.get(cat, ("", None))
        return cat in self._letter_cats() or cat != "Flags of the world" and kind not in ("pattern", "icons") and (not style or press.takes(style) and "seamless" not in mod.STYLES[style].lower())

    def _panel_reset(self):
        """All of it back to chance."""
        self._metal_from({})
        for key, _lab, names in self._looks_of(getattr(self, "_s_style_keys", {}).get(self.s_style.get())):
            self.s_looks[key].set(next(iter(names)))
        for v in self.s_dials.values():
            v.set(1.0)
        self._look_done()
        self._b_restart() if self._b_many() else self._simple_next()

    def _look_done(self):
        """The choices were set all at once: tell the sliders and remember that nothing is waiting."""
        self._s_metal_was, self._s_dials_was = self._metal_now(), {k: round(v.get(), 2) for k, v in self.s_dials.items()}
        box = getattr(self, "_s_panel", None)
        if box is not None and box.winfo_exists():
            box.style = None
            self._panel_fill()
        else:
            for show in getattr(self, "_s_dial_show", {}).values():
                try:
                    show()
                except tk.TclError:
                    pass
        self._metal_label()

    def _fits(self):
        """The metal styles that have what was picked, or None when all do."""
        if self.s_cat.get() != "Metal band logos":
            return None
        now, out = self._metal_now(), None
        if now["bling_on"] != "none":
            return sorted(sway.SOLID)
        if any(now[k] != "auto" for k in ("ball_kind", "ball_move", "ball_many")) or now["ball_scale"] != 1.0:
            out = None if now["ball_kind"] in ("auto", "eye") else [k for k in batch.CATEGORIES["Metal band logos"][1].STYLES if k != "dot_eyes"]
        if now["fx_balls"] != "none":
            out = out or list(HAS_BALLS + _LIQUID)
        if now["fx_codec"] in ("balls", "turn") and now["ride"] != "always":
            out = out or list(HAS_BALLS + _LIQUID)
        if now["fx_pool"] and now["fx_on"] == "balls":
            out = out or list(HAS_BALLS + _LIQUID)
        wet = None
        for key, _lab, names in _LIQ:
            if now[key] != (1.0 if isinstance(names, tuple) else next(iter(names.values()))):
                wet = [k for k in (wet or HAS_BALLS + _LIQUID) if k in _LIQ_IN.get(key, _LIQUID)]
        if wet:
            out = [k for k in out or wet if k in wet] or list(out) + wet
        return out

    def _look_of(self, c):
        """The settings of a design with what it chose by itself filled in."""
        p, made = dict(c["s"]["params"]), c.get("made") or {}
        for k in ("fx_all", "fx_logo", "fx_balls", "fx_page"):
            p[k] = made.get(k, "none" if p.get(k) in (None, "auto", "random", "mix") else p[k])
        p["fx_pool"], p["fx_on"] = "", "auto"                                 # (told part by part now)
        for k, v in made.items():
            if k == "fx_grain" or p.get(k, "auto") in ("auto", "random", "mix"):
                p[k] = v
        return p

    def _look_show(self, c, full=False):
        """Set all choices to those of a design. full: also what it chose by chance."""
        p = self._look_of(c) if full else c["s"]["params"]
        self._looks_from(c["style"], p)
        if self._fx_kind():
            self._metal_from(p)
        if self.s_cat.get() in self._letter_cats():
            for k, v in self.s_dials.items():
                v.set(p.get(k, 1.0))
        self._look_done()

    def _use_look(self, c):
        """Every new design gets the style, the effects and all other choices of this one."""
        if not c:
            return
        s = c["s"]
        if self.b_focus:
            self._b_unfocus()
        self._like_end()
        if self.s_cat.get() != s["category"]:
            self._find_end()
            self.s_cat.set(s["category"])
            self.ui["simple_cat"] = s["category"]
            self._simple_mark()
            self._simple_cat_options()
        self._b_pick_option(self.s_style, self._s_style_keys, c["style"])
        self._look_show(c, True)
        self._simple_looks_box()
        self.b_view = "many"
        self._b_still()
        self._b_show()
        self.update_idletasks()
        self._b_restart()
        self.status.configure(text="All new designs are made with this look. Change any part of it in the options, or press ↺ Reset")

    # ------------------------------------------------------------- more like this one
    def _more_like(self, c=None):
        """A wall of designs in the same style that come closest to this one: the same kind of layout, other details."""
        from vsg import find
        if c is None:
            it = next((q for q in self.b_items if q["id"] == self.b_hover), None) if self._b_many() else None
            c = it["cur"] if it else None if self._b_many() else self.s_cur
        if not c:
            self.status.configure(text="Point at a design first, then press M for more like it")
            return
        s = c["s"]
        back = {"cat": self.s_cat.get(), "opts": [v.get() for v in self._b_vars()], "view": self.b_view}
        if self.b_focus:
            back = dict(cat=self.b_focus["cat"], opts=self.b_focus["opts"], view=self.b_focus["from"])
            self.b_focus = None
            self._b_still()
        if self.s_like:
            back = self.s_like["back"]
        self._find_end()
        self.s_cat.set(s["category"])
        self._simple_mark()
        self._simple_cat_options()
        self._b_pick_option(self.s_style, self._s_style_keys, c["style"])
        self._look_show(c)
        self._b_set_ratio(s)
        self.s_like = {"back": back, "id": f"{c['style']}|{c['seed']}|{s['params'].get('color_seed')}", "s": s, "season": c.get("season"),
                       "must": find.likeness(c["meta"], c["img"], c["seed"])}
        self.b_view = "many"
        self.s_find_x.state(["!disabled"])
        self._find_say(f"More like “{self._simple_meta(c).get('title', '')[:38]}…”")
        self.s_head_hint.configure(text="close variations of the design you picked")
        self._b_still()
        self._b_show()
        self.update_idletasks()
        self._b_restart()

    def _more_colors(self, c=None):
        """Go on with other designs of what is being browsed, all of them in the colors of this one."""
        if c is None:
            it = next((q for q in self.b_items if q["id"] == self.b_hover), None) if self._b_many() else None
            c = it["cur"] if it else None if self._b_many() else self.s_cur
        if not c:
            self.status.configure(text="Point at a design first, then press X for more with its colors")
            return
        from vsg import jobs
        got = picks.of_picture(c["img"])
        own = {"back": (got["back"] + [""] * 4)[:4], "page": got.get("page", [""]), "logo": got["logo"], "liquid": got["liquid"], "all": True}
        if self.b_focus:                                                      # it was opened from the wall: back there
            self._b_unfocus()
            self._b_show()
        self.ui["own_colors"] = own
        jobs._save("ui.json", self.ui)
        if self.s_mood.get() != OWN_COLORS:
            self._s_busy_opts = True                                          # (this starts new ones once, below)
            self.s_mood.set(OWN_COLORS)
            self._s_busy_opts = False
        self._paint_box()
        self._paint_show()
        if self._b_many():
            self._b_restart()
        else:
            self._simple_next()
        self.status.configure(text="Every new design has these colors now. Set Colors back to “Any colors” to stop")

    def _like_job(self, s):
        """The settings of one more design like that one."""
        k = self.s_like
        p = dict(k["s"]["params"])
        p.pop("color_seed", None)
        p.pop("fx_e_own", None)                                               # (parts picked by hand are those of that design)
        kind = self._fx_kind(s["category"], s["styles"][0])
        for key in [q[0] for q in self._looks_of(s["styles"][0])] + [q[0] for _t, rows in (kind[2] if kind else ()) for q in rows] + (list(self.s_dials) if s["category"] in self._letter_cats() else []):
            p[key] = s["params"][key]                                         # what is picked by hand counts here too
        return dict(s, params=p, mood=s["mood"] if s["mood"] != "random" else k["s"]["mood"], season=s["season"] or k["s"]["season"], must=k["must"])

    def _like_end(self, back=False):
        k, self.s_like = self.s_like, None
        if not k or not back:
            return
        self.s_cat.set(k["back"]["cat"])
        self._simple_mark()
        self._simple_cat_options()
        self._s_busy_opts = True
        for v, old in zip(self._b_vars(), k["back"]["opts"]):
            v.set(old)
        self._s_busy_opts = False
        self.b_view = k["back"]["view"]
        self._b_still()
        self._b_show()
