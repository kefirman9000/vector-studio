"""Palette follow-through for designs that pick their own colours. Some generators use fixed colour schemes (a
certificate's navy and gold, a poster's own set), so choosing another palette or re-rolling colours changed little.
For those styles the finished design is turned toward the chosen palette: every coloured fill and stroke is rotated
round the colour wheel by the same angle (so the design's own colour relationships stay), and its saturation is
pulled a little toward the palette's. Greys, whites and blacks are left alone.

It runs always when the user picked a mood or re-rolled colours, and on some designs otherwise, for variety. Styles
whose colours carry meaning (real objects, maps, up/down trading colours, nature) are never recoloured."""
import colorsys
import math

from .core import luminance

FIXED = {'abc_chart', 'abc_flashcards', 'advent', 'arcade', 'asanoha', 'aurora', 'award_badges', 'blocks', 'blueprint', 'boho_shapes',
         'budget', 'candle_labels', 'card_christmas', 'card_graduation', 'card_lunar', 'card_mothers', 'card_set', 'card_spring',
         'card_stpatricks', 'card_valentine', 'certificate', 'chalkboard', 'cleaning', 'club', 'coffee_bag', 'constellation_poster',
         'count_and_write', 'crest', 'd_beauty', 'd_fitness', 'd_gaming', 'd_hearts', 'd_kawaii', 'd_music', 'd_school',
         'd_sports', 'd_tools', 'd_travel', 'daily', 'deco_frames', 'dither', 'diwali', 'emotions', 'festive', 'flow_lines',
         'fluid_waves', 'gig', 'glass', 'glossy_hearts', 'gradient_orbs', 'grid_warp', 'grocery', 'groovy', 'habit', 'halftone',
         'hanukkah', 'hearts', 'hero_3d', 'hex_tech', 'highlight_covers', 'icons_3d', 'islamic', 'iso_game_level', 'jar_labels',
         'kawaii_themes', 'laurels', 'lent', 'letter_tracing', 'lineup', 'liquid_blobs', 'logo_marks', 'loveletters', 'lunar_goat',
         'lunar_new_year', 'luxury_invite', 'marble', 'math_practice', 'maze', 'meal', 'meal_prep', 'mesh_gradient', 'monogram',
         'moon', 'neon_shapes', 'number_tracing', 'op_art', 'papel', 'paper_cut', 'pills', 'pixels', 'ramadan', 'rangoli', 'reading',
         'recipe_cards', 'retro_bands', 'riso', 'sacred_geometry', 'save_the_date', 'shape_tracing', 'shapes_3d', 'soap_wraps', 
         'speckle', 'spiral_swirl', 'supplies', 'swiss', 'todo', 'tossed', 'truchet', 'tunnel', 'vaporwave', 'vintage_emblems',
         'voronoi_cells', 'water', 'wedding_invitation', 'wedding_suite', 'weekly', 'wire_shape', 'workout', 'y2k', 'zodiac_set',
         'zodiac_wheel', 'tax_folder', 'warehouse', 'trophies', 'medals', 'winner_emblem', 'tools', 'line_waves'}


# Styles that draw their own colours and so ignored 🎨 New colors and the Colors choice. They follow the palette too
# now, but only so far as their colours don't carry meaning; the value says what stays as it is:
#   ""        everything turns
#   "rg"      reds and greens stay (up / down in trading)
#   "nature"  greens and browns stay (leaves, grass, wood, coffee, parchment)
#   "gold"    oranges and golds stay (bitcoin, gold coins)
#   "skin"    skin tones stay
#   "bg"      only the background and the greys / whites turn (fruit, sports balls, planets keep their real colours)
_RG = "trading_app ticker_board candle_patterns chart_patterns heatmap depth_chart trading_desk bull_bear screen_chart " \
      "holo_trading ai_trading_iso"
_NATURE = "branches arch monstera wildflowers leafframe planet energy coffee d_coffee vintage fantasy_map treasure_map " \
          "sports_field field_set farm money_rain d_money track"
_GOLD = "crypto_coin chip_bitcoin d_crypto crypto_3d"
_BG = "fruits d_fruit balls solar_system fastfood sweets doodles d_food d_sweets spa makeup"   # real objects: food keeps its colours
_ALL = "cloud_datacenter laptop_code outline_tech data_city glow_circuits swirl_arcs flow_streams dot_helix hud_rings " \
       "particle_mesh dot_torus dot_sphere dot_wave dot_vortex glow_globe iso_pillars iso_growth blockchain_iso outline_finance glass_bank chip_finance digital_chain " \
       "alert_windows hacked_chip chip_secure binary_lock binary_shape password_screen malware_room cyber_globe key_grid " \
       "adult_laptop chip_ai ink_concept formulas subway citymap locator locator3d blackfriday cybermonday vinyl " \
       "construction neon_sign hospital iso_track iso_construction iso_balloons iso_christmas iso_halloween tech_devices " \
       "town_blocks month houndstooth leopard cow zebra certificate_plus mandala balloons"
_SKIN = "clown_robot robot_teardown pool_day robe_figure pop_lounge face_duet portrait_tiles vivid_set ink_bust big_prop avatars empty_state people_pattern office_set conversation people_frames " \
        "pixel_people chibi_people hat_profile shades_portrait arc_hair long_limbs geometric cubist double floral"
_ALL += " coderain y2k_windows mech_drawing neuro_wearables year_loading year_circuit tech_banner glitch_screen guilloche celtic penrose " \
        "fractal moire harmonograph grainy psychedelic swiss_grid travel_poster halftone_sunset y2k_promo collage riso_shapes mid_century " \
        "organic_cutouts chevrons fade_shapes tint_shapes marbling substrate inkblot neo_brutal origami neo_brutal_subjects topo_lines pop_frame " \
        "hud_sphere wire_globe light_burst plexus_flat hex_globe humanoid"
AUTO = {}
REMAP = set((_SKIN + " " + _ALL[_ALL.index(" coderain"):]).split())      # coloured by remap(), not by turning the hues
# mixes of exact inks or light (CMYK, RGB) and full rainbows: turned round they'd stop being what they are
INKS = {"ink_grid", "tube_inks", "clown_cmyk", "melt_cmyk", "dither_overprint", "overprint_flat", "overprint_halftone", "overprint_grain", "cmy_dots", "rgb_split", "type_overprint", "iso_cmyk", "cmyk_forms", "cmyk_blobs", "petal_inks",
        "spectrum_burst", "op_warp", "op_iso", "op_iso_room", "op_iso_field", "op_mosaic", "op_iso_tumble", "op_iso_columns", "op_collage"}


def _late():
    """Whole categories that draw their own colours (asked for on first use, once every module is loaded)."""
    from . import logos, retro3d
    for mod in (retro3d, logos):
        for n in mod.STYLES:
            if n not in INKS and n not in FIXED:
                AUTO.setdefault(n, "")
                REMAP.add(n)


for _mode, _names in (("", _ALL), ("rg", _RG), ("nature", _NATURE), ("gold", _GOLD), ("skin", _SKIN), ("bg", _BG)):
    for _n in _names.split():
        AUTO[_n] = _mode
# real flags: their colours are the point, so they never change
NEVER = {"flag_code", "rangoli", "retro_bands", "lunar_goat", "card_lunar"}   # rangoli: marigold, diya flames and its six real colour sets


def _kept(hsv, mode):
    h, s, v = hsv
    if mode == "rg":
        return h < 0.04 or h > 0.93 or 0.22 < h < 0.48
    if mode == "nature":
        return 0.17 < h < 0.48 or (0.02 < h < 0.13 and v < 0.75)
    if mode == "skin":
        return 0.025 < h < 0.09 and 0.12 < s < 0.67
    if mode == "gold":
        return 0.04 < h < 0.16
    return False


def _hsv(c):
    c = c.lstrip("#")
    if len(c) != 6:
        return None
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return colorsys.rgb_to_hsv(r, g, b)


def _hex(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def _target(pal, seed=0):
    """One of the palette's colourful colours (which one depends on the palette, so different palettes land on
    different hues)."""
    import random
    cands = [h for h in (_hsv(c) for c in pal.colors) if h and h[1] > 0.25 and h[2] > 0.2]
    if not cands:
        return None
    import zlib
    # zlib.crc32, not hash(): Python's string hash changes every run, so the same design came out in different colours
    r = random.Random(zlib.crc32(f"{pal.name}|{seed}".encode()))
    return r.choice(cands)


def _lch(c):
    """Lightness, strength and hue the way the eye sees them (OKLCH)."""
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    l = (0.4122214708 * v[0] + 0.5363325363 * v[1] + 0.0514459929 * v[2]) ** (1 / 3)
    m = (0.2119034982 * v[0] + 0.6806995451 * v[1] + 0.1073969566 * v[2]) ** (1 / 3)
    s = (0.0883024619 * v[0] + 0.2817188376 * v[1] + 0.6299787005 * v[2]) ** (1 / 3)
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    b = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, math.hypot(a, b), math.atan2(b, a) % math.tau


def _from_lch(L, C, h):
    L = max(0.0, min(1.0, L))

    def rgb(C):
        a, b = C * math.cos(h), C * math.sin(h)
        l, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
        return 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    ok = lambda v: all(-0.002 <= x <= 1.002 for x in v)
    v = rgb(C)
    if not ok(v):                                                             # as strong as the screen can show it
        lo, hi = 0.0, C
        for _ in range(14):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ok(rgb(mid)) else (lo, mid)
        v = rgb(lo)
    v = [max(0.0, min(1.0, x)) for x in v]
    return "#%02X%02X%02X" % tuple(round(255 * (12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)) for x in v)


def lively(pal):
    """At least two clearly coloured colours."""
    return sum(_lch(c)[1] > 0.07 for c in pal.colors) >= 2


# designs that never followed the Colors choice but look good in Valentine colours
LOVE_TOO = set("psy_love psy_food groovy_smileys rainbow_arches retro_sunset hands_unity harlequin celestial mushrooms ribbons gift_bows gift_pile street_houses bubble_alphabet "
               "line_florals boho_prints deco_fans disco_ball iso_gifts iso_birthday kiss oneline op_strata boho".split())


def _warm(c):
    """The near-greys and leftovers of a design in Valentine colours: cold greys turn blush, olive turns red."""
    if not (isinstance(c, str) and len(c) == 7):
        return c
    L, C, h = _lch(c)
    d = math.degrees(h)
    if C < 0.006:
        return c
    if C < 0.035:
        return _from_lch(L + (0.95 - L) * 0.4, 0.045, math.radians(12)) if 0.4 < L < 0.9 else _from_lch(L, C, math.radians(12))
    if 62 < d < 300 and L < 0.72:
        return _from_lch(L, C, math.radians(24))
    if 100 < d < 330:
        return _from_lch(L, C, math.radians(82 if d < 140 else 355))
    return c


def _valentine(use, lch, keep, hist, pal, rng):
    """Every hue of a design becomes one real colour of the palette, with that colour's own lightness: deep burgundy, red, pink,
    blush, cream or gold. Shades inside a hue stay lighter or darker than each other, so gradients and shading still read."""
    lab = lambda q: (q[0] * 1.5, q[1] * math.cos(q[2]), q[1] * math.sin(q[2]))
    goal = [_lch(c) for c in dict.fromkeys([pal.bg] + list(pal.colors))]
    gap = lambda a, b: abs((a - b + 18) % 36 - 18)
    tops = []
    for i in sorted(range(36), key=lambda q: -hist[q]):
        if hist[i] > 0.03 * sum(hist) and all(gap(i, t) >= 2 for t in tops) and len(tops) < 6:
            tops.append(i)
    first = [g for g in goal if g[1] > 0.1] or goal
    picked = [rng.choice(first)]
    while len(picked) < min(len(tops), len(goal)):
        picked.append(max((g for g in goal if g not in picked), key=lambda g: min(math.dist(lab(g), lab(q)) for q in picked)))
    mids = []
    for t in tops:
        near = [(lch[c][0], n ** 0.6) for c, n in use.items() if c not in keep and min(tops, key=lambda q: gap(int(lch[c][2] / math.tau * 36) % 36, q)) == t]
        mids.append(sum(a * n for a, n in near) / max(1e-6, sum(n for _, n in near)))
    deal = sorted((picked[i % len(picked)] for i in range(len(tops))), key=lambda g: g[0])       # light hues take light colours, dark ones dark: faces and outlines stay readable
    ends = []
    for g, i in zip(deal, sorted(range(len(tops)), key=lambda q: mids[q])):
        a = (tops[i] + 0.5) * 10
        if len(tops) > 1 and (a < 45 or a > 350):                             # hearts, lips and roses stay red
            g = max(goal, key=lambda q: q[1] - abs(q[0] - 0.56))
        ends.append((math.radians(a), mids[i], g[0], g[1], (math.degrees(g[2]) + 180) % 360 - 180))
    ends.sort()

    def f(c):
        if not (isinstance(c, str) and len(c) == 7):
            return c
        L, C, h = lch.get(c) or _lch(c)
        if C < 0.035 or c in keep:
            return c
        n = len(ends)
        k = next((i for i in range(n) if h < ends[i][0]), 0)
        a, b = ends[k - 1], ends[k]
        t = ((h - a[0]) % math.tau) / ((b[0] - a[0]) % math.tau or math.tau) if n > 1 else 0.0
        t = t * t * (3 - 2 * t)
        mid, Lg, Cg, d = (a[q] * (1 - t) + b[q] * t for q in (1, 2, 3, 4))
        if abs(a[4] - b[4]) > 75:                                             # sage or sky blue next to red: blend through a pale tone, not through every hue between
            u, v = (sum(w * e[3] * fn(math.radians(e[4])) for w, e in ((1 - t, a), (t, b))) for fn in (math.cos, math.sin))
            Cg, d = math.hypot(u, v), math.degrees(math.atan2(v, u))
        soft = max(0.0, min(1.0, (L - 0.12) / 0.16)) * max(0.0, min(1.0, (0.985 - L) / 0.06))        # near black and near white stay
        Ln = L * (1 - soft) + (Lg + (L - mid) * 0.8) * soft
        Ln = max(0.14, min(0.975, Ln)) if soft else L
        if 50 < d < 100 and Ln < 0.74:                                              # shaded gold goes through orange to brick, never olive
            d = max(26.0, 50 - (0.74 - Ln) * 110)
        return _from_lch(Ln, max(Cg, min(0.17, (0.93 - Ln) * 0.5)) if -50 < d < 75 else min(Cg, 0.1), math.radians(d % 360))
    return f


_STILL = {}


def still(key, make):
    """The design as a still picture, before it gets its new colours; None when it is one just now. In a video the new colours are
    worked out from this one picture: from the frames themselves they would come out differently as things move."""
    from . import anim
    if anim.t() is None:
        return None
    if key not in _STILL:
        tok = anim._T.set(None)
        try:
            doc = make()
        finally:
            anim._T.reset(tok)
        while len(_STILL) > 5:
            _STILL.pop(next(iter(_STILL)))
        _STILL[key] = doc
    return _STILL[key]


def _painter(f):
    """f, also for the colours of a round that turns (geoart76.Tint): the whole round gets its new colours, and goes on turning."""
    rounds = {}

    def paint(c):
        ring = getattr(c, "ring", None)
        if ring is None:
            return f(c)
        if id(ring) not in rounds:
            new = [type(c)(f(str(q))) for q in ring]
            for i, q in enumerate(new):
                q.ring, q.at = new, i
            rounds[id(ring)] = new
        new = rounds[id(ring)]
        if c.at == int(c.at):
            return new[int(c.at) % len(new)]
        q = type(c)(f(str(c)))
        q.ring, q.at = new, c.at
        return q
    return paint


def remap(doc, info, pal, seed=0, mode="", like=None):
    """New colours for designs with a scheme of their own: every main hue of the design goes to one colour of the palette,
    hues in between slide along with them (so gradients stay smooth), and light and dark stay where they were."""
    import random
    import zlib
    use = {}
    src = like or doc                                                         # the picture that decides
    for _, shapes in src.layers:
        for sh in shapes:
            for c in (sh.fill, sh.stroke):
                if isinstance(c, str) and len(c) == 7:
                    use[c] = use.get(c, 0) + 1
    if isinstance(src.background, str) and len(src.background) == 7:
        use[src.background] = use.get(src.background, 0) + max(1, sum(use.values()) // 12)
    lch = {c: _lch(c) for c in use}
    keep = {c for c in use if lch[c][1] < 0.035 or _kept(_hsv(c), mode)}
    hist = [0.0] * 36
    for c, n in use.items():
        if c not in keep:
            hist[int(lch[c][2] / math.tau * 36) % 36] += lch[c][1] * n ** 0.6
    rng = random.Random(zlib.crc32(f"{pal.name}|{seed}|map".encode()))
    love = getattr(pal, "mood", "") == "valentine"
    goal = [_lch(c) for c in dict.fromkeys(pal.colors)]
    goal = [g for g in goal if g[1] > 0.03] or goal
    if love and sum(hist):
        f = _valentine(use, lch, keep, hist, pal, rng)
    elif not sum(hist):                                                         # only blacks and greys: they take one palette colour
        if not goal:
            return False
        g = rng.choice(goal)

        def f(c):
            if not (isinstance(c, str) and len(c) == 7):
                return c
            L, C, h = _lch(c)
            if L > 0.93 or (L < 0.3 and luminance(pal.bg) > 0.9):
                return c if L > 0.93 else _from_lch(min(0.55, max(0.32, g[0])), g[1], g[2])
            return _from_lch(L, min(g[1], 0.12 if L > 0.25 else 0.05), g[2])
    else:
        gap = lambda a, b: abs((a - b + 18) % 36 - 18)
        tops = []
        for i in sorted(range(36), key=lambda q: -hist[q]):
            if hist[i] > 0.04 * sum(hist) and all(gap(i, t) >= 3 for t in tops) and len(tops) < 6:
                tops.append(i)
        tops = tops or [max(range(36), key=hist.__getitem__)]
        rng.shuffle(goal)
        picked = [goal[0]] if goal else []                                    # palette colours as far apart as possible
        while len(picked) < min(len(tops), len(goal)):
            picked.append(max((g for g in goal if g not in picked), key=lambda g: min(math.hypot(g[1] * math.cos(g[2]) - q[1] * math.cos(q[2]), g[1] * math.sin(g[2]) - q[1] * math.sin(q[2])) for q in picked)))
        ends = sorted((((t + 0.5) / 36 * math.tau), picked[i % len(picked)]) for i, t in enumerate(tops))
        mean = sum(lch[c][1] for c in use if c not in keep) / max(1, len(use) - len(keep))

        def f(c):
            if not (isinstance(c, str) and len(c) == 7):
                return c
            L, C, h = lch.get(c) or _lch(c)
            if C < 0.035 or _kept(_hsv(c), mode):
                return c
            n = len(ends)
            k = next((i for i in range(n) if h < ends[i][0]), 0)
            (h0, g0), (h1, g1) = ends[k - 1], ends[k]
            span = (h1 - h0) % math.tau or math.tau
            t = ((h - h0) % math.tau) / span if n > 1 else 0.0
            t = t * t * (3 - 2 * t)
            a = g0[1] * math.cos(g0[2]) * (1 - t) + g1[1] * math.cos(g1[2]) * t
            b = g0[1] * math.sin(g0[2]) * (1 - t) + g1[1] * math.sin(g1[2]) * t
            Lg = g0[0] * (1 - t) + g1[0] * t
            Cg = math.hypot(a, b)
            return _from_lch(L * 0.78 + Lg * 0.22 if 0.25 < L < 0.93 else L, Cg * min(1.15, C / max(0.05, mean)) ** 0.7, math.atan2(b, a) % math.tau)
    memo = {}

    def g_(c):
        if c not in memo:
            memo[c] = _warm(c) if love and (c in keep or c not in lch and isinstance(c, str) and len(c) == 7 and _lch(c)[1] < 0.035) and not _kept(_hsv(c), mode) else f(c)
        return memo[c]
    paint = _painter(g_)
    for _, shapes in doc.layers:
        for sh in shapes:
            sh.fill, sh.stroke = paint(sh.fill), paint(sh.stroke)
    doc.background = g_(doc.background)
    if info.get("colors"):
        info["colors"] = [g_(c) for c in info["colors"]]
    if info.get("bg"):
        info["bg"] = g_(info["bg"])
    return True


def apply(doc, info, pal, strength=1.0, seed=0, mode="", auto=False, like=None):
    """Rotate the design's hues so its main colour lands on one of the palette's colours. Designs with little colour
    (line art, black and white prints, grey tech) get their greys and whites tinted toward that colour instead. mode
    keeps colours that carry meaning (see AUTO)."""
    tgt = _target(pal, seed)
    if not tgt or tgt[1] < 0.15:
        auto = True                         # (the old rules changed nothing here)
        import random, zlib
        r = random.Random(zlib.crc32(f"{pal.name}|{seed}|h".encode()))
        tgt = (r.random(), 0.6, 0.8)        # a grey-ish palette: still give the design a colour of its own
    hist = {}
    total = 0.0
    for _, shapes in (like or doc).layers:
        for sh in shapes:
            for c in (sh.fill, sh.stroke):
                hsv = _hsv(c) if isinstance(c, str) else None
                if not hsv:
                    continue
                total += 1
                if (hsv[1] > 0.12 and hsv[2] > 0.12 if auto else hsv[1] > 0.2 and hsv[2] > 0.15) and not _kept(hsv, mode) and mode != "bg":
                    k = round(hsv[0] * 24) % 24
                    hist[k] = hist.get(k, 0) + hsv[1]
    if not total:
        return False
    colourful = sum(hist.values()) > 0.04 * total if auto else bool(hist)
    nudge = 0.0
    if not colourful and mode == "nature":
        # all leaves and wood: keep them green or brown, but shift them a little (olive, teal, warmer, cooler)
        import random, zlib
        nudge = random.Random(zlib.crc32(f"{pal.name}|{seed}|n".encode())).choice((-0.07, -0.045, 0.045, 0.07))
    rot = 0.0
    if colourful:
        main = max(hist, key=hist.get) / 24
        rot = ((tgt[0] - main + 0.5) % 1.0 - 0.5) * strength if auto else (tgt[0] - main) * strength
        if auto and abs(rot) < 0.09:                 # already close: turn further, so a re-roll always looks different
            rot += 0.22 if (seed or 1) % 2 else -0.22
    sat_k = 0.5 + 0.5 * min(1.6, tgt[1] / 0.6)
    th = tgt[0]
    cache = {}

    def f(c):
        if not isinstance(c, str):
            return c
        if c in cache:
            return cache[c]
        hsv = _hsv(c)
        out = c
        if hsv:
            h, s, v = hsv
            if s < 0.12:
                if not colourful or mode == "bg":   # (only reached by the old rules when they'd change nothing)   # greys and whites take a tint of the palette colour
                    ts = 0.10 if v > 0.85 else (0.30 if v < 0.3 else 0.22)
                    out = _hex(th, max(s, ts), v if v > 0.04 else 0.06)
            elif mode != "bg" and not _kept(hsv, mode):
                # dark colours (backgrounds, panels) keep their strength: boosted, they turn into loud greens and purples
                out = _hex(h + rot, min(1.0, s * sat_k) if v > 0.4 or not auto else s, v)
            elif nudge:
                out = _hex(h + nudge, s, v)
        cache[c] = out
        return out
    paint = _painter(f)
    for _, shapes in doc.layers:
        for sh in shapes:
            sh.fill = paint(sh.fill)
            sh.stroke = paint(sh.stroke)
    bg = doc.background
    if isinstance(bg, str):
        hb = _hsv(bg)
        if hb and (mode == "bg" or (hb[1] >= 0.12 and not _kept(hb, mode)) or not colourful):
            doc.background = f(bg) if hb[1] >= 0.12 or mode == "bg" or not colourful else bg
        if hb and hb[1] >= 0.12 and (mode == "bg" or (not colourful and not nudge)):
            doc.background = _hex(th, hb[1], hb[2])
        elif hb and hb[1] >= 0.12 and nudge:
            doc.background = _hex(hb[0] + nudge, hb[1], hb[2])
    if info.get("colors"):
        info["colors"] = [f(c) for c in info["colors"]]
    if info.get("bg"):
        info["bg"] = doc.background if auto and isinstance(doc.background, str) else f(info["bg"])
    return True
