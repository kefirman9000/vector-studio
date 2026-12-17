"""Palette follow-through for designs that pick their own colours. Some generators use fixed colour schemes (a
certificate's navy and gold, a poster's own set), so choosing another palette or re-rolling colours changed little.
For those styles the finished design is turned toward the chosen palette: every coloured fill and stroke is rotated
round the colour wheel by the same angle (so the design's own colour relationships stay), and its saturation is
pulled a little toward the palette's. Greys, whites and blacks are left alone.

It runs always when the user picked a mood or re-rolled colours, and on some designs otherwise, for variety. Styles
whose colours carry meaning (real objects, maps, up/down trading colours, nature) are never recoloured."""
import colorsys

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
AUTO = {}
for _mode, _names in (("", _ALL), ("rg", _RG), ("nature", _NATURE), ("gold", _GOLD), ("bg", _BG)):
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


def apply(doc, info, pal, strength=1.0, seed=0, mode="", auto=False):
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
    for _, shapes in doc.layers:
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
    for _, shapes in doc.layers:
        for sh in shapes:
            sh.fill = f(sh.fill)
            sh.stroke = f(sh.stroke)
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
