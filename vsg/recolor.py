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
         'count_and_write', 'crest', 'd_beauty', 'd_fitness', 'd_food', 'd_gaming', 'd_hearts', 'd_kawaii', 'd_music', 'd_school',
         'd_sports', 'd_sweets', 'd_tools', 'd_travel', 'daily', 'deco_frames', 'dither', 'diwali', 'emotions', 'festive', 'flow_lines',
         'fluid_waves', 'gig', 'glass', 'glossy_hearts', 'gradient_orbs', 'grid_warp', 'grocery', 'groovy', 'habit', 'halftone',
         'hanukkah', 'hearts', 'hero_3d', 'hex_tech', 'highlight_covers', 'icons_3d', 'islamic', 'iso_game_level', 'jar_labels',
         'kawaii_themes', 'laurels', 'lent', 'letter_tracing', 'lineup', 'liquid_blobs', 'logo_marks', 'loveletters', 'lunar_goat',
         'lunar_new_year', 'luxury_invite', 'makeup', 'marble', 'math_practice', 'maze', 'meal', 'meal_prep', 'mesh_gradient', 'monogram',
         'moon', 'neon_shapes', 'number_tracing', 'op_art', 'papel', 'paper_cut', 'pills', 'pixels', 'ramadan', 'rangoli', 'reading',
         'recipe_cards', 'retro_bands', 'riso', 'sacred_geometry', 'save_the_date', 'shape_tracing', 'shapes_3d', 'soap_wraps', 'spa',
         'speckle', 'spiral_swirl', 'supplies', 'swiss', 'todo', 'tossed', 'truchet', 'tunnel', 'vaporwave', 'vintage_emblems',
         'voronoi_cells', 'water', 'wedding_invitation', 'wedding_suite', 'weekly', 'wire_shape', 'workout', 'y2k', 'zodiac_set',
         'zodiac_wheel', 'tax_folder', 'warehouse', 'trophies', 'medals', 'winner_emblem', 'doodles', 'tools', 'sweets', 'fastfood', 'line_waves'}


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


def apply(doc, info, pal, strength=1.0, seed=0):
    """Rotate the design's hues so its main colour lands on the palette's strongest colour."""
    tgt = _target(pal, seed)
    if not tgt or tgt[1] < 0.15:
        return False
    hist = {}
    for _, shapes in doc.layers:
        for sh in shapes:
            for c in (sh.fill, sh.stroke):
                hsv = _hsv(c) if c else None
                if hsv and hsv[1] > 0.2 and hsv[2] > 0.15:
                    k = round(hsv[0] * 24) % 24
                    hist[k] = hist.get(k, 0) + hsv[1]
    if not hist:
        return False
    main = max(hist, key=hist.get) / 24
    rot = (tgt[0] - main) * strength
    sat_k = 0.5 + 0.5 * min(1.6, tgt[1] / 0.6)
    cache = {}
    def f(c):
        if not c or c in cache:
            return cache.get(c, c)
        hsv = _hsv(c)
        if not hsv or hsv[1] < 0.12:
            cache[c] = c
            return c
        h, s, v = hsv
        out = _hex(h + rot, s * sat_k if s * sat_k <= 1 else 1.0, v)
        cache[c] = out
        return out
    for _, shapes in doc.layers:
        for sh in shapes:
            sh.fill = f(sh.fill)
            sh.stroke = f(sh.stroke)
    doc.background = f(doc.background)
    if info.get("colors"):
        info["colors"] = [f(c) for c in info["colors"]]
    if info.get("bg"):
        info["bg"] = f(info["bg"])
    return True
