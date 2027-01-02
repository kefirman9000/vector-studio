"""Render settings that customise every generator (scale, density, stroke, colors...).

The current settings live in a context variable, so a preview on the window's
thread and a batch on the worker thread never mix their settings.
"""
import contextvars
import math
from dataclasses import dataclass, asdict, fields


@dataclass
class RenderParams:
    scale: float = 1.0          # size of shapes / motifs / cells (0.4 - 2.5)
    density: float = 1.0        # how many shapes (0.4 - 2.5)
    stroke: float = 1.0         # line weight multiplier (0.3 - 3)
    variation: float = 1.0      # randomness: jitter, wobble, amplitude (0 - 2)
    max_colors: int = 0         # 0 = the palette's own; otherwise 1-6 accent colors
    background: str = "palette"  # palette | light | white | dark | custom
    bg_color: str = "#FFFFFF"   # for background = custom
    custom_palette: str = ""    # "#bg, #c1, #c2..." replaces the palette (first = background)
    repeats: int = 0            # seamless patterns: tile repeats per side (0 = auto)
    rotation: str = "auto"      # motifs: auto | upright | slight | random
    items: int = 0              # icons / badges / dividers per sheet (0 = auto)
    margin: float = 1.0         # sheet and frame margins multiplier (0.3 - 3)
    theme: str = ""             # icon sets: a theme name, or "" for a random theme
    icon_ready: bool = True     # icons: transparent background, strokes outlined, merged shapes (Adobe's icon rules)
    outline: bool = False       # any design: outline all strokes into filled compound shapes
    color_seed: int = 0         # 0 = colors follow the design seed; otherwise re-roll colors independently of layout
    iso_turn: float = 0.0       # isometric scenes: turn the view left (-1) or right (+1); 0 = classic isometric
    iso_tilt: float = 1.0       # isometric scenes: how steeply we look down (0.7 low ... 1.3 high); 1 = classic
    mix_style: str = ""         # backgrounds: "bg:memphis" / "tech:network" layered with the main style
    mix_mode: str = "over"      # over = mix drawn on top; under = mix drawn beneath
    copy_space: str = "none"    # backgrounds: keep none / center / left / right / top / bottom clear for text
    layout: str = "auto"        # doodle styles: auto | scatter | grid | rows | border | corners | diagonal | wreath
    cal_year: int = 0             # calendars: 0 = next year (from June on), else this year
    week_start: str = "auto"      # calendars: auto | sunday | monday
    place: str = ""               # maps: a place name from the location search ("" = pick one)
    pattern_layout: str = "auto"  # seamless patterns: auto | tossed | grid | brick | halfdrop | rows | tilted | ditsy
    trim: bool = False          # cut every shape to the artboard (Vecteezy rejects objects outside it)
    font: str = "auto"          # lettering: auto (a pairing that suits the design) | classic | random | a font key
    people_faces: str = "auto"  # people styles: auto (faceless, but avatars and portraits get faces) | on | off
    pop_look: str = "classic"   # pop graffiti figures: classic | light (faces, headwear, confetti) | full (own look)
    countries: str = ""         # flags: country codes or names, comma separated ("US" or "US, Canada"); "" = any
    flag_sky: str = ""            # flags against the sky: "" = any | day | sunset | golden | overcast | storm | twilight | night
    flag_look: str = ""           # how a poster draws its flag: "" = any | silk | comic | halftone | engraved | pixel | dither
    flag_shot: str = ""           # and what is seen: "" = any | whole | near | end | pair | row
    word: str = ""                # metal band logos: the word or name to draw ("" = an abstract emblem)
    lt_spikes: float = 1.0        # metal logos and graffiti, 1 = as designed: spikes / sharpness (0 - 6)
    lt_wings: float = 1.0         #   horns and wings / flourishes and arrows (0 - 6)
    lt_weight: float = 1.0        #   how thick the strokes are (0.3 - 3.5)
    lt_drips: float = 1.0         #   drips (0 - 7)
    lt_wild: float = 1.0          #   how unruly the letters stand (0 - 6)
    blend: str = ""               # other genres to combine the design with, "Textures;Isometric" (see fusion.py)
    win_motion: str = "auto"      # how trails of computer windows move in videos (see winmove.WAYS)
    win_back: str = "auto"        # what lies behind them (see deskback.KINDS)
    finish: str = "auto"          # the liquid figures: flat | candy | chrome | foil | smooth | dots | inks | neon (geoart70.FINISH)
    word_set: int = 48            # which words the lettering styles choose from: designs made before a list grew keep their words (wordbank.py)
    blob_look: str = "auto"       # soft 3D blobs: as designed, or glowing in the dark (clay.LOOKS)
    blob_morph: str = "auto"      # soft 3D blobs in videos: how their shape changes (clay.MORPHS) ...
    blob_depth: str = "auto"      #   whether the view wobbles, so that they lie at different depths (clay.DEPTHS)
    blob_path: str = "auto"       #   ... and how they travel (clay.PATHS)
    illu_speed: str = "auto"      # motion illusions: auto (its own) | slow | normal | fast
    illu_way: str = "auto"        #   auto | back (the colours run the other way, so everything seems to move the other way)
    illu_colors: str = "auto"     #   auto | a key of geoart76.ASK
    ride: str = "auto"            # balls round metal logos that have none of their own (riders.py): auto (now and then) | always | none
    ball_kind: str = "auto"       # balls over the psychedelic letterings: a key of geoart98.KINDS
    ball_move: str = "auto"       #   what they do (geoart98.MOVES); classic: as designs made before there was a choice
    ball_many: str = "auto"       #   auto | few | some | many
    ball_size: str = "auto"       #   auto | small | big
    lofi_with: str = "auto"       # low-res letterings: auto | balls | lava | both | none
    lofi_scene: str = "auto"      #   what is behind: auto | trip | sky | sun | city | clouds | planet | check
    lq_finish: str = "auto"       # the liquid letterings (vsg/geoart104.py): wax | gloss | chrome | glow | clear
    lq_letters: str = "auto"      #   what the letters are of: auto (the same) or one of those
    lq_look: str = "auto"         #   auto | smooth | dither
    lq_pool: str = "auto"         #   where it stands: auto | both | top | bottom | none
    lq_way: str = "auto"          #   where it runs: auto | down | up | out
    lq_soak: str = "auto"         #   how the colours run together: auto | none | lots
    lq_back: str = "auto"         #   behind it: auto | rings | whirl | liquid | rays | soft
    lq_drops: str = "auto"        #   loose drops of the slime: auto | none
    lq_orbit: str = "auto"        #   blobs of the same liquid that go round the word and through it: auto | none | few | some | many
    lq_path: str = "auto"         #   how they go: auto | ring | cross | through
    lq_ball: float = 1.0          #   how large they are (0.4 - 2.5)
    lq_many: float = 1.0          #   how much there is (0.2 - 3)
    lq_size: float = 1.0          #   how thick (0.3 - 3)
    lq_speed: float = 1.0         #   how fast (0.25 - 4)
    lq_shine: float = 1.0         #   how it glints (0 - 2.5)
    lq_high: float = 1.0          #   how far it stands out (0.2 - 2.5)
    lq_shade: float = 1.0         #   its shadow (0 - 2)
    picks: str = ""               # colours picked by hand, part by part (vsg/picks.py)
    fr_look: str = "auto"         # fractal tunnels: neon | pop | paper | dither
    fr_pulse: str = "auto"        #   how strong the waves of light are: none | soft | strong
    fr_speed: str = "auto"        #   how fast the tunnel glides: slow | fast
    fr_petals: str = "auto"       #   few | some | many
    fr_front: str = "auto"        #   what is before it: none | lava | glass | mirror | bubble | eye | mixed
    fig_kind: str = "auto"        # dithered 3D figures: which one (geoart53.NAMES, geoart52.FORM_NAME)
    fig_group: str = "auto"       # .. and of which kind, where there are many (geoart53.GROUPS)
    stripe_move: str = "auto"     # folded stripes in videos (geoart67.STRIPE_MOVES)
    lamp_metal: str = "auto"      # the classic lava lamp (geoart107): its metal, wax, lights in the base, room, how many, look
    lamp_wax: str = "auto"
    lamp_dots: str = "auto"
    lamp_room: str = "auto"
    lamp_many: str = "auto"
    lamp_look: str = "auto"
    dive_shape: str = "auto"      # the endless zoom into a fractal (geoart108): its shape, look, how fast
    dive_look: str = "auto"
    dive_speed: str = "auto"
    dive_color: str = "auto"      #   what its colours do (geoart108.COLORS), how strongly the light pulses, which way we fly, whether the view turns
    dive_pulse: str = "auto"
    dive_way: str = "auto"
    dive_turn: str = "auto"
    dive_set: int = 3             #   1: made when there were only cubes and nothing but their own colours; 2: before the spirals of circles
    morph_kind: str = "auto"      # fractals that change their shape and trees (fractals.OPTIONS)
    morph_look: str = "auto"
    morph_color: str = "auto"
    morph_pulse: str = "auto"
    morph_speed: str = "auto"
    grow_kind: str = "auto"
    grow_tips: str = "auto"
    eye_look: str = "auto"        # eyeballs in videos: auto | glide | jump (they leap from one thing to the next, as eyes do)
    eye_sync: str = "auto"        #   auto: each looks about for itself | together: all at the same thing
    ball_scale: float = 1.0       #   and how large, from 0.2 to 3.5
    logo_size: float = 1.0        # metal logos: how much of the page the lettering takes, from 0.2 to 1.6
    fx_all: str = "none"          # an effect on the whole picture: a key of press.FX, mix (a different one for every part) or auto (metal logos: now and then one, by itself)
    fx_mosh: float = 1.0          #   how strong datamoshing, streaks, glitch strips and tape are (0.3 to 2.5)
    fx_mosh_way: str = "auto"     #   datamoshing: where the blocks go, when, and whether their colours break (mosh.WAYS, WHEN, ROT)
    fx_mosh_when: str = "auto"
    fx_mosh_rot: str = "auto"
    fx_mosh_size: str = "auto"
    fx_codec: str = "none"        # real datamoshing by a video codec, on a part of a metal logo; in videos only (codec.py: PARTS, WAYS, HITS, SHOW)
    fx_codec_way: str = "auto"
    fx_codec_hits: str = "auto"
    fx_codec_show: str = "behind"
    fx_codec_hard: float = 1.0
    fx_bare: str = ""             # (not a setting: "logo" or "balls" draws a metal logo without them, for what is seen behind when they are torn away)
    fx_e_own: str = ""            # effects on parts picked by hand, "part=effect;part=effect" (elements_fx.py)
    fx_logo: str = "none"         #   on the logo alone
    fx_balls: str = "none"        #   on the balls (press.BALL_FX)
    fx_page: str = "none"         #   on what lies behind them
    fx_pool: str = ""             # effects that were ticked, "jpeg,pixel": every design gets one (or some) of them ..
    fx_on: str = "auto"           #   .. on: auto (one part or all, by chance) | all | logo | balls | page | each (every part its own)
    fx_quality: float = 1.0       # how bad the low quality is: 1 = saved at 5 %, 0.2 = at 1 %
    fx_grain: str = "medium"      #   how large its dots or pixels are: fine | medium | coarse
    lava_back: str = "auto"       # lava on patterns (geoart110): what is behind it (BACKS), what is on it (ONS), how far off (ZOOMS), its colours
    lava_on: str = "auto"
    lava_zoom: str = "auto"
    lava_colors: str = "auto"
    lava_glow: str = "auto"       # lava in lines and on patterns: auto (now and then) | none | any | green, purple .. (clay.GLOWS): it glows in the dark
    volt_type: str = "auto"       # letters made of lightning (volt.py): how, in which look (bolts.LOOKS) and colour, before what sky
    volt_look: str = "auto"
    volt_color: str = "auto"
    volt_sky: str = "auto"
    blaze_type: str = "auto"      # letters made of fire (blaze.py); its look, its colours, how high it burns, what is behind it
    blaze_look: str = "auto"
    blaze_color: str = "auto"
    blaze_many: str = "auto"
    blaze_sky: str = "auto"
    fire_top: str = "none"        # and fire (flames.py): what burns, its colour, how high, how it is drawn
    fire_color: str = "auto"
    fire_many: str = "auto"
    fire_look: str = "glow"
    eye_aim: str = "auto"         #   (set by the program: eyes that shoot look at the logo)
    bolt_top: str = "none"        # lightning on logos, scenes and posters (bolts.can): which (bolts.KINDS), its colour (COLORS) and how much (MANY)
    bolt_color: str = "auto"
    bolt_many: str = "auto"
    bolt_look: str = "glow"       #   light, or dithered, printed, torn ... (LOOKS)
    bolt_size: float = 1.0        #   how thick, how much it lights up its surroundings, how jagged, how many branches, how lively in videos (bolts.DIALS)
    bolt_glow: float = 1.0
    bolt_jag: float = 1.0
    bolt_twigs: float = 1.0
    bolt_speed: float = 1.0
    lava_top: str = "none"        # metal logos: lumps of liquid wax on top (geoart110.TOPS)
    blob_group: str = "auto"      # floating blobs (geoart102.GROUPS): how they stand
    rad_page: str = "auto"        # petals, poles, halos, dials (radiant.OPTIONS): on the page
    rad_view: str = "auto"        #   seen straight on, or from the side
    rad_poles: str = "auto"       #   how the two poles stand
    rad_folds: str = "auto"       #   round, or with so many folds
    rad_many: str = "auto"        #   how many rings or rows
    rad_line: str = "auto"        #   which outline is repeated
    rad_bend: str = "auto"        #   straight or bent
    rad_tone: str = "auto"        #   flat, or a light and a darker half
    rad_sides: str = "auto"       #   the corners of the halo's polygons
    rad_petal: str = "auto"       #   the kind of petal
    rad_end: str = "auto"         #   the ends of the rods
    trip_eye: str = "auto"   # trippy.OPTIONS
    trip_fold: str = "auto"   # trippy.OPTIONS
    trip_split: str = "auto"   # trippy.OPTIONS
    trip_cells: str = "auto"   # trippy.OPTIONS
    trip_body: str = "auto"   # trippy.OPTIONS
    trip_poles: str = "auto"   # trippy.OPTIONS
    trip_sides: str = "auto"   # trippy.OPTIONS
    trip_cross: str = "auto"   # trippy.OPTIONS
    trip_love: str = "auto"   # trippy.OPTIONS
    bling_on: str = "none"        # metal logos set with stones (bling.SET): none | auto | diamonds | baguette | glitter | polished
    bl_face: str = "auto"   # bling.OPTIONS
    bl_metal: str = "auto"   # bling.OPTIONS
    bl_stone: str = "auto"   # bling.OPTIONS
    bl_border: str = "auto"   # bling.OPTIONS
    bl_side: str = "auto"   # bling.OPTIONS
    bl_plate: str = "auto"   # bling.OPTIONS
    gl_ramp: str = "auto"   # glitter.OPTIONS
    gl_ramp2: str = "auto"   # glitter.OPTIONS
    gl_fill: str = "auto"   # glitter.OPTIONS
    gl_edge: str = "auto"   # glitter.OPTIONS
    gl_font: str = "auto"   # glitter.OPTIONS
    gl_back: str = "auto"   # glitter.OPTIONS
    gl_burn: str = "auto"   # glitter.OPTIONS
    gl_pic: str = "auto"   # glitter.OPTIONS
    gl_px: str = "auto"   # glitter.OPTIONS
    gl_loop: str = "auto"   # glitter.OPTIONS
    gl_rate: str = "auto"   # glitter.OPTIONS
    mh_foil: str = "auto"        # holographic metal logos (metalholo.OPTIONS)
    mh_page: str = "auto"
    mh_cut: str = "auto"
    bd_edge: float = 1.0         # bling, 1 = as designed: how wide the metal edge is (0.2 - 3)
    bd_space: float = 1.0        #   room between the letters (0 - 4)
    bd_slant: float = 1.0        #   0: leans to the left, 1: upright, 2: to the right
    bd_cut: float = 1.0          #   how far light and dark stones lie apart (0 - 2.5)
    bd_fire: float = 1.0         #   flashes of colour in the stones (0 - 5)
    bd_grain: float = 1.0        #   grain and brush strokes of the metal (0 - 3)
    bd_glow: float = 1.0         #   light round the letters (0 - 3)
    bd_ray: float = 1.0          #   how long the rays of the sparkles are (0.2 - 4)
    bl_font: str = "auto"   # bling.OPTIONS
    bl_color: str = "none"  #   all of it in neon rainbow or holographic (neonpop.py)
    bl_lang: str = "en"     #   the language of the words (japanese.py): en | ja | both
    bl_jp_way: str = "auto" #   Japanese: across or down the page
    bl_jp_font: str = "auto"  #   and its letters
    bl_bend: str = "auto"   # bling.OPTIONS
    bl_lean: str = "auto"   # bling.OPTIONS
    bl_back: str = "auto"   # bling.OPTIONS
    bl_rain: str = "auto"   # bling.OPTIONS
    bl_syrup: str = "auto"   # bling.OPTIONS
    bl_clear: str = "auto"   # bling.OPTIONS
    bl_drank: str = "auto"   # bling.OPTIONS
    bl_cups: str = "auto"   # bling.OPTIONS
    bl_blobs: str = "auto"   # bling.OPTIONS
    bl_drips: str = "auto"   # bling.OPTIONS
    bl_ride: str = "auto"   # bling.OPTIONS
    bl_pours: str = "auto"   # bling.OPTIONS
    bl_balls: str = "auto"   # bling.OPTIONS
    bl_edge: str = "auto"   # bling.OPTIONS
    bl_sign: str = "auto"   # bling.OPTIONS
    bl_more: str = "none"   # bling.OPTIONS
    bl_fx: str = "auto"   # bling.OPTIONS
    sk_face: str = "auto"   # skullart.OPTIONS
    sk_hue: str = "auto"   # skullart.OPTIONS
    sk_rim: str = "auto"   # skullart.OPTIONS
    sk_back: str = "auto"   # skullart.OPTIONS
    sk_mix: str = "auto"   # skullart.OPTIONS
    ball_trail: str = "auto"      # orbs.TRAILS: a tail behind each of them, on crossed orbits
    bl_skull: str = "auto"   # airskull.HUES
    bl_finish: str = "auto"   # bling.OPTIONS
    bh_where: str = "auto"   # goldhead.OPTIONS
    ab_look: str = "auto"   # airbrush.OPTIONS
    hl_foil: str = "auto"   # holo.OPTIONS
    hl_page: str = "auto"   # holo.OPTIONS
    hl_behind: str = "auto"   # holo.OPTIONS
    hl_heart: str = "auto"   # holo.OPTIONS
    rb_run: str = "auto"   # neon90._options
    rb_sky: str = "auto"   # neon90._options
    rb_animal: str = "auto"   # neon90._options
    rb_coat: str = "auto"   # neon90._options
    rb_print: str = "auto"   # neon90._options
    hl_print: str = "auto"   # holo.OPTIONS
    hl_signs: str = "auto"   # holofoil.OPTIONS
    hl_frame: str = "auto"   # holofoil.OPTIONS
    hl_tube: str = "auto"   # holofoil.OPTIONS
    hl_sheet: str = "auto"   # holofoil.OPTIONS
    hl_about: str = "auto"   # holofoil.OPTIONS
    hl_lay: str = "auto"   # holofoil.OPTIONS
    hl_thing: str = "auto"   # holoart.OPTIONS
    hl_stick: str = "auto"   # holo.OPTIONS
    ab_back: str = "auto"   # airbrush.OPTIONS
    ab_cloth: str = "auto"   # airbrush.OPTIONS
    ab_color: str = "auto"   # airbrush.OPTIONS
    bh_view: str = "auto"   # goldhead.OPTIONS
    bh_made: str = "auto"   # goldhead.OPTIONS
    bh_glasses: str = "auto"   # goldhead.OPTIONS
    bh_worn: str = "auto"   # goldhead.OPTIONS
    bh_chain: str = "auto"   # goldhead.OPTIONS
    bh_grown: str = "auto"   # goldhead.OPTIONS
    bh_shape: str = "auto"   # goldhead.OPTIONS
    rad_shape: str = "auto"       #   what flies out of the middle
    rad_count: str = "auto"       #   how many poles
    rad_back: str = "auto"        #   dark or light ground
    brk_colors: str = "auto"      # toy bricks (bricks.OPTIONS): the colours of the bricks
    brk_back: str = "auto"        #   light or dark behind them
    brk_what: str = "auto"        #   what is built
    brk_land: str = "auto"        #   which landscape
    brk_rise: str = "auto"        #   what the field of bricks is built from
    brk_layers: str = "auto"      #   falling bricks: how many layers,
    brk_fall: str = "auto"        #     what falls
    brk_paint: str = "auto"       #   how the field is coloured, how high it is, what is on it (bricks9.py)
    brk_high: str = "auto"
    brk_extra: str = "auto"
    brk_face: str = "auto"        #   a word that rises out of it: its letters, their colour, how it rises
    brk_ink: str = "auto"
    brk_up: str = "auto"
    brk_core: str = "auto"        #   bricks10.py: what the word goes round, in how many rings,
    brk_round: str = "auto"
    brk_isle: str = "auto"        #     the land of the islands,
    brk_trail: str = "auto"       #     where the copies go, their colours, how many,
    brk_tint: str = "auto"
    brk_many: str = "auto"
    brk_burst: str = "auto"       #     how letters fly apart,
    brk_city: str = "auto"        #     the town
    brk_ride: str = "auto"        #   bricks11.py: the land the train drives through, the sea and who swims there, rows of a word,
    brk_sea: str = "auto"
    brk_swim: str = "auto"
    brk_run: str = "auto"
    brk_rows: str = "auto"
    toy_bead: str = "auto"        #     beads, pegs, balls and cubes
    toy_board: str = "auto"
    toy_signs: str = "auto"
    toy_go: str = "auto"
    toy_light: str = "auto"
    toy_frame: str = "auto"
    toy_ball: str = "auto"
    toy_roll: str = "auto"
    toy_cube: str = "auto"
    toy_shake: str = "auto"
    brk_lift: str = "auto"        #   bricks12.py: balloons and the sky, a cake, flowers;
    brk_sky: str = "auto"
    brk_cake: str = "auto"
    brk_bloom: str = "auto"
    toy_cloth: str = "auto"       #     cloth and faces, sweets, dominoes
    toy_face: str = "auto"
    toy_hop: str = "auto"
    toy_treat: str = "auto"
    toy_on: str = "auto"
    toy_fall: str = "auto"
    toy_field: str = "auto"
    toy_pips: str = "auto"
    brk_sides: str = "auto"       #   bricks17.py: a tunnel, a board that flips
    brk_run2: str = "auto"
    brk_show: str = "auto"
    brk_lay: str = "auto"         #   bricks16.py: patterns, a fractal, clay animation
    brk_peak: str = "auto"
    brk_rule: str = "auto"
    brk_zoom: str = "auto"
    brk_loop: str = "auto"
    brk_melt: str = "auto"
    brk_shine: str = "auto"
    brk_form: str = "auto"        #   bricks15.py: a wall, a ship, a castle
    brk_hue: str = "auto"
    brk_ship: str = "auto"
    brk_stone: str = "auto"
    brk_day: str = "auto"         #   bricks14.py: streets and an island, food, flowers, marbles
    brk_food: str = "auto"
    brk_stems: str = "auto"
    brk_marble: str = "auto"
    brk_rim: str = "auto"         #   bricks13.py: shapes afloat, turned plates, gears, layers, tiles
    brk_solid: str = "auto"
    brk_plate: str = "auto"
    brk_tower: str = "auto"
    brk_grown: str = "auto"
    brk_board: str = "auto"
    brk_cut: str = "auto"
    brk_laid: str = "auto"
    brk_fold: str = "auto"
    brk_scene: str = "auto"       #   behind the letters afloat; the colour of the ground; lightning and fire that come by themselves
    brk_tone: str = "auto"
    brk_volt: str = "auto"
    brk_burn: str = "auto"
    brk_wave: str = "auto"        #   how the field of bricks stands
    brk_picture: str = "auto"     #   which picture is laid from studs
    brk_animal: str = "auto"
    brk_ride: str = "auto"
    brk_day: str = "auto"
    brk_room: str = "auto"
    brk_shape: str = "auto"
    brk_frame: str = "auto"
    brk_tile: str = "auto"
    brk_side: str = "auto"
    brk_plate: str = "auto"
    brk_finish: str = "auto"      #   real (light, shadows, shine: bricklight.py) or flat
    brk_idea: str = "auto"
    brk_abc: str = "auto"
    brk_map: str = "auto"
    brk_free: str = "auto"
    brk_blob: str = "auto"        #   clay animation in bricks (bricks5.py)
    brk_skin: str = "auto"
    brk_place: str = "auto"       #   many afloat in space, or one on a plate
    brk_film: str = "auto"
    brk_lamp: str = "auto"
    brk_float: str = "auto"
    brk_world: str = "auto"       #   brick planets (bricks6.py)
    brk_puff: str = "auto"        #   (only for the first brick letters afloat)
    brk_type: str = "auto"        #   brick letters afloat (bricks7.py): their shape,
    brk_trim: str = "auto"        #     edge and sides,
    brk_drip: str = "auto"        #     drips,
    brk_top: str = "auto"         #     what lies on them,
    brk_shine: str = "auto"
    brk_form: str = "auto"        #     how they are built,
    brk_bits: str = "auto"        #     loose bricks in the air,
    brk_ball: str = "auto"        #     balls about them
    brk_ball_move: str = "auto"
    brk_line: str = "auto"        #     how the word stands
    brk_dance: str = "auto"       #     and moves
    build: str = ""               # a brick build of the user's own (an LDraw file): its name in bricks3.py
    blob_roll: str = "auto"       # tumbling blobs (geoart109.KINDS): how they are heaped
    fx_b_mix: str = "none"        # single blobs: a ready-made mix of effects (blobfx.MIXES)
    fx_b_own: str = ""            #   and those picked by hand, "number:effect,number:effect"
    fx_b_time: str = "hold"       #   and when, in a video (blobfx.TIMES): always | they break down and come back | one after another | it jumps
    fx_b_jpeg: str = "none"       # effects on single blobs (blobfx): how many of them get this one: none | 1 | 2 | 3 | few | half
    fx_b_pixel: str = "none"
    fx_b_mosaic: str = "none"
    fx_b_bit: str = "none"
    fx_b_cmyk: str = "none"
    fx_b_ink: str = "none"
    fx_b_lines: str = "none"
    fx_b_smooth: str = "none"
    fx_b_mosh: str = "none"
    fx_b_who: str = "auto"        #   which ones: auto (any) | b | c | d (any, but others) | big | small
    logo_move: str = "auto"       # metal logos in videos: auto | tilt (they turn from side to side) | camera (the camera moves) (sway.MOVES)
    logo_far: float = 1.0         #   how far they move (0.3 to 1.5) and how fast (0.4 to 2.5)
    logo_speed: float = 1.0
    ug_grit: float = 1.0        # underground styles, 1 = as designed: how rough the print is (0 - 3)
    ug_bleed: float = 1.0        # underground styles, 1 = as designed: how far ink soaks into the paper (0 - 2.6)
    ug_curl: float = 1.0        # underground styles, 1 = as designed: how much flames curl (0 - 3)
    ug_brow: str = "auto"   # underground.OPTIONS
    ug_wild: str = "auto"   # underground.OPTIONS
    hp_cast: str = "auto"   # underground.OPTIONS
    hp_room: str = "auto"   # underground.OPTIONS
    ug_neck: str = "auto"   # underground.OPTIONS
    ug_odd: str = "auto"   # underground.OPTIONS
    ug_dream: str = "auto"   # underground.OPTIONS
    ug_trip: str = "auto"   # underground.OPTIONS
    ug_flow: str = "auto"   # underground.OPTIONS
    ug_c_flow: str = "auto"   # underground.OPTIONS
    ug_hand: str = "auto"   # underground.OPTIONS
    ug_who: str = "auto"   # underground.OPTIONS
    ug_gesture: str = "auto"   # underground.OPTIONS
    ug_side: str = "auto"   # underground.OPTIONS
    ug_many: str = "auto"   # underground.OPTIONS
    ug_c_wild: str = "auto"   # underground.OPTIONS
    ug_c_form: str = "auto"   # underground.OPTIONS
    ug_c_toy: str = "auto"   # underground.OPTIONS
    ug_glasses: str = "auto"   # underground.OPTIONS
    ug_head: str = "auto"   # underground.OPTIONS
    ug_made: str = "auto"   # underground.OPTIONS
    ug_view: str = "auto"   # underground.OPTIONS
    ug_c_beast: str = "auto"   # underground.OPTIONS
    ug_c_chrome: str = "auto"   # underground.OPTIONS
    ug_c_copy: str = "auto"   # underground.OPTIONS
    ug_c_fire: str = "auto"   # underground.OPTIONS
    ug_c_gem: str = "auto"   # underground.OPTIONS
    ug_c_heat: str = "auto"   # underground.OPTIONS
    ug_c_ink: str = "auto"   # underground.OPTIONS
    ug_c_moth: str = "auto"   # underground.OPTIONS
    ug_c_sigil: str = "auto"   # underground.OPTIONS
    ug_c_tray: str = "auto"   # underground.OPTIONS
    ug_c_wire: str = "auto"   # underground.OPTIONS
    ug_copied: str = "auto"   # underground.OPTIONS
    ug_fire: str = "auto"   # underground.OPTIONS
    ug_gem: str = "auto"   # underground.OPTIONS
    ug_grown: str = "auto"   # underground.OPTIONS
    ug_laid: str = "auto"   # underground.OPTIONS
    ug_plan: str = "auto"   # underground.OPTIONS
    ug_seen: str = "auto"   # underground.OPTIONS
    ug_sign: str = "auto"   # underground.OPTIONS
    ug_wing: str = "auto"   # underground.OPTIONS
    ug_wire: str = "auto"   # underground.OPTIONS
    logo: str = ""                # a logo of the user's own in place of a word: its name in ownlogo.py
    logo_thorns: str = "some"     #   and what grows on it: none | some | lots
    blend_way: str = "auto"       # how: auto | window | sticker | shape | patch | poster | dither
    spectrum: str = "auto"      # op art, glitch, pipes: auto | spectrum | ice | fire | holo | candy | rainbow | mono

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        names = {f.name for f in fields(cls)}
        old = {"word_set": 1} if d and "blend_way" in d and "word_set" not in d else {}          # saved whole, before there were two
        if d and "blend_way" in d and "ball_move" not in d:
            old["ball_move"] = "classic"
        if d and "blend_way" in d and "dive_set" not in d:
            old["dive_set"] = 1
        return cls(**{k: v for k, v in (d or {}).items() if k in names}, **old)


MADE = contextvars.ContextVar("vector_studio_made", default=None)     # a dict: what a design chose where its settings left it to chance
_MADE = {}


def asked(key, drawn, there):
    """What was asked for in the options, if this design has it, else what was drawn by lot. It is noted."""
    k = getattr(get(), key)
    k = k if k in there else drawn
    note(**{key: k})
    return k


def note(**said):
    """A generator tells what it chose, so that more can be made with just that (Create, "Use this look")."""
    d = MADE.get()
    if d is not None:
        d.update(said)


def noted(key):
    """All that was told about this design - also when a style remembered it and drew it without choosing again."""
    d = MADE.get()
    if d is None:
        return {}
    if len(_MADE) > 400:
        _MADE.clear()
    old = _MADE.setdefault(key, {})
    old.update(d)
    return dict(old)


def wants_balls(p=None):
    """Did somebody ask for something about the balls? Then a design of a style that may have them does."""
    p = p or get()
    return p.word_set >= 4 and (p.ball_kind not in ("auto", "") or p.ball_move not in ("auto", "classic") or p.ball_many != "auto" or p.ball_scale != 1.0 or p.fx_balls != "none")


def wants_lava(p=None):
    """The same for lava, where a style may have it: something about its amount, size or speed was picked."""
    p = p or get()
    return p.lq_many != 1.0 or p.lq_size != 1.0 or p.lq_speed != 1.0


_current = contextvars.ContextVar("vector_studio_params", default=RenderParams())


def get() -> RenderParams:
    return _current.get()


def use(p):
    return _current.set(p or RenderParams())


def reset(token):
    _current.reset(token)


# ---------------------------------------------------------------- helpers used by generators

def S(v):
    """Scale a length."""
    return v * get().scale


def cells(n, lo=2, hi=60):
    """A grid/cell count: bigger scale = fewer, larger cells."""
    return int(max(lo, min(hi, round(n / max(0.2, get().scale)))))


def count(n, lo=1, hi=100000):
    """An item count: density multiplies it."""
    return int(max(lo, min(hi, round(n * get().density))))


def spacing(d):
    """A minimum distance between items: more density = closer."""
    return d / math.sqrt(max(0.2, get().density))


def var(v):
    """A random amount (jitter, amplitude) scaled by variation."""
    return v * get().variation


def rot(rng, default_lo, default_hi):
    """A motif rotation honouring the rotation setting (always consumes one random number)."""
    r = rng.uniform(default_lo, default_hi)
    mode = get().rotation
    if mode == "upright":
        return 0.0
    if mode == "slight":
        t = (r - default_lo) / max(1e-9, default_hi - default_lo)
        return (t - 0.5) * 0.7
    if mode == "random":
        return (r - default_lo) / max(1e-9, default_hi - default_lo) * math.tau
    return r


def items(default):
    n = get().items
    return n if n and n > 0 else default


def blocked(x, y, W, H, pad=0.0):
    """True if (x, y) falls in the copy-space area that must stay clear."""
    m = get().copy_space
    if m == "center":
        return ((x - W / 2) / (W * 0.3 + pad)) ** 2 + ((y - H / 2) / (H * 0.27 + pad)) ** 2 < 1
    if m == "left":
        return x < W * 0.45 + pad
    if m == "right":
        return x > W * 0.55 - pad
    if m == "top":
        return y < H * 0.42 + pad
    if m == "bottom":
        return y > H * 0.58 - pad
    return False


def subject(seed, things):
    """What a design is about, from its seed alone: a search can then find a seed that shows what was asked for (find.PEEK) without drawing."""
    import random
    return random.Random((seed or 0) * 2654435761 % 2 ** 32 ^ 0x51ED27).choice(list(things))


def typed():
    """The word typed by the user in plain capitals: accents are left off, and letters our fonts do not have as well."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", get().word or "").upper() if c.isascii())
