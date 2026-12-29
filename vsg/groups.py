"""Groups inside the categories that have grown too big for one list. A group only sorts the menu and narrows what is drawn:
categories and style names stay as they are, so favorites, ratings and old batches keep working.

A new style needs nothing here: it goes by the words of its name (the first rule that fits), and what fits nowhere is under
"Shapes & patterns". Put it in PLACED when the words send it to the wrong group."""
import functools
import re

BIG = "Retro 3D & dither"
REST = "Shapes & patterns"
EVERY = "All groups"

# (group, words in the key or the name that send a style there), the first that fits
RULES = [
    ("Motion illusions", r"seem to|motion"),
    ("Letters & words", r"letter|lettering|alphabet|\btype\b|\bwords?\b|numbers|\bsigns?\b"),
    ("Clowns, aliens & robots", r"clown|alien|robot|ufo|toon|cartoon|creature|monster|skull|mascot"),
    ("Animals, people & faces", r"animal|people|figure|face|portrait|profile|head|eyes?\b|eyeball|frog|shark|\bcat\b|dinosaur|teddy|octopus|snake|birds|hands|person|pets"),
    ("Liquid, lava & blobs", r"lava|liquid|blob|melt|slime|drip|wax|silk|ink"),
    ("Tunnels, fractals & kaleidoscopes", r"tunnel|fractal|kaleidoscope|vortex|spiral|endless|infinite|whirl|well"),
    ("Isometric & city scenes", r"isometric (city|town|house|field|room|office|kitchen|furniture|castle|maze|booklet)|\(isometric\)|city|town|skyline|building|tower|castle|stairs?\b|arch|room|facade"),
    ("Dither, halftone & glitch", r"dither|halftone|cmyk|cmy|glitch|pixel|bitmap|grain|overprint|brutal|misprint"),
    ("Spectrum & gradients", r"spectrum|rainbow|gradient|holograph|iridescent|prism|colou?r (step|wheel|split|cycle)|glass|glow|neon|light"),
    ("Op art", r"op art|moire|optical|check|stripe|zigzag|lines?\b|warp|twist|illusion|kinetic"),
    ("3D shapes & tubes", r"3d|cube|tube|sphere|ball|solid|block|beam|pipe|truss|strut|knot|impossible"),
]

PLACED = {
    "Op art": "op_iso_room op_iso_field hourglass_waves slat_spectrum strip_discs ring_cone circle_bloom twin_poles hoop_halo wave_cycles color_steps color_plaid",
    "Spectrum & gradients": "rib_shell pixel_stairs turned_rings disc_rows veil_bars clear_bands fade_shards hue_tiles streak_discs torn_sun square_discs stripe_cloth",
    "Tunnels, fractals & kaleidoscopes": "facet_tiles rainbow_fans prism_tiles paper_canyon glow_hall whirl_worlds stripe_burst dream_totem",
    "Dither, halftone & glitch": "rgb_split glitch_room last_warning echo_forms",
    "Liquid, lava & blobs": "lava_type lava_poster liquid_mind",
    "3D shapes & tubes": "op_iso_columns gradient_tower solid_burst neon_cubes holo_blocks slice_sphere cube_globe split_solids striped_spheres gore_balls coil_tubes tube_links ball_field wire_solids "
                         "slab_city stair_field iso_maze dissolve_tower ribbon_loops string_flow hatch_burst line_facets sun_steps sun_tiles toy_blocks",
    "Isometric & city scenes": "duo_hive duo_city giant_town stair_town pop_lounge toy_machine window_wall",
    "Animals, people & faces": "sign_figures cat_paws",
    "Clowns, aliens & robots": "groovy_rays signal_code",
    "Things, nature & scenes": "pattern_hills pattern_blooms pattern_still pool_day long_shadows vinyl_pile tv_wall shaded_still bloom_gadget windup_toys deep_reef crystal_cave toile_tales koi_pond "
                               "agate_slices mixtapes y2k_space diner_poster color_flower dream_hills tall_ship forest_light beach_parasols glow_stars glow_mushrooms light_garden melt_shrooms vapor_crystal "
                               "exploded_gadget rocket_stages gadget_tower cover_stacks echo_luck luck_panels luck_crowd echo_love love_crowd love_panels echo_fruit echo_snacks",
    "Shapes & patterns": "petal_inks ink_grid ink_blocks blob_panels outline_tiles line_panel line_cuts leaded_glass icon_collage geo_blocks poly_blocks ring_quarters quad_lines ogee_lines",
}

_RE = [(g, re.compile(rx, re.I)) for g, rx in RULES]
_BY = {k: g for g, keys in PLACED.items() for k in keys.split()}
ORDER = ["Op art", "Motion illusions", "Spectrum & gradients", "Tunnels, fractals & kaleidoscopes", "Dither, halftone & glitch", "Liquid, lava & blobs", "3D shapes & tubes",
         "Isometric & city scenes", "Letters & words", "Clowns, aliens & robots", "Animals, people & faces", "Things, nature & scenes", REST]


@functools.lru_cache(maxsize=None)
def _sort(key, label):
    return _BY.get(key) or next((g for g, rx in _RE if rx.search(label) or rx.search(key.replace("_", " "))), REST)


def of(cat, key, label=None):
    """The group of a style, or "" in a category without groups."""
    if cat != BIG:
        return ""
    if label is None:
        from . import batch
        label = batch.CATEGORIES[cat][1].STYLES.get(key, key)
    return _sort(key, label)


def names(cat):
    """The groups of a category that have styles, in the order of the menu ([]: it has none)."""
    if cat != BIG:
        return []
    from . import batch
    have = {of(cat, k, lab) for k, lab in batch.CATEGORIES[cat][1].STYLES.items() if k != "festive"}
    return [g for g in ORDER if g in have]


def cut(cat, group, keys):
    """These styles without the ones of other groups (all of them when no group is picked)."""
    return [k for k in keys if of(cat, k) == group] if group in names(cat) else list(keys)
