"""Headings for the list of categories, and groups inside the categories that have grown too big for one list. A group only sorts the menu and narrows what is drawn:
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
    ("Toy bricks", r"toy brick|brick build"),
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
    "Op art": "ray_lattice moire_bloom glow_cells hex_maze spiral_blocks wing_fans swirl_bloom pole_garden op_iso_room op_iso_field hourglass_waves slat_spectrum strip_discs ring_cone circle_bloom twin_poles hoop_halo wave_cycles color_steps color_plaid",
    "Spectrum & gradients": "chroma_orbs halo_garden spin_halo star_petals ring_blocks rib_shell pixel_stairs turned_rings disc_rows veil_bars clear_bands fade_shards hue_tiles streak_discs torn_sun square_discs stripe_cloth",
    "Tunnels, fractals & kaleidoscopes": "mirror_melt drop_flame mirror_square mirror_prism facet_tiles rainbow_fans prism_tiles paper_canyon glow_hall whirl_worlds stripe_burst dream_totem",
    "Dither, halftone & glitch": "rgb_split glitch_room last_warning echo_forms",
    "Liquid, lava & blobs": "liquid_disc lava_type lava_poster liquid_mind",
    "3D shapes & tubes": "beam_burst beam_rods op_iso_columns gradient_tower solid_burst neon_cubes holo_blocks slice_sphere cube_globe split_solids striped_spheres gore_balls coil_tubes tube_links ball_field wire_solids "
                         "slab_city stair_field iso_maze dissolve_tower ribbon_loops string_flow hatch_burst line_facets sun_steps sun_tiles toy_blocks",
    "Isometric & city scenes": "duo_hive duo_city giant_town stair_town pop_lounge toy_machine window_wall",
    "Animals, people & faces": "eye_trip sign_figures cat_paws",
    "Clowns, aliens & robots": "groovy_rays signal_code",
    "Things, nature & scenes": "pattern_hills pattern_blooms pattern_still pool_day long_shadows vinyl_pile tv_wall shaded_still bloom_gadget windup_toys deep_reef crystal_cave toile_tales koi_pond "
                               "agate_slices mixtapes y2k_space diner_poster color_flower dream_hills tall_ship forest_light beach_parasols glow_stars glow_mushrooms light_garden melt_shrooms vapor_crystal "
                               "exploded_gadget rocket_stages gadget_tower cover_stacks echo_luck luck_panels luck_crowd echo_love love_crowd love_panels echo_fruit echo_snacks",
    "Shapes & patterns": "star_garden deco_fans whirl_garden petal_inks ink_grid ink_blocks blob_panels outline_tiles line_panel line_cuts leaded_glass icon_collage geo_blocks poly_blocks ring_quarters quad_lines ogee_lines",
}

ORDER = ["Op art", "Motion illusions", "Spectrum & gradients", "Tunnels, fractals & kaleidoscopes", "Dither, halftone & glitch", "Liquid, lava & blobs", "3D shapes & tubes", "Toy bricks",
         "Isometric & city scenes", "Letters & words", "Clowns, aliens & robots", "Animals, people & faces", "Things, nature & scenes", REST]

# category: (its groups in the order of the menu - the last one takes what fits nowhere -, the rules, the hand-placed)
TABLE = {
    BIG: (ORDER, RULES, PLACED),
    "Seamless patterns": (["Checks, stripes & classics", "Geometric & retro", "Flowers, leaves & fruit", "Animals & animal prints", "Hearts & love", "Holidays & world", "Things & doodles"], [
        ("Hearts & love", r"heart|love|valentine|kiss|coquette"),
        ("Holidays & world", r"christmas|xmas|japanese|islamic|seigaiha|folk"),
        ("Animals & animal prints", r"animal|leopard|cow|zebra|butterfl|bird"),
        ("Flowers, leaves & fruit", r"flor|flower|rose|lea(f|ves)|lemon|mushroom|dais|fruit|cherr|bloom"),
        ("Checks, stripes & classics", r"check|plaid|stripe|dots|argyle|houndstooth|herringbone|gingham|chevron|scales|quatrefoil|harlequin|wave"),
        ("Geometric & retro", r"geometric|triangle|hexagon|shapes|terrazzo|tiles|paisley|circles|circuit|paper scraps|scattered"),
    ], {"Things & doodles": "d_kawaii d_fruit", "Hearts & love": "cherry_bows"}),
    "Valentine's Day": (["Hearts", "Motion illusions & tunnels", "Dithered 3D & pixels", "Scenes, animals & things", "Cards, posters & stickers", "Art in Valentine colors"], [
        ("Art in Valentine colors", r"in valentine colors"),
        ("Motion illusions & tunnels", r"motion illusion|seem to|tunnel"),
        ("Dithered 3D & pixels", r"dithered 3d|dithered valentines|pixel art"),
        ("Cards, posters & stickers", r"poster|sticker|linocut"),
        ("Hearts", r"heart"),
        ("Scenes, animals & things", r"."),
    ], {"Scenes, animals & things": "choco_box love_hills", "Hearts": "heart_tunnel"}),
    "Finance & business": (["Charts & trading", "Crypto & blockchain", "Money, cards & savings", "Banks & fintech", "Tax & paperwork", "Other"], [
        ("Crypto & blockchain", r"crypto|blockchain|bitcoin"),
        ("Tax & paperwork", r"tax|receipt|invoice|payslip|report|accountant"),
        ("Charts & trading", r"chart|candle|stock|market|trad|growth|heatmap|portfolio"),
        ("Money, cards & savings", r"money|coin|cash|card|gold|piggy|savings|wallet|currency"),
        ("Banks & fintech", r"bank|fintech|phone|globe"),
    ], {"Banks & fintech": "phone_wallet chip_finance trading_app outline_finance hands_finance doodles", "Charts & trading": "oil_crisis", "Crypto & blockchain": "depth_chart crypto_coin"}),
    "Holiday scenes": (["Christmas & winter", "New Year", "Valentine's Day", "Lunar New Year", "St Patrick's Day", "Easter", "Fourth of July", "Halloween", "Autumn", "Other"], [
        ("Lunar New Year", r"lunar"),
        ("New Year", r"new year"),
        ("Christmas & winter", r"christmas|xmas|winter|snow"),
        ("Valentine's Day", r"valentine|\blove\b"),
        ("St Patrick's Day", r"patrick|shamrock|luck|clover|green"),
        ("Easter", r"easter"),
        ("Fourth of July", r"july|stars"),
        ("Halloween", r"halloween|pumpkin|spook"),
        ("Autumn", r"autumn"),
    ], {}),
}

# the categories themselves, under headings (what is in none of them stands under the last)
SECTIONS = [
    ("Backgrounds & art", ["Retro 3D & dither", "Holographic foil", "Abstract backgrounds", "Modern abstract backgrounds", "Textures", "Seamless patterns", "Retro & love", "Isometric", "Retro posters", "Mandalas & geometric", "3D icons & shapes"]),
    ("Letters & logos", ["Metal band logos", "Graffiti writing", "Bling lettering", "Glitter graphics (2000s)", "Gangster glitter", "Underground", "Logo symbols", "Emblems & certificates"]),
    ("Holidays & seasons", ["Valentine's Day", "Holiday scenes", "Christmas", "Spring holidays", "Holidays (paper cut)", "Japanese New Year & seasons"]),
    ("Tech & business", ["Tech & digital", "Tech news", "AI & futuristic", "Cybersecurity", "Finance & business", "Medical & science", "Infographic elements", "Sale banners & tags"]),
    ("People & characters", ["People & concept scenes", "Character styles", "Pop graffiti figures", "Abstract face art", "Kawaii"]),
    ("Life, food & travel", ["Food & drink", "Botanical", "Eco & green energy", "Beauty & spa", "Music", "Travel & summer", "World maps", "Flags of the world", "World cultures", "Family & baby", "Kids", "Back to school",
                             "Hobbies & lifestyle", "Tools & construction", "Zodiac & astrology", "Fantasy & treasure maps"]),
    ("Sports & games", ["Sports & fitness", "Sports fields & plays", "Fantasy football", "Video games", "Casino & games"]),
    ("Elements & printables", ["Icon sets", "Badges, frames, dividers", "Borders & design elements", "Collections & stickers", "Trending element sets", "Social media highlights", "Calendars", "Planners & lists", "Kids worksheets",
                               "Cards & invitations", "Wedding stationery", "Packaging labels"]),
]


def sections():
    """[(heading, [categories])] with every category in it once."""
    from . import batch
    out = [(h, [c for c in L if c in batch.CATEGORIES]) for h, L in SECTIONS]
    seen = {c for _h, L in out for c in L}
    rest = [c for c in batch.CATEGORIES if c not in seen]
    return out + ([("More", rest)] if rest else [])


@functools.lru_cache(maxsize=None)
def _sort(cat, key, label):
    order, rules, placed = TABLE[cat]
    for g, keys in placed.items():
        if key in keys.split():
            return g
    return next((g for g, rx in rules if re.search(rx, label, re.I) or re.search(rx, key.replace("_", " "), re.I)), order[-1])


def of(cat, key, label=None):
    """The group of a style, or "" in a category without groups."""
    if cat not in TABLE:
        return ""
    if label is None:
        from . import batch
        label = batch.CATEGORIES[cat][1].STYLES.get(key, key)
    return _sort(cat, key, label)


def names(cat):
    """The groups of a category that have styles, in the order of the menu ([]: it has none)."""
    if cat not in TABLE:
        return []
    from . import batch
    have = {of(cat, k, lab) for k, lab in batch.CATEGORIES[cat][1].STYLES.items() if k != "festive"}
    return [g for g in TABLE[cat][0] if g in have]


def cut(cat, group, keys):
    """These styles without the ones of other groups (all of them when no group is picked)."""
    return [k for k in keys if of(cat, k) == group] if group in names(cat) else list(keys)


def wrong():
    """Names in the lists above that do not exist (for the tests)."""
    from . import batch
    out = [f"groups.SECTIONS: no category {c}" for _h, L in SECTIONS for c in L if c not in batch.CATEGORIES]
    for cat, (order, rules, placed) in TABLE.items():
        out += [f"groups: {cat}: {g} is not in its menu" for g in list(placed) + [g for g, _r in rules] if g not in order]
        out += [f"groups: {cat} has no style {k}" for keys in placed.values() for k in keys.split() if k not in batch.CATEGORIES[cat][1].STYLES]
    return out
