"""The phone swipe page's side of the design code (runs in the browser through Pyodide): list the categories and
styles, and draw one design as SVG with what's needed to rebuild it later on the PC."""
import json

from . import batch, find, groups, palettes, shuffle
from .export import to_svg


# "Anything" in wallpaper mode: the categories that fill a tall screen well. None = every style but those in NOT_WALL
WALL = {
    "Retro 3D & dither": None, "Modern abstract backgrounds": None, "Abstract backgrounds": None, "Seamless patterns": None,
    "Tech & digital": None, "Retro & love": None, "Abstract face art": None, "Pop graffiti figures": None, "Textures": None,
    "Botanical": None, "Mandalas & geometric": None, "Isometric": None, "Kids": None, "Music": None, "Travel & summer": None,
    "Food & drink": None, "Fantasy & treasure maps": None, "Holiday scenes": None, "Valentine's Day": None,
    "Retro posters": ["y2k", "vaporwave", "grainy", "psychedelic", "travel_poster", "psy_finance", "psy_tech", "psy_gaming", "psy_food",
                      "psy_eco", "psy_space", "psy_music", "psy_travel", "psy_love", "halftone_sunset", "woodblock", "y2k_promo",
                      "stadium_collage", "gig", "hand_poster"],
    "AI & futuristic": ["neural", "chip", "robot", "ai_spire", "money_stream", "data_fan", "neuro_wearables", "year_circuit", "glitch_screen", "hand_ai"],
    "Cybersecurity": ["binary", "hexgrid", "securenet", "binary_lock", "binary_shape", "malware_room", "flag_code", "cyber_globe", "key_grid", "hand_scan"],
    "Medical & science": ["dna", "cells", "atom", "formulas", "lab"],
    "Sports & fitness": ["track", "fitness", "stadium_bg", "sport_pattern", "sport_spotlight", "stadium_city", "bracket_pitch",
                         "lowpoly_rays", "racing_flags", "varsity_patches"],
    "Christmas": ["xmas_baubles", "xmas_gold_glitter", "xmas_branch_frame", "xmas_forest", "xmas_trees", "xmas_village", "knit_sweater",
                  "gingerbread_dance", "nye_cheers", "candy_canes"],
    "Character styles": ["walking_crowd", "concert_crowd", "crowd_busts", "riso_people", "halftone_people", "hat_profile", "shades_portrait",
                         "arc_hair", "long_limbs", "vivid_set"],
    "World cultures": ["islamic", "papel", "rangoli", "asanoha", "cny_modern"],
    "Kawaii": ["kawaii_themes"], "Eco & green energy": ["energy", "doodles", "leafframe"], "Zodiac & astrology": ["zodiac_wheel", "zodiac_set", "hand_palm"], "Beauty & spa": ["hand_spa"],
    "Video games": ["controllers", "arcade", "iso_game_level"], "Casino & games": ["roulette_wheel", "casino_pattern", "pool_table", "chess_pattern"],
    "Graffiti writing": None,
    "Underground": None,
    "Bling lettering": None,
    "Glitter graphics (2000s)": None,
    "Gangster glitter": None,
    "Holographic foil": None,
    "Spring holidays": ["mardi_gras", "shamrocks", "game_day", "easter_eggs"],
}
# styles in those categories that are sheets, screens or signs rather than pictures: only when picked by name
NOT_WALL = {"geo_swatches", "cloud", "code", "devices", "website", "hands_tech", "laptop_code", "outline_tech", "hud_set",
            "y2k_windows", "os_desktop", "os_frame", "os_kit", "server_aisle", "mech_drawing", "raised_hands", "loveletters",
            "neon_sign", "splitflap", "filmleader", "colorbars", "hands_unity", "pop_frame", "neo_brutal_subjects", "glass",
            "love_set", "icon_set", "tech_devices", "growth", "fintech_phone", "phone_apps", "trading_desk", "music_notes_pack", "signal"}


def catalog():
    out = []
    head = {c: h for h, L in groups.sections() for c in L}
    for name in head:
        _kind, mod = batch.CATEGORIES[name]
        out.append({"name": name, "section": head[name], "wall": name in WALL, "styles": [[k, v, groups.of(name, k, v)] for k, v in mod.STYLES.items() if k != "festive" and k not in batch.ASKED_ONLY and k not in batch.PC_ONLY], "groups": groups.names(name)})
        if name == "Underground":
            out[-1]["heads"] = _heads(mod)
    return json.dumps(out)


def _heads(mod):
    """The 3D heads' choices for the phone page: {"modes": [[style, its name, setting, {value: name}], ...], "more": [[setting, name, {value: name}], ...]}."""
    rows = {st: {k: names for k, _label, names in rows} for sts, rows in mod.OPTIONS for st in sts}
    return {"modes": [[st, mod.STYLES[st].split(" (")[0], k, rows[st][k]] for st, k in HEADS],
            "more": [[k, label, rows["head_wild"][k]] for k, label in (("ug_glasses", "Glasses"), ("ug_grown", "Hair and beard"), ("ug_view", "Turned"), ("ug_neck", "Neck"))]}


SEEN = []            # what "Anything" and "Any style" have shown, so they keep bringing something else


# styles that draw a typed word (the same as in simple_ui.py)
WORDY = ("bling_love", "bling_loveair", "bling_lovefoil", "bling_holo", "bling_holonumber", "bling_holohalloween", "bling_holoxmas", "bling_holoeaster", "bling_holoparty", "bling_holospace", "bling_holozodiac", "bling_hologadgets", "bling_holoshapes", "bling_hololucky", "bling_holozoo", "bling_holosea", "rb_word", "brick_letters", "brick_drift", "brick_volt", "brick_fire", "brick_surge", "brick_orbit", "brick_isles", "brick_echo", "brick_burst", "brick_skyline", "brick_train", "brick_sea", "brick_rows", "brick_balloons", "brick_cake", "brick_bloom", "brick_parade", "brick_fireworks", "toy_plush", "toy_treats", "toy_domino", "toy_beads", "toy_pegs", "toy_balls", "toy_cubes", "brick_sign", "grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes", "ink_words", "whirl_worlds", "glow_word", "linked_letters", "love_phantom", "luck_phantom", "egg_phantom", "phantom_motion", "tiny_signs", "lava_poster", "type_space", "sticker_words", "hidden_lines", "filled_letters", "foil_cone", "love_foil", "luck_foil", "party_letters", "foil_letters", "word_wall", "letter_blocks", "word_town", "echo_wire", "echo_warp", "echo_grain", "echo_heads", "echo_forms", "echo_clowns", "echo_hands", "echo_fruit", "echo_beasts", "echo_snacks", "echo_eyes", "echo_love", "echo_bots", "echo_luck", "brutal_love", "brutal_luck", "word_arrows", "echo_aliens", "signal_sheet", "signal_cmyk", "last_warning", "blob_type", "lava_type")
HEADS = (("head_wild", "ug_wild"), ("head_odd", "ug_odd"), ("head_dream", "ug_dream"), ("head_trip", "ug_trip"), ("head_flow", "ug_flow"), ("head_forms", "ug_made"), ("head_many", "ug_many"))      # the 3D heads and the setting that says which kind
EDITABLE = {"ug_hand", "ug_side", "ug_who", "ug_gesture", "ug_wild", "ug_odd", "ug_dream", "ug_trip", "ug_flow", "ug_made", "ug_many", "ug_glasses", "ug_grown", "ug_view", "ug_neck", "picks", "scale", "density", "stroke", "variation", "color_seed", "background", "bg_color", "custom_palette", "max_colors", "spectrum", "repeats",
            "people_faces", "countries", "word", "finish", "lt_spikes", "lt_wings", "lt_weight", "lt_drips", "lt_wild", "ug_bleed", "ug_curl", "ug_grit",
            "bd_edge", "bd_space", "bd_slant", "bd_cut", "bd_fire", "bd_grain", "bd_glow", "bd_ray"}


def _styles(cat, wall):
    mod = batch.CATEGORIES[cat][1]
    styles = [k for k in mod.STYLES if k != "festive" and k in mod.GENERATORS and k not in batch.ASKED_ONLY and k not in batch.PC_ONLY]
    if wall and cat in WALL:
        styles = [k for k in styles if (k in WALL[cat] if WALL[cat] else k not in NOT_WALL)] or styles
    return styles


FOUND = {}


def _found(query, wall):
    """The styles for a search. In wallpaper mode those that suit a tall screen, unless there are too few of them."""
    k = (str(query).strip().lower()[:60], bool(wall))
    if k not in FOUND:
        got = find.search(k[0], {c: _styles(c, True) for c in WALL if c in batch.CATEGORIES}) if wall else None
        if not got or got["n"] < 3:
            got = find.search(k[0], {c: _styles(c, False) for c in batch.CATEGORIES})
        FOUND[k] = got
    return FOUND[k]


def look(query, wall=False):
    """Before a search starts: how many styles fit, and other words to try if none do."""
    got = _found(query, wall)
    return json.dumps({"n": got["n"], "words": got["words"], "close": got["close"]})


def make(category, style, seed, weights_json="{}", turn=0.0, tilt=1.0, params_json="{}", mood="random", W=0, H=0, wall=False, seen_json="", query=""):
    """weights: {"category|style": weight} learned from the phone's own ratings. turn / tilt: the view of
    isometric scenes (0 / 1 = classic). params: the phone editor's settings (scale, density, colors...).
    query: only styles that fit these words (no category or style asked for).
    seen_json: what this phone was shown before, ["category|style", ...] (only read once, for the first design).
    W, H: the artboard (0 = the category's own). wall: wallpaper mode (suitable categories, phone-sized patterns)."""
    from . import iso
    seed = int(seed)
    weights = json.loads(weights_json or "{}")
    picked = not (category in batch.CATEGORIES and style in batch.CATEGORIES[category][1].GENERATORS)
    got = None
    if picked:
        if not SEEN and seen_json:
            SEEN.extend(shuffle.load(json.loads(seen_json)))
        cats = [category] if category in batch.CATEGORIES else [c for c in WALL if c in batch.CATEGORIES] if wall else list(batch.CATEGORIES)
        rw = {tuple(k.split("|", 1)): v for k, v in weights.items()}
        got = _found(query, wall) if query and category not in batch.CATEGORIES else None
        if got and got["n"]:
            cat, st = shuffle.pick(got["pools"], SEEN, {k: f * rw.get(k, 1.0) for k, f in got["weights"].items()})
        else:
            pools = {c: [s for s in _styles(c, wall) if not batch.is_icon(c, s)] for c in cats}        # (icons are on hold)
            if style.startswith("@"):                                        # "@Op art": any style of that group
                pools = {c: groups.cut(c, style[1:], L) or L for c, L in pools.items()}
            cat, st = shuffle.pick({c: L for c, L in pools.items() if L} or {c: _styles(c, wall) for c in cats}, SEEN, rw)
        shuffle.remember(SEEN, cat, st)
    else:
        cat, st = category, style
    kind, mod = batch.CATEGORIES[cat]
    if not (W and H):
        W, H = batch.SIZES[kind][0][1:]
    W, H = int(W), int(H)
    before = iso.SCENES[0]
    edits = {k: v for k, v in json.loads(params_json or "{}").items() if k in EDITABLE or find.is_option(k)}
    if cat not in ("Metal band logos", "Graffiti writing", "Bling lettering", "Glitter graphics (2000s)", "Gangster glitter") and st not in WORDY:
        edits.pop("word", None)
    if "word" in edits:
        edits["word"] = str(edits["word"]).strip()[:40]
    if wall and kind == "pattern":
        edits.setdefault("repeats", 1)               # one tile across: motifs big enough to see on a phone
    if picked and got and got.get("countries"):
        edits["countries"] = got["countries"]           # a place was searched: only its flag
    words = got["words"] if picked and got and got["n"] and not got.get("countries") else ()
    edits = find.dress(cat, st, words, edits, seed)        # "hand": of what this style can show, the hand
    rp = dict(edits)
    if float(turn) or float(tilt) != 1.0:
        rp.update(iso_turn=float(turn), iso_tilt=float(tilt))
    mood = mood if mood in palettes.MOODS else "random"
    doc, info, meta, seed = find.make_one(mod, cat, st, seed, W, H, mood, None, rp, words, 6)
    is3d = iso.SCENES[0] > before and st != "hacked_chip" and not st.startswith("chip_")      # the chips pick their own angles
    return json.dumps({"svg": to_svg(doc), "category": cat, "style": st, "label": mod.STYLES.get(st, st), "seed": seed,
                       "W": W, "H": H, "mood": mood, "color_seed": int(edits.get("color_seed") or 0), "params": edits, "title": meta.get("title", ""),
                       "colors": [c for c in [info.get("bg")] + list(info.get("colors") or []) if isinstance(c, str)][:6], "is3d": is3d, "picked": picked,
                       "iso_turn": float(turn), "iso_tilt": float(tilt)})
