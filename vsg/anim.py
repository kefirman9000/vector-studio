"""Seamless looping videos (MP4) of designs.

Camera moves only ever go one way (a slow pan in one direction, a slow push in or pull out): the picture is drawn once
a little larger than the video and each frame is a moved crop of it. Seamless patterns pan across exactly one tile, so
they loop with no jump; other designs with a camera move make a clip that doesn't loop.

Some styles are drawn "live" as well: every frame is redrawn with the loop time, so lights pulse, code falls, flags
wave, neon flickers and data runs along circuit traces. Generators ask for the time with anim.t(), which is None for
still pictures, and must make the same random choices on every frame (so only the moving parts change).

Videos are encoded with ffmpeg (from the imageio-ffmpeg package) as H.264 MP4, which Adobe Stock, Shutterstock and
Pond5 all accept."""
import contextvars
import math
import os
import subprocess

_T = contextvars.ContextVar("vector_studio_anim_t", default=None)
_SEED = contextvars.ContextVar("vector_studio_anim_seed", default=0)
_SECS = contextvars.ContextVar("vector_studio_anim_secs", default=10.0)     # the video's length, for real-time speeds
QUICK = contextvars.ContextVar("vector_studio_quick", default=False)          # the design is only looked at: styles that are slow to draw may paint it (doc.paint)
_ILLU = contextvars.ContextVar("vector_studio_anim_illusion", default=("auto", "auto"))     # motion illusions: how fast, which way
TILT = contextvars.ContextVar("vector_studio_anim_tilt", default=None)     # (yaw, pitch) while a lettering is turned from side to side (sway.py)
INSIDE = contextvars.ContextVar("vector_studio_anim_inside", default=False)     # while a design is drawn that another one lies on
ROOM = contextvars.ContextVar("vector_studio_anim_room", default=1.0)     # the page is drawn this much larger all round, to be turned
_ACT = contextvars.ContextVar("vector_studio_anim_action", default=None)     # None (varies by design), "calm", "lively"
ACTIONS = {"auto": "Auto (varies; some mix two kinds or add a slow move)",
           "calm": "Calm (one gentle kind, seamless loops)",
           "lively": "Lively (two kinds at once + a slow camera move)",
           "clay": "Claymation (blobs change shape in choppy steps, the rest stays smooth)"}

# styles that move on their own (key: style name; any category that holds it)
LIVE = {
    "flag_code": "the flag waves / code falls",
    "binary": "code falls",
    "binary_lock": "rings turn, light pulses outward",
    "cyber_globe": "stars twinkle, data runs between nodes, alerts ping",
    "key_grid": "glyphs glow in a wave",
    "neon_sign": "neon flickers and hums",
    "adult_laptop": "neon flickers",
    "hacked_chip": "data runs along the traces", "chip_secure": "data runs along the traces",
    "chip_bitcoin": "data runs along the traces", "chip_finance": "data runs along the traces",
    "chip_ai": "data runs along the traces", "holo_trading": "data runs along the traces",
    "data_city": "data runs along the traces",
    "glass_bank": "glowing lines swell and fade",
    "radar": "the radar beam sweeps round, or rings ping out",
    "equalizer": "the bars dance to a beat",
    "heartbeat": "a monitor trace sweeps across",
    "dotwave": "the particle wave rolls",
    "hexgrid": "cells light up and fade",
    "malware_room": "the red alarm glow throbs",
    "gradient_orbs": "the orbs float",
    "energy": "wind turbines turn",
    "linechart": "the chart draws itself",
    "synthwave": "the neon floor glides towards you",
    "vaporwave": "the neon floor glides towards you",
    "pins": "pins drop in and flights arc between them",
    "neural": "signals run through the network",
    "hud": "the hologram rings turn and meters move",
    "vinyl": "the records spin",
    "atom": "electrons orbit",
    "solar_system": "the planets orbit",
    "sunburst": "the rays turn",
    "ripple": "the rings spread outward",
    "fingerprint": "a scan line reads the fingerprint",
}
# New families that are worked out afresh for every moment: cloth that waves, figures that turn, wax that rises, towns that live
_CLOTH = "the flag waves in the wind"
_TURNS = "the figure turns"
_TOWN = "people bounce, lights change and snow falls"
LIVE.update({k: _CLOTH for k in ("flag_type", "flag_duo", "us_days", "flag_brutal", "flag_dither", "flag_cmyk", "flag_inks", "flag_half", "flag_old", "flag_sky", "flag_merge")})
LIVE.update({k: _TURNS for k in ("type_poster", "echo_clowns", "echo_fruit", "echo_beasts", "echo_snacks", "echo_eyes", "echo_hands", "echo_love", "echo_bots", "echo_aliens", "echo_luck", "figure_panels", "alien_panels", "love_panels",
                                 "luck_panels")})
LIVE.update({"dither_blobs": "every blob turns", "cmyk_blobs": "every blob turns", "lava_flow": "the wax rises, stretches and sinks", "city_poster": "cars drive, boats and people bob, the flag waves"})
LIVE.update({k: _TOWN for k in ("pixel_town", "pixel_night", "pixel_invasion", "pixel_beach", "pixel_park", "pixel_subway", "pixel_xmas", "pixel_love", "pixel_luck", "pixel_hotel", "pixel_room")})
LIVE.update({k: "bars fill, notes are typed, pictures move and the pointer wanders" for k in ("os_kit", "os_windows", "os_desktop")})
LIVE.update({"os_popups": "one window after another pops up", "os_trail": "a hung window smears over the screen", "os_storm": "windows pop up everywhere", "os_tunnel": "an endless fall through the windows", "os_words": "the smear writes the word", "os_shell": "the spiral grows", "os_mandala": "the pattern grows from all sides",
             "os_braid": "the trails wind round each other", "os_things": "the trail grows", "os_popout": "the figure turns and colours stream along the trail", "os_goo": "the blobs turn and colours stream", "os_melt": "the wax rises and drips"})
LIVE.update({"os_drag": "the figure leaves copies behind", "wax_type": "the wax runs down the poster", "blob_type": "the drops grow and shrink", "os_love": "windows move, wax drips, figures turn", "os_luck": "windows move, wax drips, figures turn",
             "tri_tunnel": "an endless flight down the corridor", "tile_tunnel": "an endless flight down the corridor", "tunnel_light": "an endless flight through the sunlight", "morph_tunnel": "the rings come towards you",
             "vortex_checks": "the checks spiral up out of the funnel", "twist_grid": "every square turns", "moire_circles": "the rings circle and the fringes run", "wave_cycles": "the stripes roll", "melt_waves": "the bands roll",
             "deep_wells": "you look round into the wells", "striped_spheres": "the stripes run over the balls", "op_bulge_grid": "the ball rolls under the grid", "op_art": "the bulge wanders", "spiral_swirl": "the spiral turns", "groovy_rays": "the rays turn and ripple"})
LIVE.update({k: "the blobs drift, stretch, join and let go" for k in ("blob_lava", "blob_ink", "blob_metal", "ink_layers", "metal_layers")})
LIVE.update({k: "the wax rises, stretches and sinks" for k in ("lava_type", "lava_glass", "lava_tanks", "lava_lab", "lava_layers", "lava_poster", "lava_lines", "lava_tiles", "lava_windows", "lava_orbs")})
LIVE.update({"lava_neon": "the wax rises, stretches and sinks", "tiny_signs": "the picture moves and every sign changes with it", "height_blobs": "the masses drift, merge and part", "hatch_burst": "the boxes fly apart and come back", "node_map": "points run along the lines", "dot_cloth": "the cloth waves", "dot_clusters": "the rings open and close"})
LIVE.update({"phantom_drip": "the paint seems to run down for ever", "phantom_windows": "the windows seem to slide", "phantom_city": "lights climb the towers and cars seem to drive", "love_phantom": "the hearts seem to move", "love_vortex": "the hearts seem to whirl", "love_parade": "arrows, lips and balloons seem to pass", "love_beat": "the heart seems to beat", "luck_phantom": "the shamrocks seem to move", "egg_phantom": "the eggs seem to move"})
LIVE.update({"still_spin": "the discs turn very slowly, the eye does the rest", "trick_motion": "the trick runs", "phantom_lava": "the colours run round and the wax seems to move", "phantom_cubes": "the colours run round and the blocks seem to move", "sign_figures": "the signs flicker, some figures turn", "hatch_city": "the houses grow and shrink", "glow_word": "light runs through the bars", "linked_letters": "the net sways"})
LIVE.update({"phantom_swirl": "the colours run round and the shapes seem to move", "phantom_waves": "the colours run round and the shapes seem to move", "phantom_solids": "the colours run round and the shapes seem to move", "phantom_icons": "the colours run round and the shapes seem to move", "phantom_tiles": "the colours run round and the shapes seem to move"})
LIVE["phantom_motion"] = "the colours run round and the shapes seem to move"
LIVE.update({"scribble_heads": "every scribble is drawn anew, picture by picture", "glow_slots": "the light wanders, the slots join and part"})
LIVE.update({"ball_field": "the balls swell and shrink in waves", "stripe_cloth": "the folds move and the colours run along", "color_flower": "the stems sway and the colours pass over the petals",
             "light_lines": "the figures turn", "ribbed_glass": "the colours drift behind the glass", "party_letters": "the letters hop and their stripes run"})
LIVE.update({"op_cuts": "the stripes run and the wells lean round", "wave_tiles": "waves and colours run through the tiles", "prism_burst": "the figure turns and its colours breathe", "prism_tiles": "a wave of large and small runs through",
             "ring_cone": "the rings run away into the dark", "word_wall": "the rows run and the letters stretch", "letter_blocks": "the blocks lean from side to side"})
LIVE.update({"soft_orbs": "the light turns inside the balls", "foil_letters": "the light wanders over the foil", "streak_discs": "the streaks grow and shrink", "beam_dots": "the beams swing round and swell",
             "ink_mirror": "the ink flows", "light_peaks": "the peaks rise and sink"})
LIVE.update({"type_space": "the words travel through space", "sticker_words": "the letters hop and shine", "gore_balls": "the balls turn", "hidden_lines": "the stripes run and the shape swells"})
LIVE.update({"whirl_worlds": "everything wells up out of one point and runs down into the other, without end"})
LIVE.update({k: "the blobs change shape like clay while they bounce, hover or run across" for k in ("cmyk_blobs", "dither_blobs")})
LIVE.update({"phantom_grind": "the logo seems to swell and whirl", "grind_haze": "the colours stream out of the letters"})
LIVE.update({"liquid_mind": "the water whirls and carries the colours along"})
LIVE.update({"glass_strokes": "the painting slides past behind the glass"})
LIVE.update({k: "the inks drift apart and meet again" for k in ("ink_clowns", "ink_friends", "ink_words")})
LIVE.update({"love_trance": "roses, letters and hearts seem to move"})
LIVE.update({"luck_trance": "clovers, coins and rainbows seem to move", "egg_trance": "bunnies, eggs and flowers seem to move", "spook_trance": "bats, pumpkins and cobwebs seem to move", "july_trance": "fireworks and stripes seem to move"})
LIVE.update({"phantom_desk": "the windows seem to run on for ever"})
LIVE.update({"metal_volt": "the letters crackle, and a surge runs through them", "metal_laser": "bright points of light draw the word again and again", "metal_blaze": "the letters burn, sparks fly up", "grind_marbles": "the lettering seems to move, and bends in drifting marbles", "haze_marbles": "the rainbow runs, and bends in drifting marbles", "dot_eyes": "the colours run and the eyes look about", "graf_lofi": "the letters ride up and down before a moving scene", "grind_lofi": "the logo hovers or turns before a moving scene", "eye_swarm": "the eyes follow something over running colours", "grind_drip": "drops swell out of the letters, are drawn out to threads, let go and fall", "grind_pour": "drops gather, hang on a thread, tear off, fall and splash", "grind_slime": "slime runs down right through the letters", "grind_lava": "the lava rises and sinks right through the letters, which are part of it", "grind_fractal": "waves of light run out from behind the logo", "love_fractal": "the tunnel glides, light runs through it, and what is in the petals comes alive", "spook_fractal": "the tunnel glides, light runs through it, and what is in the petals comes alive", "frost_fractal": "the tunnel glides, light runs through it, and what is in the petals comes alive", "luck_fractal": "the tunnel glides, light runs through it, and what is in the petals comes alive", "egg_fractal": "the tunnel glides, light runs through it, and what is in the petals comes alive", "july_fractal": "the tunnel glides, light runs through it, and what is in the petals comes alive", "fractal_tunnel": "it glides on slowly while waves of light run through it", "fractal_spiral": "it winds on slowly while waves of light run through it", "fractal_lace": "it glides on slowly while waves of light run through it", "bend_tunnel": "we fly through a tunnel that bends away without end", "dream_hills": "shapes float in the sky, light and shade wander over the ground and it rolls slowly", "blob_tumble": "they go round together, like a barrel, a corkscrew or a tornado", "blob_orbit": "the camera goes all the way round while they hover and change shape", "clay_eyes": "the clay is squashed, sways, blinks and looks about", "grind_mirrors": "the colours run, also in the drifting mirror balls"})
LIVE.update({"lava_classic": "the wax rises, stretches and sinks, and the lights in the base glimmer"})
LIVE.update({"fractal_morph": "the fractal bends from one shape into another, light and rainbows run through it", "fractal_grow": "the branches sway, or open and close, and light runs through them"})
LIVE.update({"fractal_dive": "the camera flies into the fractal for ever, light and rainbows run through it"})
LIVE.update({"zoom_frames": "the camera flies into the frames for ever"})
LIVE.update({"circle_bloom": "the colours open out of the heart", "twin_poles": "the colours stream from pole to pole", "hoop_halo": "the colours run round the halo", "turned_rings": "the rings turn, each its own way",
             "wire_solids": "the solid bends and the colours run along it", "disc_rows": "the colours run along the rows"})
LIVE.update({"love_bloom": "the colours open out of the heart", "love_hoops": "the colours run round the hearts", "love_dial": "the colours run round, in every heart its own way", "love_solids": "the heart bends and the colours run along it", "love_rows": "the colours run along the rows"})
LIVE.update({"halo_garden": "every halo spins its own way", "star_garden": "the flowers sway and the colours run", "mirror_square": "the colours stream out of the middle", "beam_burst": "the shapes circle with their trails", "deco_fans": "the colours run through the fans",
             "whirl_garden": "the colours are drawn into the whirls", "spiral_blocks": "the spiral turns", "love_burst": "the hearts circle with their trails", "love_spiral": "the colours run out from the middle"})
LIVE.update({"mirror_melt": "the bands melt on and on", "liquid_disc": "the paint is stirred", "glow_cells": "the cells pulse", "chroma_orbs": "the lines run over the body", "drop_flame": "the drops grow out of one another", "ray_lattice": "the rays turn from pole to pole",
             "eye_trip": "the iris turns, the rays go round and the eye looks about", "hex_maze": "the colours run through the maze", "moire_bloom": "the flower turns inside out", "love_trip": "the hearts run outwards or melt"})
LIVE.update({"spin_halo": "the halo spins", "star_petals": "the petals sway and the colours run", "mirror_prism": "the colours stream out of the middle", "beam_rods": "the light runs along the rods",
             "ring_blocks": "the rings turn against each other", "wing_fans": "the colours run out to the tips", "swirl_bloom": "the colours are drawn into the whirl", "pole_garden": "the colours stream between the poles"})
LIVE.update(brick_tunnel="a flight through the tunnel that never ends", brick_rings="the rings turn against each other", brick_vortex="the bricks spiral into the middle", brick_beat="the bars bounce to a beat", brick_flip="the pieces flip from picture to picture", brick_hop="bricks hop down stairs that never end")
LIVE.update(brick_weave="waves run through the bricks", brick_pyramids="the pyramids rise and sink", brick_spirals="colors run into the spirals", brick_paths="light bricks run along the paths", brick_fractal="a zoom into it that never ends", brick_loops="the noodles writhe like clay", brick_melt="the shapes melt and drip", brick_pop="the blobs swell, burst into bricks and grow again")
LIVE.update(brick_stack="bricks are taken off the stacks and put back", brick_wall="the bricks slide in and out in waves", brick_ship="the ship rides the waves", brick_castle="the flags wave and the moat flows", brick_volcano="lava runs down and bricks are thrown out", brick_rocket="the rocket takes off, and lands again", brick_fair="the big wheel and the roundabout turn")
LIVE.update(brick_snakes="the snakes wind on, brick by brick", brick_maze="the cars find their way through the maze", brick_traffic="the cars drive through the streets", brick_falls="the water runs down and over the edge", brick_fireworks="fireworks burst round the word", brick_bouquet="the flowers sway and petals fall", brick_food="the food hops in a wave")
LIVE.update(brick_afloat="the shapes float up and down", brick_twist="the towers twist in a wave", brick_gears="the gears turn each other", brick_layers="the layers rise and sink", brick_tiles="the tiles turn round, from the middle outwards")
LIVE.update(brick_balloons="the balloons carry the letters through the sky", brick_cake="the candles flicker, the letters hop", brick_bloom="flowers sway and butterflies fly", brick_parade="the animals walk along", toy_plush="the letters bounce and blink", toy_treats="the letters bounce and sprinkles rain", toy_domino="the dominoes fall over in a wave")
LIVE.update(brick_train="the train drives through the land", brick_sea="fish swim by and bubbles rise", brick_rows="the rows run past each other", toy_beads="a wave runs through the beads and the pictures hop", toy_pegs="the pegs light up by turns", toy_balls="the balls jiggle, pour in or burst", toy_cubes="the cubes wobble, hop or pile up")
LIVE.update(brick_orbit="the word goes round and round", brick_isles="the islands bob in the sky and the water falls", brick_echo="the trail follows the letters", brick_burst="the letters fly apart and come together again", brick_skyline="cars drive and windows light up")
LIVE.update(brick_volt="the letters sway, the background moves and lightning strikes", brick_fire="the letters sway and burn", brick_surge="the word rises out of the waves and sinks back")
LIVE.update(brick_planets="the planets turn and drift, in steps as in a clay film", brick_drift="the letters sway and are built anew, as in a clay film", brick_blob="the bricks are laid anew for every picture, as in a clay film: it rolls, joins, turns", brick_lava="the wax climbs and sinks, in steps as in a clay film")
LIVE.update({k: "it builds itself brick by brick, and comes apart again" for k in ("brick_models", "brick_town", "brick_land", "brick_letters", "brick_animals", "brick_rides", "brick_holidays", "brick_rooms", "brick_shapes", "brick_own", "brick_free", "brick_business")})
LIVE.update({"brick_waves": "the bricks roll in waves", "brick_mosaic": "the picture moves, stud by stud", "brick_rain": "the bricks fall", "brick_frame": "the bricks bob, or stack themselves up", "brick_kit": "the bricks hop in turn", "brick_alphabet": "the letters hop in turn", "brick_sign": "lights run round the frame", "brick_map": "the sea glimmers"})
LIVE.update({"orb_motion": "the world moves, and bends in the glass"})
LIVE.update({"orb_illusion": "the pattern seems to move, behind and inside the glass"})
LIVE.update({"lava_ribbons": "the wax rises and the colours run through the lines", "lava_etched": "the wax rises under the pattern and bends it"})
LIVE.update({"love_pulse": "the hearts seem to beat", "love_silk": "silk hearts open from the middle and drift out", "love_melt": "liquid runs off the hearts and drips into the pool"})
LIVE.update({"melt_shrooms": "liquid runs off the caps, drops let go and fall into the pool", "silk_rings": "sheets of silk open in the middle and drift outwards"})
LIVE.update({"split_solids": "striped bodies spin in three colors of light", "brush_loops": "the loop turns while its colors run along it", "light_garden": "waves of color pulse through caps, stems and the page", "torn_sun": "the streaks flicker and grow", "pattern_snake": "patterns crawl along the snake and its tongue flicks", "comb_strokes": "the strokes flow along the stream"})
LIVE.update({"quiet_figures": "someone looks at a hand and slowly blows away", "drift_figures": "a body blows away as leaves and snow and comes together as another", "flock_figures": "the leaves a body is made of fly off and build another"})
LIVE.update({"arrow_map": "the discs wander with their wires and the shading runs along the arrows"})
LIVE.update({"liquid_grid": "the liquid flows in every shape", "liquid_page": "the liquid flows", "liquid_silk": "the folds flow and the light wanders", "liquid_lava": "the wax rises and sinks and the bands ripple", "love_liquid": "the liquid flows in every heart", "luck_liquid": "the liquid flows in every leaf",
             "filled_letters": "the picture moves inside the letters", "foil_cone": "the rings run away behind the foil", "glass_orbs": "the light turns behind the glass",
             "love_foil": "the light wanders over the foil", "luck_foil": "the light wanders over the foil", "love_beams": "the beams swing round", "love_flowers": "the stems sway", "luck_prism": "the figure turns and its colours breathe"})
LIVE.update({k: "the words run past behind the figure" for k in ("echo_wire", "echo_warp", "echo_grain", "echo_heads", "echo_forms")})
LIVE.update({"hand_odd": "the hand turns, and the picture is put together anew from every side", "hand_palm": "the hand turns and the stars twinkle", "hand_love": "the heart beats, hearts rise and the hand turns", "hand_pair": "the hands turn, the heart beats and hearts rise", "hand_spa": "the hand turns and shows its nails", "hand_ai": "the globe spins, the net lights up and the hand turns", "hand_scan": "a bar of light reads the palm", "hand_dither": "the hand turns in large pixels", "hand_poster": "the hand turns before the sun"})
LIVE.update({"heat_vision": "the people turn before the camera and the picture flickers", "copy_drag": "it turns on the glass while the lamp drags it along", "head_forms": "the head turns, and is built or drawn anew from every side", "head_drank": "a cup pours syrup over the head, it runs down, drips and turns with it", "head_wild": "the head turns, a true solid from every side", "head_odd": "the head turns, and the portrait is put together anew from every side", "head_dream": "the head turns, and the portrait is put together anew from every side", "head_trip": "the head turns, a true solid from every side", "head_flow": "the head turns, and the dots, height lines or stripes follow", "head_many": "all the heads turn at once"})
# Drawn at so many pictures a second and held in between, as old animation and old screens were (and so many times quicker to make)
STEPS = {k: 12 for k, how in LIVE.items() if how in (_TURNS,) or k in ("dither_blobs", "cmyk_blobs", "city_poster", "flag_dither", "os_kit", "os_windows", "os_desktop", "os_goo", "os_melt", "wax_type", "blob_type", "melt_waves")}
STEPS.update({k: 30 for k in LIVE if k.startswith("echo_")})                       # with a page behind that runs
STEPS.update({k: 30 for k in ("ink_layers", "metal_layers", "lava_flow", "lava_type", "lava_glass", "lava_tanks", "lava_lab", "lava_layers", "phantom_swirl", "phantom_waves", "phantom_solids", "phantom_icons", "phantom_tiles", "still_spin", "trick_motion", "phantom_lava", "phantom_cubes", "sign_figures", "hatch_city", "glow_word", "linked_letters", "phantom_drip", "phantom_windows", "phantom_city", "love_phantom", "love_vortex", "love_parade", "love_beat", "luck_phantom", "egg_phantom", "phantom_motion", "scribble_heads", "glow_slots", "lava_neon", "tiny_signs", "height_blobs", "hatch_burst", "node_map", "dot_cloth", "dot_clusters", "lava_poster", "lava_lines", "lava_tiles", "lava_windows", "lava_orbs", "blob_lava", "blob_ink", "blob_metal")})
STEPS.update({k: 30 for k in ("ball_field", "stripe_cloth", "color_flower", "light_lines", "ribbed_glass", "party_letters", "op_cuts", "wave_tiles", "prism_burst", "prism_tiles", "ring_cone", "word_wall", "letter_blocks", "soft_orbs", "foil_letters", "streak_discs", "beam_dots", "ink_mirror", "light_peaks", "liquid_grid", "liquid_page", "liquid_silk", "arrow_map", "quiet_figures", "drift_figures", "flock_figures", "whirl_worlds", "split_solids", "brush_loops", "light_garden", "torn_sun", "pattern_snake", "comb_strokes", "melt_shrooms", "silk_rings", "love_pulse", "love_silk", "love_melt", "lava_ribbons", "lava_etched", "orb_illusion", "orb_motion", "grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes", "graf_lofi", "grind_lofi", "eye_swarm", "clay_eyes", "blob_orbit", "blob_tumble", "dream_hills", "bend_tunnel", "grind_lava", "grind_drip", "grind_slime", "grind_pour", "grind_fractal", "love_fractal", "spook_fractal", "frost_fractal", "luck_fractal", "egg_fractal", "july_fractal", "fractal_tunnel", "fractal_spiral", "fractal_lace", "phantom_desk", "love_trance", "luck_trance", "egg_trance", "spook_trance", "july_trance", "glass_strokes", "phantom_grind", "grind_haze", "liquid_mind", "ink_clowns", "ink_friends", "ink_words", "flag_inks", "type_space", "sticker_words", "gore_balls", "hidden_lines", "liquid_lava", "love_liquid", "luck_liquid", "filled_letters", "foil_cone", "glass_orbs", "love_foil", "luck_foil", "love_beams", "love_flowers", "luck_prism")})
STEPS["ribbed_glass"] = 15
STEPS.update({k: 30 for k in ("circle_bloom", "twin_poles", "hoop_halo", "turned_rings", "wire_solids", "disc_rows", "love_bloom", "love_hoops", "love_dial", "love_solids", "love_rows", "spin_halo", "star_petals", "mirror_prism", "beam_rods", "ring_blocks", "wing_fans", "swirl_bloom", "pole_garden", "halo_garden", "star_garden", "mirror_square", "beam_burst", "deco_fans", "whirl_garden", "spiral_blocks", "love_burst", "love_spiral", "mirror_melt", "liquid_disc", "glow_cells", "chroma_orbs", "drop_flame", "ray_lattice", "eye_trip", "hex_maze", "moire_bloom", "love_trip")})
STEPS.update({k: 30 for k in ("brick_models", "brick_town", "brick_land", "brick_letters", "brick_animals", "brick_rides", "brick_holidays", "brick_rooms", "brick_shapes", "brick_own", "brick_free", "brick_business", "brick_waves")})
STEPS["brick_mosaic"] = 12
LIVE.update({k: v for v, K in {"the word is sprayed on, one color after the other": ("bling_air", "bling_loveair"), "the foil shimmers, its colors run": ("bling_holo", "bling_lovefoil", "bling_holoicon", "bling_holoset", "bling_loveicon", "bling_loveset", "bling_holopage", "bling_holonumber", "bling_holohalloween", "bling_holoxmas", "bling_holoeaster", "bling_holoparty", "bling_holospace", "bling_holozodiac", "bling_hologadgets", "bling_holoshapes", "bling_hololucky", "bling_holotile", "bling_holozoo", "bling_holosea", "bling_holoabc", "bling_holoframe")}.items() for k in K})
STEPS.update(bling_air=60, bling_holo=60, bling_loveair=60, bling_lovefoil=60, bling_holoicon=60, bling_holoset=60, bling_loveicon=60, bling_loveset=60, bling_holopage=60, bling_holonumber=60, bling_holohalloween=60, bling_holoxmas=60, bling_holoeaster=60, bling_holoparty=60, bling_holospace=60, bling_holozodiac=60, bling_hologadgets=60, bling_holoshapes=60, bling_hololucky=60, bling_holotile=60, bling_holozoo=60, bling_holosea=60, bling_holoabc=60, bling_holoframe=60, rb_pal=60, rb_sheet=60, rb_word=60, skull_air=60, skull_gang=60)
LIVE.update({k: "the skulls turn their heads, the smoke drifts" for k in ("skull_air", "skull_gang")})
LIVE.update({k: "the rainbow runs through them" for k in ("rb_pal", "rb_sheet", "rb_word")})
STEPS.update(brick_tunnel=60, brick_rings=60, brick_vortex=60, brick_beat=60, brick_flip=60, brick_hop=60, brick_weave=60, brick_pyramids=60, brick_spirals=60, brick_paths=60, brick_fractal=60, brick_loops=60, brick_melt=60, brick_pop=60, brick_stack=60, brick_wall=60, brick_ship=60, brick_castle=60, brick_volcano=60, brick_rocket=60, brick_fair=60, brick_snakes=60, brick_maze=60, brick_traffic=60, brick_falls=60, brick_fireworks=60, brick_bouquet=60, brick_food=60, brick_afloat=60, brick_twist=60, brick_gears=60, brick_layers=60, brick_tiles=60, brick_balloons=60, brick_cake=60, brick_bloom=60, brick_parade=60, toy_plush=30, toy_treats=30, toy_domino=60, brick_train=60, brick_sea=60, brick_rows=60, toy_beads=60, toy_pegs=60, toy_balls=60, toy_cubes=60, brick_orbit=60, brick_isles=60, brick_echo=60, brick_burst=60, brick_skyline=60, brick_volt=60, brick_fire=60, brick_surge=60, brick_waves=60, brick_rain=60, brick_blob=60, brick_lava=60, brick_planets=60, brick_drift=60)      # held by the style itself, 8 or 12 times a second (bricks5.Film)
STEPS.update(brick_rain=60, brick_frame=60, brick_kit=60, brick_alphabet=60, brick_sign=12, brick_map=12)                      # these glide, and loop
STEPS.update(metal_volt=30, metal_laser=60, metal_blaze=30, grind_marbles=60, haze_marbles=60, grind_mirrors=60, dot_eyes=30, graf_lofi=15, grind_lofi=15, eye_swarm=30, clay_eyes=30, blob_orbit=30, blob_tumble=30, dream_hills=60, zoom_frames=60, fractal_dive=60, fractal_morph=60, fractal_grow=60, lava_classic=60, bend_tunnel=60, fractal_tunnel=60, grind_fractal=60, love_fractal=60, spook_fractal=60, frost_fractal=60, luck_fractal=60, egg_fractal=60, july_fractal=60, grind_lava=60, grind_drip=60, grind_slime=60, grind_pour=60, fractal_spiral=60, fractal_lace=60, orb_motion=60, ink_clowns=60, ink_friends=60, ink_words=60, flag_inks=60, liquid_mind=60, cmyk_blobs=60, dither_blobs=60, blob_type=60)                    # these glide; only their shapes change in steps (clay.py)
STEPS.update(heat_vision=15, copy_drag=15, head_forms=15, head_wild=15, head_many=15, head_drank=30, head_odd=15, head_dream=15, head_trip=15, head_flow=15, hand_odd=15, hand_pair=15, hand_palm=15, hand_love=15, hand_spa=15, hand_ai=15, hand_scan=15, hand_dither=15, hand_poster=15)
_GLIT = ("glit_name", "glit_love", "glit_cute", "glit_script", "glit_pic", "glit_wall", "glit_mosaic", "glit_page", "emo_words", "emo_bones", "emo_talk", "emo_heart", "emo_neon", "emo_strip", "gang_iced", "gang_plate", "gang_cash", "gang_crown", "gang_ride", "gang_grill", "gang_dice", "gang_spin", "gang_wall", "glit_fire", "emo_fire", "gang_fire")
LIVE.update({k: "the glitter flickers and the stars blink, a few pictures a second as in an old GIF" for k in _GLIT})
STEPS.update({k: 30 for k in _GLIT})
STEPS["tiny_signs"] = STEPS["sign_figures"] = 15
STEPS["scribble_heads"] = 8                                                   # as if drawn by hand, one picture after another
STEPS["soft_orbs"] = STEPS["foil_letters"] = STEPS["glass_orbs"] = STEPS["love_foil"] = STEPS["luck_foil"] = 15
STEPS.update({k: 8 for k, how in LIVE.items() if how == _TOWN})


def stepped(style, tt, secs):
    """The moment that is shown at the loop time tt."""
    n = STEPS.get(style)
    if not n or tt is None:
        return tt
    n = max(1, round(n * secs))
    return math.floor(tt * n + 1e-6) / n


MOTIONS = {"auto": "Auto (suits the design)", "none": "No camera move", "pan_left": "Slow pan left",
           "pan_right": "Slow pan right", "pan_up": "Slow pan up", "pan_down": "Slow pan down",
           "drift": "Slow diagonal drift", "push_in": "Slow push in (zoom in)", "pull_out": "Slow pull out (zoom out)",
           "push_pan": "Push in while panning", "roll": "Slow roll (turns a few degrees)", "side": "A little to the sides (logos, underground)", "sway": "3D tilt, side to side (logos, underground, bling)", "nod": "3D tilt, up and down (metal logos, graffiti, bling)",
           "circle": "3D tilt, round and round (metal logos, graffiti, bling)", "float": "Hover and tilt (metal logos, graffiti, bling)", "wiggle": "Wiggle (metal logos, graffiti, bling)", "bang": "Headbang (metal logos, graffiti, bling)", "quake": "Earthquake (metal logos, graffiti, bling)",
           "hover": "Hover (metal logos, graffiti, bling)", "spin": "Spin 360° (underground)", "slam": "Slam in, line by line (bling)", "drop": "Slam down from above (bling)", "letters": "Slam in, letter by letter (bling)", "crash": "Crash together from both sides (bling)", "stomp": "Stomp to the beat (bling)", "beat": "Bounce to a beat (bling)", "sweep": "Light sweep (bling)", "swing": "Swing like a pendant (bling)", "screw": "Chopped and slowed (bling)"}
SIZES = {"4k": ("4K 3840×2160", 3840), "hd": ("HD 1920×1080", 1920)}
FPS = [60, 50, 30, 25, 24]
FORMATS = {"mp4": "MP4 (H.264)", "gif": "GIF (small, loops by itself)", "mov": "MOV (ProRes 422 HQ, very large files)"}
QUALITY = {"high": ("High", 14), "small": ("Small file (looks the same)", 18), "standard": ("Smallest file", 22)}
ENCODERS = {"auto": "Auto (graphics card if it can)", "gpu": "Graphics card (NVIDIA NVENC)", "cpu": "Processor only (x264)"}
SHAPES = {"wide": "As designed", "vertical": "9:16 vertical (Shorts, Reels, TikTok)", "square": "1:1 square"}
SHAPE_TAG = {"wide": "", "vertical": "_vertical", "square": "_square"}


def shape_dims(W, H, shape):
    """The design size for a video shape: the same scene laid out again for 9:16 or 1:1 (designs adapt to any size)."""
    L = max(W, H)
    if shape == "vertical":
        return int(round(L * 9 / 16)), L
    if shape == "square":
        return L, L
    return W, H


def _interest(doc, side=240):
    """Where the eye goes in a design: (centroid x, centroid y, share of interest touching the left/right edges,
    share touching top/bottom), as fractions. Interest = detail and contrast against a blurred copy, so smooth
    background gradients count for nothing and the subject (dots, lines, glowing parts, text) counts."""
    from .export import render
    np, cv2 = _np, _cv2
    img = np.asarray(render(doc, side, supersample=1).convert("RGB"))
    h, w = img.shape[:2]
    blur = cv2.GaussianBlur(img, (0, 0), max(4, w / 18))
    m = cv2.absdiff(img, blur).max(axis=2).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 2)
    m = np.where(m > 12, m, 0)
    tot = float(m.sum())
    if tot <= 0:
        return 0.5, 0.5, 0.0, 0.0
    ys, xs = np.mgrid[0:h, 0:w]
    cx, cy = float((m * xs).sum() / tot / w), float((m * ys).sum() / tot / h)
    bx, by = max(1, int(w * 0.04)), max(1, int(h * 0.04))
    ex_ = float((m[:, :bx].sum() + m[:, -bx:].sum()) / tot)
    ey_ = float((m[:by, :].sum() + m[-by:, :].sum()) / tot)
    return cx, cy, ex_, ey_


def frame_for(mod, style, seed, W, H, mood, season, params, shape, made=None):
    """How to make a vertical or square video of this design: (canvas W, canvas H, crop window or None).
    The design laid out for the new shape is used when its subject sits near the middle and clear of the sides;
    otherwise it is drawn on a roomier canvas and the window follows the subject (an off-centre torus gets centred).
    made: takes up the design that was drawn for it, by its size, so that it need not be drawn again."""
    w, h = shape_dims(W, H, shape)
    if shape == "wide":
        return w, h, None
    _load_cv()
    from . import batch
    try:
        made = {} if made is None else made
        made[w, h] = batch.make_one(mod, style, seed, w, h, mood, season, params)
        cx, cy, ex_, _ey = _interest(made[w, h][0])
        if abs(cx - 0.5) < 0.1 and ex_ < 0.06:
            return w, h, None
        gw = int(round(h * (3 / 4 if shape == "vertical" else 4 / 3)))     # roomier: 3:4 for vertical, 4:3 for square
        made[gw, h] = batch.make_one(mod, style, seed, gw, h, mood, season, params)
        gx, gy, gex, _gey = _interest(made[gw, h][0])
        x0 = min(max(0, int(round(gx * gw - w / 2))), gw - w)
        # keep the roomy version only if the subject ends up nearer the middle and less cut off than before
        c2 = (x0 + w / 2) / gw
        if abs(gx - c2) * gw / w + gex <= abs(cx - 0.5) + ex_:
            return gw, h, (x0, 0, w, h)
    except Exception:
        pass
    return w, h, None


def tile_frame(W, H, shape, ratio=None):
    """The frame a seamless pattern fills: the shape of its page (16:9 for a square page, unless a square was asked for)."""
    if shape in ("vertical", "square"):
        return (9, 16) if shape == "vertical" else (1, 1)
    r = W / H
    if abs(r - 1) < 0.01:
        return (1, 1) if ratio == 1.0 and ratio is not True else (16, 9)
    return next(((a, b) for a, b in ((16, 9), (9, 16)) if abs(r / (a / b) - 1) < 0.03), (W, H))


def looks(W, H, shape, ratio=None, pattern=False):
    """wide, vertical or square: what a finished video really is, for its title and keywords."""
    if shape != "wide":
        return shape
    a, b = tile_frame(W, H, shape, ratio) if pattern else (W, H)
    return "square" if abs(a / b - 1) < 0.01 else "vertical" if a / b < 0.7 else "wide"


def _out_size(size, W, H):
    """Video frame size: the long side is the chosen size (3840 for 4K), even numbers."""
    S = SIZES.get(size, SIZES["4k"])[1]
    if W == H:                                                   # square: 2160×2160 in 4K, 1080×1080 in HD
        side = int(round(S * 9 / 16 / 2)) * 2
        return side, side
    if H > W:
        out_h, out_w = S, int(round(S * W / H / 2)) * 2
    else:
        out_w, out_h = S, int(round(S * H / W / 2)) * 2
    return out_w - out_w % 2, out_h - out_h % 2


GLOW = {**{k: 0.0 for k in _GLIT}, **{"bling_" + k: 0.0 for k in ("diamond", "glitter", "tour", "cover", "chain", "gold", "medal", "duo", "sign", "tags", "label", "pour", "plate", "lines", "halves", "giant", "script", "burn", "bars", "lens", "initial", "floor", "torii", "head", "air", "holo", "love", "loveair", "lovefoil", "holoicon", "holoset", "loveicon", "loveset", "holopage", "holonumber", "holohalloween", "holoxmas", "holoeaster", "holoparty", "holospace", "holozodiac", "hologadgets", "holoshapes", "hololucky", "holotile", "holozoo", "holosea", "holoabc", "holoframe")}, **{"rb_" + k: 0.0 for k in ("pal", "sheet", "word", "print")}, **{"skull_" + k: 0.0 for k in ("air", "gang", "wall")}, "neon_sign": 1.6, "metal_volt": 0.0, "metal_laser": 0.0, "metal_blaze": 0.0, "adult_laptop": 1.4, **{k: 0.0 for k in ("ball_field", "stripe_cloth", "color_flower", "light_lines", "ribbed_glass", "party_letters", "op_cuts", "wave_tiles", "prism_burst", "prism_tiles", "ring_cone", "word_wall", "letter_blocks", "soft_orbs", "foil_letters", "streak_discs", "beam_dots", "ink_mirror", "light_peaks", "liquid_grid", "liquid_page", "liquid_silk", "arrow_map", "quiet_figures", "drift_figures", "flock_figures", "whirl_worlds", "split_solids", "brush_loops", "light_garden", "torn_sun", "pattern_snake", "comb_strokes", "melt_shrooms", "silk_rings", "love_pulse", "love_silk", "love_melt", "lava_ribbons", "lava_etched", "orb_illusion", "orb_motion", "grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes", "graf_lofi", "grind_lofi", "eye_swarm", "clay_eyes", "blob_orbit", "blob_tumble", "dream_hills", "zoom_frames", "fractal_dive", "fractal_morph", "fractal_grow", "lava_classic", "bend_tunnel", "grind_lava", "grind_drip", "grind_slime", "grind_pour", "grind_fractal", "love_fractal", "spook_fractal", "frost_fractal", "luck_fractal", "egg_fractal", "july_fractal", "fractal_tunnel", "fractal_spiral", "fractal_lace", "phantom_desk", "love_trance", "luck_trance", "egg_trance", "spook_trance", "july_trance", "glass_strokes", "phantom_grind", "grind_haze", "liquid_mind", "ink_clowns", "ink_friends", "ink_words", "flag_inks", "type_space", "sticker_words", "gore_balls", "hidden_lines", "liquid_lava", "love_liquid", "luck_liquid", "filled_letters", "foil_cone", "glass_orbs", "love_foil", "luck_foil", "love_beams", "love_flowers", "luck_prism", "ink_layers", "metal_layers", "lava_type", "lava_glass", "lava_tanks", "lava_lab", "lava_layers", "phantom_swirl", "phantom_waves", "phantom_solids", "phantom_icons", "phantom_tiles", "still_spin", "trick_motion", "phantom_lava", "phantom_cubes", "sign_figures", "hatch_city", "glow_word", "linked_letters", "phantom_drip", "phantom_windows", "phantom_city", "love_phantom", "love_vortex", "love_parade", "love_beat", "luck_phantom", "egg_phantom", "phantom_motion", "scribble_heads", "glow_slots", "lava_neon", "tiny_signs", "height_blobs", "hatch_burst", "node_map", "dot_cloth", "dot_clusters", "lava_poster", "lava_lines", "lava_tiles", "lava_windows", "lava_orbs", "blob_lava", "blob_ink", "blob_metal", "os_drag", "wax_type", "blob_type", "os_love", "os_luck", "tri_tunnel", "tile_tunnel", "tunnel_light", "morph_tunnel", "vortex_checks", "twist_grid", "moire_circles", "wave_cycles", "deep_wells", "striped_spheres", "op_bulge_grid", "groovy_rays", "flag_type", "flag_duo", "us_days", "flag_brutal", "city_poster", "type_poster", "dither_blobs", "cmyk_blobs", "lava_flow", "os_kit", "os_windows", "os_desktop", "os_popups", "os_trail", "os_tunnel", "os_storm", "os_words", "os_shell", "os_mandala", "os_braid", "os_things", "os_popout", "os_goo", "os_melt")},
        **{k: 0.25 for k in LIVE if k.startswith(("echo_", "pixel_"))}}              # extra-strong light for neon; other dark designs get 0.55
GLOW.update({k: 0.0 for k in LIVE if k.startswith("brick_")})
GLOW.update(toy_plush=0.0, toy_treats=0.0, toy_domino=0.0, toy_beads=0.0, toy_balls=0.0, toy_cubes=0.0)


def _whole_page(params):
    """Is there an effect on the background? Then nothing smooth is left that could show steps."""
    get = (lambda k: params.get(k, "none")) if isinstance(params, dict) else (lambda k: getattr(params, k, "none"))
    return get("fx_all") != "none" or get("fx_page") != "none"


def _logo_move(params, style, seed):
    from . import sway
    return sway.way(params, style, seed)


def moves(style, category=None):
    """Does a video of this style move without a camera move being asked for? On its own, or as a logo that turns."""
    from . import sway
    return is_live(style, category) or (style in sway.SOLID or style in sway.GRAF) and opencv() is not None


def video_pairs():
    """Every (category, style, weight) that makes a real video on Auto: styles that move on their own, and seamless
    patterns (which slide across one tile). Patterns together get about a quarter of the picks."""
    from . import batch, overlays
    live, pats = [], []
    for cat, (kind, mod) in batch.CATEGORIES.items():
        for st in mod.STYLES:
            if st == "festive" or st in batch.ASKED_ONLY:
                continue
            if (moves(st, cat) and st != "metal_own") or overlays.themed(cat, st):      # moves, or Auto gives it a fitting extra
                live.append((cat, st))
            elif kind == "pattern":
                pats.append((cat, st))
    out = [(c, st, 1.0) for c, st in live]
    if pats:
        w = max(1.0, len(live) / 3) / len(pats)
        out += [(c, st, w) for c, st in pats]
    return out


def t():
    """The loop time 0..1 while a video frame is drawn, else None."""
    return _T.get()


class still:
    """with anim.still(): what is worked out inside is worked out as for the still picture (sizes, colours, places)."""

    def __enter__(o):
        o.tok = _T.set(None)

    def __exit__(o, *_a):
        _T.reset(o.tok)


def wave(k=1, phase=0.0):
    """A value that goes round k times per loop: sin(2*pi*(k*t + phase)); 0 for still pictures."""
    v = _T.get()
    return 0.0 if v is None else math.sin(math.tau * (k * v + phase))


def frac(k=1, offset=0.0):
    """Position 0..1 along something that repeats k times per loop (a pulse travelling along a line)."""
    v = _T.get()
    return None if v is None else (k * v + offset) % 1.0


def seconds():
    """How long the video loop is, in seconds (things that should move at a set speed use it)."""
    return _SECS.get()


# Rounds of colour a second in the motion illusions: from slightly slow to quick, all of them well inside what the eye takes
# for movement, and well below what flickers.
TEMPOS = {None: (1.0, 1.15, 1.3, 1.5), "calm": (0.8, 0.9, 1.0), "lively": (1.5, 1.65, 1.8)}


PACE = {"slow": 0.8, "normal": 1.2, "fast": 1.8}          # when the user asks for a speed


def way():
    """1, or -1 when the colours are to run the other way."""
    return -1 if _ILLU.get()[1] == "back" else 1


def tempo():
    """How fast the colours of this design turn: every design has a speed of its own."""
    asked = PACE.get(_ILLU.get()[0])
    if asked:
        return asked
    pool = TEMPOS.get(_ACT.get()) or TEMPOS[None]
    return pool[(int(_SEED.get() or 0) * 2654435761 >> 7) % len(pool)]


def per_loop(period_s):
    """How many times something that takes about period_s seconds fits into the loop (at least once): a whole number,
    so it still loops seamlessly."""
    return max(1, int(round(_SECS.get() / max(0.1, period_s))))


def relay(period_s, most=5, least=1):
    """For things that take longer than the loop lasts: (g, k). A row of g equal things, each of which moves on by k places in
    one loop, looks the same at the end as at the start, and each takes about period_s seconds for the whole way."""
    secs = max(0.1, _SECS.get())
    return min(((g, k) for g in range(least, most + 1) for k in range(1, 9) if math.gcd(g, k) == 1), key=lambda q: abs(math.log(secs * q[0] / q[1] / period_s)) + 0.015 * q[0])


def variant(options):
    """Which kind of movement a live design uses in a video. Options are listed calm first, lively last; Auto picks
    one per design (the same one for every frame)."""
    v = _ACT.get()
    if v == "calm":
        return options[0]
    if v == "lively":
        return options[-1]
    import zlib
    return options[zlib.crc32(f"{_SEED.get()}|{'/'.join(options)}".encode()) % len(options)]


def is_live(style, category=None):
    """Does this style move on its own in videos? (category: for style names that several categories share.)"""
    from . import fx
    if category:
        if fx.recipe_for(style, category) is not None:
            return True
        if style in fx.ONLY and fx.ONLY[style] != category:
            return False
        return style in LIVE
    return style in LIVE or style in fx.FX or any(style in r for r in fx.FX_CAT.values())


def torn(params, category=None):
    """Data mosh and its like move in a video, also on a design that stands still. (Tiles take no effects.)"""
    from . import batch, elements_fx, glitches
    if category in batch.CATEGORIES and batch.CATEGORIES[category][0] in ("pattern", "icons") or category == "Flags of the world":
        return False
    get = (lambda k: params.get(k)) if isinstance(params, dict) else (lambda k: getattr(params, k, None))
    if category in ("Metal band logos", "Graffiti writing", "Bling lettering"):                  # (these see to it themselves: mosh.split)
        return bool(elements_fx.picked(get("fx_e_own") or "")) and any(k in glitches.NAMES for k in elements_fx.picked(get("fx_e_own")).values())
    return any(k in glitches.NAMES for k in [get(k) for k in ("fx_all", "fx_logo", "fx_page", "fx_balls")] + list(elements_fx.picked(get("fx_e_own") or "").values()))


def reframe(doc, frame):
    """Crop a design drawn on a roomier canvas to the window (x0, y0, w, h): a vertical or square video framed on its
    subject. Vector shapes just shift, so nothing loses sharpness."""
    if not frame:
        return doc
    x0, y0, w, h = frame
    if x0 or y0:
        for _n, shapes in doc.layers:
            for sh in shapes:
                sh.path = sh.path.map(lambda x, y: (x - x0, y - y0))
        if getattr(doc, "gems", None) or getattr(doc, "stars", None):
            doc.gems, doc.stars, doc.field = [(x - x0, y - y0, *q) for x, y, *q in doc.gems], [(x - x0, y - y0, r) for x, y, r in doc.stars], None
        if getattr(doc, "fx", None):
            doc.fx["flares"] = [(x - x0, y - y0, *q) for x, y, *q in doc.fx["flares"]]
            doc.fx["run"] = [(P - (x0, y0), *q) for P, *q in doc.fx["run"]]
        if getattr(doc, "hero", None):
            from .overprint import SC
            doc.hero = [[(int(x - x0 * SC), int(y - y0 * SC)) for x, y in r] for r in doc.hero]
        if callable(getattr(doc, "paint", None)):
            full, W0, H0 = doc.paint, doc.width, doc.height

            def cut(a, b):
                k = a / w
                return full(round(W0 * k), round(H0 * k)).crop((round(x0 * k), round(y0 * k), round(x0 * k) + a, round(y0 * k) + b))
            doc.paint = cut
    doc.width, doc.height = w, h
    return doc


# Most moving styles draw the same picture at every moment and only move it afterwards (the fx recipes). Those are drawn
# once per process and copied for each frame, instead of running the whole design again 600 times per video.
_DRAWN = {}        # key -> pickled (doc, info, meta) for designs whose drawing doesn't depend on time
_TIMED = {}        # key -> True when the drawing itself changes with time


def _alike(a, b):
    """Are two designs the same drawing? Stops at the first difference."""
    if (a.width, a.height, a.background) != (b.width, b.height, b.background) or len(a.layers) != len(b.layers):
        return False
    for (n, S), (m, T) in zip(a.layers, b.layers):
        if n != m or len(S) != len(T):
            return False
        for s, t in zip(S, T):
            if s.fill != t.fill or s.stroke != t.stroke or round(s.width or 0, 3) != round(t.width or 0, 3) or s.path.cmds != t.path.cmds:
                return False
    return True


def _base_design(mod, style, seed, W, H, mood, season, params, act, secs):
    """(doc, info, meta) before any movement, from the per-process cache when the drawing ignores time; when it doesn't, the
    drawing for this moment if it had to be made to find that out, else None."""
    import pickle
    from . import batch, fx, glide
    key = (getattr(mod, "__name__", str(mod)), style, seed, W, H, mood, season, repr(params), act, secs)
    if key in _TIMED or style in glide.STYLES:
        return None
    if key not in _DRAWN:
        first, same, now, seen = None, True, _T.get(), None
        ways = (0.0, 0.37, 0.71)                                 # draw at three moments: identical means time plays no part
        if now not in ways and fx.recipe_for(style, None, getattr(mod, "__name__", None)) is None:
            ways = (now, *ways)                                  # it most likely moves by itself: begin with the picture that is asked for
        for probe in ways:
            tok = _T.set(probe)
            try:
                d = batch.make_one(mod, style, seed, W, H, mood, season, params)
            finally:
                _T.reset(tok)
            if probe == now:
                seen = d
            if first is None or probe == 0.0 and _alike(first[0], d[0]):
                first = d
            elif not _alike(first[0], d[0]):
                same = False
                break
        if not same:
            _TIMED[key] = True
            return seen
        if len(_DRAWN) > 4:
            _DRAWN.clear()
        _DRAWN[key] = pickle.dumps(first, protocol=pickle.HIGHEST_PROTOCOL)
    return pickle.loads(_DRAWN[key])


# illusions in which nothing but the colours moves: drawn once, then only recoloured
TURNING = {"phantom_motion", "phantom_swirl", "phantom_waves", "phantom_solids", "phantom_icons", "phantom_tiles", "phantom_cubes", "phantom_lava", "love_phantom", "luck_phantom", "egg_phantom", "love_vortex", "love_parade", "love_beat", "love_pulse", "love_trance", "luck_trance", "egg_trance", "spook_trance", "july_trance", "phantom_windows", "phantom_desk", "phantom_grind", "grind_haze"}
_TURNED = {}


def _turned(mod, style, seed, W, H, mood, season, params, tt, secs):
    """The design with its colours turned on to time tt."""
    from . import batch
    from .core import Doc, Shape
    from .geoart76 import Tint, _gone
    key = (style, seed, W, H, mood, repr(season), repr(params), secs, tempo())
    if key not in _TURNED:
        _TURNED.clear()
        _TURNED[key] = (*batch.make_one(mod, style, seed, W, H, mood, season, params), _gone(tt, secs))
    old, info, meta, at = _TURNED[key]
    on = at - _gone(tt, secs)
    doc = Doc(old.width, old.height, old.background, old.clip)
    if getattr(old, "hero", None):
        doc.hero = old.hero
    for name, shapes in old.layers:
        doc.layer(name).extend(Shape(q.path, q.fill.turned(on), q.stroke, q.width, q.cap, q.join, q.evenodd) if isinstance(q.fill, Tint) else q for q in shapes)
    return doc, dict(info), dict(meta)


def _in_time(doc, p, tt, seed, act, secs, illu):
    """A picture that is painted is painted later, when draw() is over: it is to know the time, the length and the settings of the video even then."""
    look = getattr(doc, "paint", None)
    if look is None:
        return
    look = getattr(look, "plain", look)
    from . import params as _pp
    p = p if isinstance(p, _pp.RenderParams) else _pp.RenderParams.from_dict(p or {})

    def paint(w, h):
        toks = [(v, v.set(q)) for v, q in ((_T, tt), (_SEED, seed), (_ACT, act if act in ("calm", "lively", "clay") else None), (_SECS, secs), (_ILLU, illu))]
        tok = _pp.use(p)
        try:
            return look(w, h)
        finally:
            _pp.reset(tok)
            for v, q in toks:
                v.reset(q)
    paint.plain = look
    doc.paint = paint


def draw(mod, style, seed, W, H, mood, season, params, tt, act=None, secs=10.0, frame=None):
    """The design at loop time tt (None = the still picture). frame: a crop window, see reframe()."""
    from . import batch
    from . import press
    params = press.settle(params, style, seed)
    tok, tok2, tok3, tok4 = _T.set(tt), _SEED.set(seed), _ACT.set(act if act in ("calm", "lively", "clay") else None), _SECS.set(secs)
    ask = (lambda k: params.get(k, "auto")) if isinstance(params, dict) else (lambda k: getattr(params, k, "auto"))
    tok5 = _ILLU.set((ask("illu_speed"), ask("illu_way")))
    try:
        base = None
        if tt is not None and style in TURNING and not TILT.get() and not (style in ("phantom_grind", "grind_haze") and press.wanted(params)):
            base = _turned(mod, style, seed, W, H, mood, season, params, tt, secs)
        elif tt is not None:
            try:
                base = _base_design(mod, style, seed, W, H, mood, season, params, act, secs)
            except Exception:
                base = None
        doc, info, meta = base if base is not None else batch.make_one(mod, style, seed, W, H, mood, season, params)
        if tt is not None:                                       # layer-based movement for styles with an fx recipe
            from . import fx
            fx.apply(style, doc, getattr(mod, "__name__", None))
        reframe(doc, frame)
        from . import elements_fx
        parts = elements_fx.start(doc, params) if tt is not None else None    # (parts picked by hand)
        if tt is not None and press.wanted(params) and press.takes(style) and info.get("kind") not in ("pattern", "icons"):
            from . import params as _pp
            tok6 = _pp.use(params if isinstance(params, _pp.RenderParams) else _pp.RenderParams.from_dict(params or {}))
            try:
                press.dress(doc, None, style, seed)
            finally:
                _pp.reset(tok6)
        if parts:
            from . import params as _pp
            tok6 = _pp.use(params if isinstance(params, _pp.RenderParams) else _pp.RenderParams.from_dict(params or {}))
            try:
                elements_fx.lay(doc, None, parts, style, seed)
            finally:
                _pp.reset(tok6)
        _in_time(doc, params, tt, seed, act, secs, (ask("illu_speed"), ask("illu_way")))
        return doc, info, meta
    finally:
        _T.reset(tok)
        _SEED.reset(tok2)
        _ACT.reset(tok3)
        _SECS.reset(tok4)
        _ILLU.reset(tok5)


# ------------------------------------------------------------------------------------------------ camera
SLOW_PUSH = {"adult_laptop"}
PAN = {"pan_left": (1, 0), "pan_right": (-1, 0), "pan_up": (0, 1), "pan_down": (0, -1)}   # which way the view travels


def _camera(motion, tt, amp):
    """(dx, dy, zoom, roll) for the crop at time tt (0..1): always one way, at a steady speed. amp = how far it travels."""
    u = tt * 2 - 1                                               # -1 .. 1 across the clip
    if motion.endswith("_slow"):                                 # the slow moves added on top of moving lights
        motion = motion[:-5]
    if motion in PAN:
        sx, sy = PAN[motion]
        return -sx * amp * u, -sy * amp * u, 1.0, 0.0
    if motion == "drift":
        return amp * 0.8 * u, amp * 0.55 * u, 1.0, 0.0
    if motion == "push_pan":
        return amp * 0.7 * u, 0.0, 1.0 + amp * tt * 1.6, 0.0
    if motion in ("push_in", "push_in_slow"):
        return 0.0, 0.0, 1.0 + amp * tt * 2, 0.0
    if motion == "pull_out":
        return 0.0, 0.0, 1.0 + amp * (1 - tt) * 2, 0.0
    if motion == "roll":                                         # turns 4 degrees over the clip, zoomed in to hide the corners
        return 0.0, 0.0, 1.12, math.radians(2.0) * u
    return 0.0, 0.0, 1.0, 0.0


# slow one-way camera moves that Auto adds on top of moving lights now and then, for variety (never back and forth)
SLOW_MOVES = ["push_in_slow", "pull_out_slow", "pan_left_slow", "pan_right_slow", "drift_slow"]


def plan(style, kind, motion="auto", extra=None, category=None, seed=0, act=None, logo="auto", mosh=False):
    """What a video of this design does: (camera, loops). None = skip it (Auto leaves designs that don't move alone).
    extra: a moving overlay (snow, fireworks, hearts) makes any design worth a looping video.
    A design that moves on its own also gets a slow camera move: always when Movement is Lively, about a third of the
    time on Auto, never on Calm (then the clip loops seamlessly)."""
    from . import sway
    live = is_live(style, category) or bool(extra) or mosh
    if motion in sway.SHOWS and style not in sway.BLING | sway.SOLID or motion in sway.SPINS and style not in sway.ROUND:
        motion = "auto"
    if motion in sway.TURNS:
        if sway.can(style) and opencv() is not None:
            return sway.fits(style, motion), True
        motion = "auto"                                          # nothing else can be turned
    if motion == "auto" and sway.can(style):                     # chosen with the design, on the Create page
        if logo in sway.WAYS and opencv() is not None:
            return sway.fits(style, sway.WAYS[logo]), True
        if logo == "still":
            return ("none", True) if live or style in sway.BLING else None
        if logo == "camera":
            import zlib
            return SLOW_MOVES[zlib.crc32(f"{seed}|{style}|logo".encode()) % len(SLOW_MOVES)][:None if style in sway.RELIEF else -5], False
    if motion == "auto" and logo == "camera" and style in ("graf_lofi", "grind_lofi"):
        import zlib
        return SLOW_MOVES[zlib.crc32(f"{seed}|{style}|logo".encode()) % len(SLOW_MOVES)], False
    if motion == "auto":
        if (style in sway.SOLID or style in sway.MODELS) and opencv() is not None:
            return "hover" if style in sway.MANY else "sway", True
        if style in sway.GRAF and opencv() is not None:
            return "hover", True
        if style in STEPS:                                       # these keep the frame still
            return "none", True
        if style in SLOW_PUSH:                                   # these look best with a very slow push in
            return "push_in_slow", False
        if live:
            import zlib
            h = zlib.crc32(f"{seed}|{style}|cam".encode())
            if kind == "pattern":                                # patterns: colours glide, the frame stays put
                return "none", True
            if act == "lively" or (act != "calm" and h % 100 < 35):
                return SLOW_MOVES[(h >> 8) % len(SLOW_MOVES)], False
            return "none", True
        return None
    if kind == "pattern":                                        # no sliding or scrolling patterns in video, whatever
        return "none", True                                      # was asked for: they change colour in place instead
    if motion == "tile":                                         # (an old draft of a sliding pattern)
        return "none", True
    if motion == "none" and extra:
        return "none", True
    if motion == "none":
        return ("none", True) if live else None
    return motion, False


_cv2 = _np = None           # OpenCV moves and blurs 4K frames 20-60 times faster than Pillow (falls back to Pillow)
_cv_tried = False


def opencv():
    """OpenCV, or None where there is none (the phone page)."""
    _load_cv()
    return _cv2


def _load_cv():
    """Load OpenCV the first time a video needs it (not at start-up: the design code imports this module)."""
    global _cv2, _np, _cv_tried
    if not _cv_tried:
        _cv_tried = True
        try:
            import cv2
            import numpy
            _cv2, _np = cv2, numpy
        except Exception:
            _cv2 = _np = None


def _as_np(img):
    return img if _np is not None and isinstance(img, _np.ndarray) else _np.asarray(img)


def _crop(img, out_w, out_h, dx, dy, zoom, roll, margin):
    """A moved, zoomed (and slightly turned) crop of img (which is `margin` times larger than the output) scaled to
    out_w x out_h, with sub-pixel precision so slow moves glide instead of stepping. Returns a numpy array (OpenCV) or a
    PIL image."""
    _load_cv()
    if _cv2 is not None:
        a = _as_np(img)
        H, W = a.shape[:2]
    else:
        W, H = img.size
    cw, ch = W / margin / zoom, H / margin / zoom
    cx = W / 2 + dx * W / margin * 0.5
    cy = H / 2 + dy * H / margin * 0.5
    sx, sy = cw / out_w, ch / out_h
    ca, sa = math.cos(roll), math.sin(roll)
    # output pixel (X, Y) -> source: centre + rotation of the scaled offset from the output centre
    m00, m01 = sx * ca, -sy * sa
    m10, m11 = sx * sa, sy * ca
    ox, oy = out_w / 2, out_h / 2
    b0 = cx - (m00 * ox + m01 * oy)
    b1 = cy - (m10 * ox + m11 * oy)
    if _cv2 is not None:
        M = _np.float32([[m00, m01, b0], [m10, m11, b1]])
        return _cv2.warpAffine(a, M, (out_w, out_h), flags=_cv2.INTER_LINEAR | _cv2.WARP_INVERSE_MAP, borderMode=_cv2.BORDER_REPLICATE)
    from PIL import Image
    return img.transform((out_w, out_h), Image.AFFINE, (m00, m01, b0, m10, m11, b1), resample=Image.BICUBIC)


def _tile_frames(img, repeats, n, out=None):
    """Frames of a seamless pattern sliding diagonally by exactly one tile: the last frame leads straight into the first.
    out: (w, h) of the video when it differs from the pattern (square patterns fill a 16:9 frame)."""
    _load_cv()
    W, H = img.size
    tw, th = W / repeats, H / repeats
    if out and out != (W, H):
        ow, oh = out
        if _cv2 is not None:
            a = _as_np(img)
            reps = (int(oh // H) + 2, int(ow // W) + 2, 1)
            big = _np.tile(a, reps)
            for k in range(n):
                f = k / n
                M = _np.float32([[1, 0, tw * f], [0, 1, th * f]])
                yield _cv2.warpAffine(big, M, (ow, oh), flags=_cv2.INTER_LINEAR | _cv2.WARP_INVERSE_MAP)
            return
        from PIL import Image
        big = Image.new("RGB", (W * (int(ow // W) + 2), H * (int(oh // H) + 2)))
        for i in range(big.width // W):
            for j in range(big.height // H):
                big.paste(img, (i * W, j * H))
        for k in range(n):
            f = k / n
            yield big.transform((ow, oh), Image.AFFINE, (1, 0, tw * f, 0, 1, th * f), resample=Image.BICUBIC)
        return
    if _cv2 is not None:
        a = _as_np(img)
        big = _np.tile(a, (2, 2, 1))
        for k in range(n):
            f = k / n
            M = _np.float32([[1, 0, tw * f], [0, 1, th * f]])
            yield _cv2.warpAffine(big, M, (W, H), flags=_cv2.INTER_LINEAR | _cv2.WARP_INVERSE_MAP)
        return
    from PIL import Image
    big = Image.new("RGB", (W * 2, H * 2))
    for i in range(2):
        for j in range(2):
            big.paste(img, (i * W, j * H))
    for k in range(n):
        f = k / n
        yield big.transform((W, H), Image.AFFINE, (1, 0, tw * f, 0, 1, th * f), resample=Image.BICUBIC)


# ------------------------------------------------------------------------------------------------ frames in workers
SS = 2              # supersampling of live frames (the Cairo renderer draws them at 1x with its own smoothing)
_BASE = {}          # per worker: (job key) -> (number of still layers, supersampled picture of them)


def _layer_sig(shapes):
    return hash(tuple((tuple(tuple(c) for c in sh.path.cmds), sh.fill, sh.stroke, round(sh.width, 4)) for sh in shapes))


def _still_prefix(a, b):
    """How many bottom layers are the same in two frames (those are drawn once and reused)."""
    if getattr(a, "paint", None) is not None:                                  # a picture, not shapes
        return 0
    k = 0
    for (na, sa), (nb, sb) in zip(a.layers, b.layers):
        if na != nb or len(sa) != len(sb) or _layer_sig(sa) != _layer_sig(sb):
            break
        k += 1
    return k


_LAST = {}          # per worker: the frame drawn last, for styles whose pictures are held while an extra moves on


def _as_np_loaded(raw, w, h):
    _load_cv()
    return _np.frombuffer(raw, _np.uint8).reshape(h, w, 3)


def _frame_jobs(many):
    """Worker: a few frames in a row, which share what is drawn for them (glide.py)."""
    return [_frame_job(args) for args in many]


def _frame_job(args):
    """Worker: draw one live frame and return its RGB bytes."""
    category, style, seed, W, H, mood, season, params, tt, rw, out_w, out_h, motion, amp, margin, nstill, ct, gl, act, secs, ex = args[:21]
    frame = args[21] if len(args) > 21 else None
    te = args[22] if len(args) > 22 else tt                      # extras and picture effects glide, also over held frames
    if ex and motion == "none":
        lk = (category, style, seed, W, H, mood, season, repr(params), tt, rw, secs, act, frame)
        if _LAST.get("key") != lk:
            _LAST["img"] = _as_np_loaded(_frame_job(args[:20] + (None, frame)), out_w, out_h)
            _LAST["key"] = lk
        from . import overlays
        return overlays.apply(_LAST["img"].copy(), ex, te, seed, secs).tobytes()
    from . import batch
    from .core import Doc
    from .export import render
    mod = batch.CATEGORIES[category][1]
    from . import glide, sway
    if glide.usable(style, params, motion):                      # its things are cut out once, and then only moved
        img = glide.frame(mod, style, seed, W, H, mood, season, params, tt, act, secs, frame, rw)
        if img.shape[:2] != (out_h, out_w):
            img = _crop(img, out_w, out_h, *_camera(motion, ct, amp), margin)
        return (bloom(img, gl) if gl else img).tobytes()
    card = motion if motion in sway.TURNS and style in sway.CARD else None
    if motion in sway.TURNS and not card:                        # glides, whatever the steps of its colours are
        tok = TILT.set(sway.posed(params, te, secs, motion))
        try:
            doc, info, meta = draw(mod, style, seed, W, H, mood, season, params, tt, act, secs, frame)
        finally:
            TILT.reset(tok)
        nstill, motion = 0, "none"
    else:
        doc, info, meta = draw(mod, style, seed, W, H, mood, season, params, tt, act, secs, frame)
    if nstill:
        key = (category, style, seed, W, H, mood, season, repr(params), rw, nstill, frame)
        if key not in _BASE:
            _BASE.clear()
            still = Doc(doc.width, doc.height, doc.background)
            still.layers = doc.layers[:nstill]
            _BASE[key] = render(still, rw, supersample=SS, keep_ss=True)
        moving = Doc(doc.width, doc.height, doc.background)
        moving.layers = doc.layers[nstill:]
        img = render(moving, rw, supersample=SS, base=_BASE[key])
    else:
        img = render(doc, rw, supersample=SS)
    if card:
        _load_cv()
        img = sway.card(_as_np(img), out_w, out_h, *sway.posed(params, te, secs, card))
    elif not (motion == "none" and img.size == (out_w, out_h)):
        img = _crop(img, out_w, out_h, *_camera(motion, ct, amp), margin)
    if ex:
        from . import overlays
        _load_cv()
        img = overlays.apply(_as_np(img), ex, tt, seed, secs)
    return (bloom(img, gl) if gl else img).tobytes()


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        from shutil import which
        exe = which("ffmpeg")
        if exe:
            return exe
        raise RuntimeError("ffmpeg isn't available (the imageio-ffmpeg package is missing)")


# ------------------------------------------------------------------------------------------------ finishing
def bloom(img, strength=0.55, threshold=120):
    """Real glow: the bright parts of the frame, blurred wide at quarter size and screened back over it. Makes neon,
    city lights and data pulses look like light instead of a stack of rings, and softens stepped glow edges."""
    _load_cv()
    if strength <= 0:
        return img
    if _cv2 is not None:
        a = _as_np(img)
        h, w = a.shape[:2]
        q = _cv2.resize(a, (max(1, w // 4), max(1, h // 4)), interpolation=_cv2.INTER_AREA)
        k = 255.0 / max(1, 255 - threshold) * strength
        hot = _np.clip((q.astype(_np.float32) - threshold) * k, 0, 255)
        r = max(2.0, w / 4 / 160)
        glow = _cv2.GaussianBlur(hot, (0, 0), r) + _cv2.GaussianBlur(hot, (0, 0), r * 4)
        glow = _cv2.resize(_np.clip(glow, 0, 255).astype(_np.uint8), (w, h), interpolation=_cv2.INTER_LINEAR)
        # screen blend in 8-bit: 255 - (255 - a) * (255 - glow) / 255
        out = _cv2.bitwise_not(_cv2.multiply(_cv2.bitwise_not(_np.ascontiguousarray(a)), _cv2.bitwise_not(glow), scale=1 / 255.0))
        return out
    from PIL import Image, ImageChops, ImageFilter
    w, h = img.size
    q = img.resize((max(1, w // 4), max(1, h // 4)), Image.BOX)
    k = 255.0 / max(1, 255 - threshold)
    lut = [int(max(0, v - threshold) * k * strength) for v in range(256)] * 3
    hot = q.point(lut)
    r = max(2.0, w / 4 / 160)                                    # about 1/40 of the frame width at full size
    glow = ImageChops.add(hot.filter(ImageFilter.GaussianBlur(r)), hot.filter(ImageFilter.GaussianBlur(r * 4)))
    return ImageChops.screen(img, glow.resize((w, h), Image.BILINEAR))


def glow_amount(style, bg):
    """How much bloom a design gets: only dark designs glow."""
    from .core import luminance
    try:
        dark = luminance(bg or "#FFFFFF") < 0.3
    except Exception:
        dark = False
    return GLOW.get(style, 0.55) if dark else 0.0


_NVENC = {}


def nvenc_ok():
    """True if ffmpeg can encode H.264 on an NVIDIA graphics card here (checked once)."""
    if "ok" not in _NVENC:
        try:
            flags = 0x08000000 if os.name == "nt" else 0
            r = subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1",
                                "-frames:v", "2", "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True, timeout=30, creationflags=flags)
            _NVENC["ok"] = r.returncode == 0
        except Exception:
            _NVENC["ok"] = False
    return _NVENC["ok"]


DOTTY = {"flag_inks", "ink_clowns", "ink_friends", "ink_words",  "flag_cmyk", "cmyk_blobs", "orb_motion"}            # pages full of print dots: they hide what the packing leaves out, and make huge files


def _encoder_args(fmt, quality, encoder, style=None):
    if fmt == "mov":
        return ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", "-vendor", "apl0"], "ProRes"
    crf = QUALITY.get(quality, QUALITY["high"])[1]
    if (style in DOTTY or style in ("dots", "page of dots")) and quality != "high" and encoder != "gpu":
        return ["-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", str(crf + (13 if style == "page of dots" else 7)), "-pix_fmt", "yuv420p", "-movflags", "+faststart"], "x264"
    if quality != "high" and encoder != "gpu":                    # the processor packs much tighter than a graphics card; drawing takes far longer anyway
        return ["-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart"], "x264"
    if encoder in ("auto", "gpu") and nvenc_ok():
        return ["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", str(crf + 2), "-b:v", "0",
                "-maxrate", "120M", "-bufsize", "240M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart"], "NVENC"
    return ["-c:v", "libx264", "-preset", "fast", "-tune", "animation", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart"], "x264"


def make_gif(category, style, seed, W, H, mood, season, params, path, seconds=10, size="hd", motion="auto", encoder="auto", glow=True, action="auto", extra="auto", progress=None, stop=None, shape="wide", effect=None, ratio=None):
    """The same as a GIF. The glitter graphics are saved point for point with the frames that they have; of all else 12 pictures a second, 720 across, a few seconds long."""
    from . import batch, press
    from PIL import Image
    get = (lambda k, z: (params or {}).get(k, z)) if isinstance(params, dict) else (lambda k, z: getattr(params, k, z))
    plain = not press.wanted(params) and all(get(k, "none") in (None, "none", "auto", "") for k in ("fire_top", "bolt_top")) and effect in (None, "none") and motion in ("auto", "none")
    if style in _GLIT and plain:
        from .glitter import frames
        many = frames(style, params or {})
        rate = {"slow": 5, "fast": 15}.get(get("gl_rate", "auto"), 10)
        mod, F = batch.CATEGORIES[category][1], []
        w0, h0 = (W, H) if shape == "wide" else batch.size_for(category, 1.0 if shape == "square" else 9 / 16)
        for i in range(many):
            d = draw(mod, style, seed, w0, h0, mood, season, params, i / many, None, many / rate)[0]
            k = max(1, round((1080 if size == "4k" else 540) / min(d.points)))
            F.append(d.paint(d.points[0] * k, d.points[1] * k))
            if progress:
                progress(None, done=i + 1, total=many)
        sheet = Image.new("RGB", (F[0].width, sum(f.height for f in F[:3])))
        for i, f in enumerate(F[:3]):
            sheet.paste(f, (0, i * f.height))
        pal = sheet.quantize(255, dither=Image.Dither.NONE)
        Q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in F]
        Q[0].save(path, save_all=True, append_images=Q[1:], duration=round(1000 / rate), loop=0, optimize=False, disposal=1)
        return path, "none", True, "GIF", None
    tmp = path + ".mp4"
    got = make_video(category, style, seed, W, H, mood, season, params, tmp, min(4.0, seconds), 24, "hd", motion, "mp4", "high", encoder, glow, False, action, extra, progress, stop, shape, effect, ratio)
    try:
        if got is None or stop and stop():
            return None
        vf = "fps=12,scale='if(gt(iw,ih),720,-2)':'if(gt(iw,ih),-2,720)':flags=lanczos,split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=3"
        r = subprocess.run([ffmpeg_exe(), "-y", "-loglevel", "error", "-i", tmp, "-vf", vf, "-loop", "0", path], capture_output=True, creationflags=0x08000000 if os.name == "nt" else 0)
        if r.returncode:
            raise RuntimeError("ffmpeg failed: " + r.stderr.decode("utf-8", "replace")[-400:])
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return (path, got[1], got[2], "GIF", got[4])


def make_video(category, style, seed, W, H, mood, season, params, path, seconds=10, fps=60, size="4k", motion="auto",
               fmt="mp4", quality="high", encoder="auto", glow=True, dither=True, action="auto", extra="auto", progress=None,
               stop=None, shape="wide", effect=None, ratio=None, _bare=None):
    """Write a video of one design. Returns (path, camera, loops), or None when Auto says the design doesn't need one.
    shape: wide (as designed), vertical (9:16) or square (1:1): the scene is laid out again for that shape.
    ratio: the aspect ratio that was asked for; only a square seamless pattern needs it (it fills 16:9 otherwise)."""
    if fmt == "gif" and not _bare:
        return make_gif(category, style, seed, W, H, mood, season, params, path, seconds, size, motion, encoder, glow, action, extra, progress, stop, shape, effect, ratio)
    _load_cv()
    from . import batch
    from .export import render
    from . import press
    params = press.settle(params, style, seed)
    from . import bolts, flames, geoart110, mosh, riders, sway
    from .blingmore import alight
    from .bricks9 import charged
    params = charged(params, style, seed)
    params = alight(params, style, seed)
    params, melts = mosh.split(params, batch.CATEGORIES[category][1].__name__, style, (category, seed, W, H, mood, season))
    params, top = geoart110.split(params, batch.CATEGORIES[category][1].__name__, style)
    params, burns = flames.split(params, press.home(batch.CATEGORIES[category][1].__name__, style))
    params, rides = riders.split(params, batch.CATEGORIES[category][1].__name__, style, seed)
    rides = riders.boxed(rides, category, style, seed, W, H, mood, season, params)
    top = "+".join(q for q in (top, burns, rides, melts) if q) or None
    params, top = bolts.split(params, press.home(batch.CATEGORIES[category][1].__name__, style), top, style)
    from . import codec
    params, hurt = codec.split(params, press.home(batch.CATEGORIES[category][1].__name__, style), style, seed)
    hurt = codec.settle(hurt, rides, category, style, seed, W, H, mood, season, params) if hurt else None
    mod = batch.CATEGORIES[category][1]
    made = {}
    if _bare:                                                    # the same video without a part of it (codec.py): nothing is chosen again
        W, H, frame = _bare[1]
    elif batch.CATEGORIES[category][0] == "pattern":
        W, H, frame = W, H, None                                 # patterns tile to fill any shape
    else:
        W, H, frame = frame_for(mod, style, seed, W, H, mood, season, params, shape, made)
    jewel = sway.jewels(style, params)                           # letters set with stones

    def body():
        """Such letters as bodies, not as a picture of some."""
        from . import bling
        tok = bling.SOLID.set(True)
        try:
            return batch.make_one(mod, style, seed, W, H, mood, season, params)
        finally:
            bling.SOLID.reset(tok)
    solid = jewel and _cv2 is not None                           # (nearly always they are filmed as such: the picture is only made where it is needed)
    doc0, info0, _meta = body() if solid else made.get((W, H)) or batch.make_one(mod, style, seed, W, H, mood, season, params)
    reframe(doc0, frame)
    from . import overlays
    ex = overlays.pick(extra, info0.get("season"), category, style)
    plain = f"fx:{effect}" + (f"+{ex}" if ex else "") if effect and effect != "none" else ex
    if top:                                                      # liquid wax on the logo
        ex = top + (f"+{ex}" if ex else "")
    if effect and effect != "none":                              # a picture effect (see vidfx) comes under the extra
        ex = f"fx:{effect}" + (f"+{ex}" if ex else "")
    if motion in sway.SHOWS and not jewel:
        motion = "auto"
    if jewel and motion == "auto" and _logo_move(params, style, seed) == "still":
        motion = "none"
    p = plan(style, info0.get("kind"), motion, ex, category, seed, action if action in ("calm", "lively", "clay") else None, _logo_move(params, style, seed), torn(params, category) or bool(hurt))
    if _bare:
        p, ex = _bare[2], _bare[3]
    if p is None:
        return None
    camera, loops = p
    if camera != "tile" and batch.CATEGORIES[category][0] == "pattern":      # moves by itself: drawn in the exact shape of the frame
        a, b = tile_frame(W, H, shape, ratio)
        k = math.sqrt(W * H / (a * b))
        W, H = int(round(a * k)), int(round(b * k))
        doc0, info0, _meta = batch.make_one(mod, style, seed, W, H, mood, season, params)
    if solid and camera not in sway.TURNS and camera != "none":
        doc0 = reframe((made.get((W, H)) or batch.make_one(mod, style, seed, W, H, mood, season, params))[0], frame)
    made.clear()
    out_w, out_h = _out_size(size, doc0.width, doc0.height)      # same shape as the design (after framing)
    if camera == "tile":                                         # patterns tile, so they fill the frame of the chosen shape
        out_w, out_h = _out_size(size, *tile_frame(W, H, shape, ratio))
    base = camera[:-5] if camera.endswith("_slow") else camera
    amp = 0.0 if camera in ("none", "tile", *sway.TURNS) else (0.07 if base in PAN or base in ("drift", "push_pan") else 0.06)
    if camera.endswith("_slow"):
        amp *= 0.55
    margin = 1.0 + (1.15 * amp * 2 if base in PAN or base in ("drift", "push_pan") else (0.12 if base == "roll" else 0.0))
    if style in sway.CARD and camera in sway.TURNS:
        margin = sway.CARD_ROOM
    rw = int(round(out_w * margin))
    n = max(2, int(round(seconds * fps)))
    dots = press.wanted(params)                                  # a page of dots or pixels: they hide what the packing leaves out
    enc, enc_name = _encoder_args(fmt, quality, encoder, ("page of dots" if _whole_page(params) else "dots") if dots else style)
    if encoder == "gpu" and enc_name != "NVENC" and fmt != "mov":
        enc_name = "x264 (no NVIDIA encoder found)"
    gl = glow_amount(style, doc0.background) if glow and not jewel and (camera not in sway.TURNS or style in sway.CARD | sway.WORD) else 0.0      # (a glow would wash out the carved edges)
    # soft shading: the last steps are evened out in ten bits, with a grain that is too fine to see. It lies still: grain that
    # changes with every picture cannot be packed, and made the files up to thirty times bigger
    from .bands import soft, video_filter
    smooth = dither and not (dots and _whole_page(params)) and (gl > 0 or style == "liquid_silk" or soft(render(doc0, 600)))
    vf = ["-vf", video_filter(min(out_w, out_h), quality != "standard")] if smooth else []
    if smooth and "libx264" in enc:                              # and the packing leaves it alone
        k = enc.index("-tune")
        enc = enc[:k] + enc[k + 2:] + ["-x264-params", "aq-mode=3:aq-strength=1.1:deblock=-2,-2:no-dct-decimate=1"]
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{out_w}x{out_h}",
           "-r", str(fps), "-i", "-", "-an"] + vf + enc + ["-r", str(fps), path]
    flags = 0x08000000 if os.name == "nt" else 0                 # no console window on Windows
    if hurt:                                                     # first what is seen where a part is torn away: those frames without it
        spans, kept = codec.frames_of(hurt, seed, n, seconds), {}
        for part in dict.fromkeys(q[2] for q in spans):
            kept[part] = codec.Keep({i for a, z, q, _w, _n in spans if q == part for i in range(a, z)}, out_w, out_h)
            make_video(category, style, seed, W, H, mood, season, codec.bare(params, part), None, seconds, fps, size, motion, fmt, quality, encoder, glow, False, action, extra,
                       None, stop, shape, None, ratio, _bare=(kept[part], (W, H, frame), (camera, loops), codec.beside(part, plain if part == "logo" else ex, rides)))
    from . import card
    if not _bare:
        card.HELPED.clear()
    wish = card.WANT.set(encoder != "cpu")
    proc = _bare[0] if _bare else subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags)
    proc = codec.Break(proc, hurt, seed, n, seconds, out_w, out_h, kept) if hurt else proc
    skip = (lambda i: i not in _bare[0].only) if _bare else (lambda i: False)
    try:
        if not (is_live(style, category) or torn(params, category)) or camera in sway.TURNS and style not in sway.RELIEF | sway.CARD | sway.WORD:       # draw once, then only move the camera (and add the extra)
            if camera == "tile":
                # the pattern drawn so one tile is about a third of the video's height, then slid across a 16:9 frame
                reps = max(1, int(info0.get("repeats") or 4))
                side = max(64, int(round(out_h / 3 * reps)))
                img = render(doc0, side, supersample=3)
                frames = _tile_frames(img, reps, n, (out_w, out_h))
            elif camera in sway.TURNS and style in sway.CARD:
                big = _as_np(render(doc0, rw, supersample=3))
                frames = (sway.card(big, out_w, out_h, *sway.posed(params, i / n, seconds, camera)) for i in range(n))
            elif camera in sway.TURNS:
                frames = sway.frames(doc0, out_w, out_h, n, seconds, stop, camera, style, params, bool(melts or burns or top))
            elif jewel and camera == "none" and _cv2 is not None:      # the letters stand still, their light and what is behind them don't
                frames = sway.frames(doc0, out_w, out_h, n, seconds, stop, "rest", style, params, bool(melts or burns or top), True)
            else:
                from . import bling
                lit = bling.lights(doc0, rw / doc0.width) if hasattr(doc0, "gems") and _cv2 is not None else None
                big = render(doc0, rw, supersample=3)
                if _cv2 is not None:
                    big = _as_np(big)
                frames = (_crop(lit.on(big.copy(), None, i / n, seconds) if lit else big, out_w, out_h, *_camera(camera, i / max(1, n - 1), amp), margin) for i in range(n))
            for i, fr in enumerate(frames):
                if stop and stop():
                    break
                if skip(i):
                    proc.stdin.write(None)
                    continue
                if isinstance(fr, tuple):                        # with where its letters are
                    fr, where = fr
                    mosh.LETTERS.set(where)
                    mosh.EXACT.set(style in sway.GRAF)
                if ex:
                    fr = overlays.apply(_as_np(fr), ex, i / n, seed, seconds)
                mosh.LETTERS.set(None)
                mosh.EXACT.set(False)
                fr = bloom(fr, gl) if gl else fr
                proc.stdin.write(fr.tobytes())
                if progress and i % 10 == 0:
                    progress(None, done=i, total=n)
        else:
            from . import glide
            quick = glide.usable(style, params, camera)
            nstill = 0 if quick or _bare else _still_prefix(draw(mod, style, seed, W, H, mood, season, params, 0.0, action, seconds, frame)[0],
                                   draw(mod, style, seed, W, H, mood, season, params, 0.37, action, seconds, frame)[0])
            # a looping clip samples 0 .. (n-1)/n; a camera move runs its full way over the clip
            at = [stepped(style, i / n, seconds) for i in range(n)]
            held = camera == "none" and not ex                   # pictures that are held need drawing only once
            jobs = [(category, style, seed, W, H, mood, season, params, at[i], rw, out_w, out_h, camera, amp, margin, nstill,
                     i / max(1, n - 1), gl, action, seconds, ex, frame, i / n) for i in range(n)]
            pool = None
            try:
                from . import prefetch
                pool = prefetch.pool()
            except Exception:
                pool = None
            if pool is not None:
                new = [i for i in range(n) if not skip(i) and not (held and i and at[i] == at[i - 1] and not skip(i - 1))]
                pending, nxt, ahead, last, rest = {}, 0, 8, None, {}
                if quick:                                        # as many in one go as share a shape
                    k = max(1, round(fps / 8))
                    new, ahead = [new[i:i + k] for i in range(0, len(new), k)], max(2, getattr(pool, "_max_workers", 2) + 1)
                for i in range(n):
                    while nxt < len(new) and len(pending) < ahead:
                        if quick:
                            pending[new[nxt][0]] = pool.submit(_frame_jobs, [jobs[q] for q in new[nxt]])
                        else:
                            pending[new[nxt]] = pool.submit(_frame_job, jobs[new[nxt]])
                        nxt += 1
                    if stop and stop():
                        for f in pending.values():
                            f.cancel()
                        break
                    if i in pending:
                        got = pending.pop(i).result()
                        if quick:
                            rest = dict(zip(next(g for g in new if g[0] == i), got))
                        else:
                            last = got
                    if quick:
                        last = rest.pop(i, last)
                    proc.stdin.write(last)
                    if progress and i % 5 == 0:
                        progress(None, done=i, total=n)
            else:
                last = None
                for i in range(n):
                    if stop and stop():
                        break
                    if skip(i):
                        proc.stdin.write(None)
                        continue
                    if last is None or not (held and at[i] == at[i - 1]):
                        last = _frame_job(jobs[i])
                    proc.stdin.write(last)
                    if progress and i % 5 == 0:
                        progress(None, done=i, total=n)
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed: " + err[-400:])
    except BaseException:
        try:
            proc.kill()
        except Exception:
            pass
        raise
    finally:
        card.WANT.reset(wish)
    if card.HELPED and not _bare:
        enc_name += f"; {card.HELPED[-1]}"
    return path, camera, loops, enc_name, ex


PREVIEW_SECS, PREVIEW_FPS = 4.0, 8          # 32 small frames per moving preview (was 48)


_SCENE = {}


def preview_frame(args):
    """One small frame of the moving preview the swipe screen plays (runs in the worker pool): the design at loop
    time tt with its movement, its Auto extra and its glow, as a PIL image about `side` pixels across."""
    if len(args) > 12 and args[12]:                              # a part of it is torn by a codec
        from . import codec
        return codec.preview(args, args[12])
    category, style, seed, W, H, mood, season, params, tt, side, ex = args[:11]
    cam = args[11] if len(args) > 11 else None                   # a logo that is turned, or a camera that moves
    _load_cv()
    from . import batch, overlays
    from .export import render
    mod = batch.CATEGORIES[category][1]
    from . import sway
    if cam in sway.TURNS and style not in sway.RELIEF | sway.CARD | sway.WORD:
        from PIL import Image
        key = (style, seed, W, H, mood, repr(season), repr(params), side, cam)
        if _SCENE.get("key") != key:
            from . import bling
            tok = bling.SOLID.set(sway.jewels(style, params))
            try:
                d = draw(mod, style, seed, W, H, mood, season, params, None)[0]
            finally:
                bling.SOLID.reset(tok)
            w, h = render(d, side, supersample=1).size
            _SCENE.update(key=key, scene=sway.scene(d, w, h, cam, style, params))
        fr, where = _SCENE["scene"].at(tt, PREVIEW_SECS, True)
        from . import mosh
        tok, tok2 = mosh.LETTERS.set(where), mosh.EXACT.set(style in sway.GRAF)
        try:
            return Image.fromarray(overlays.apply(fr, ex, tt, seed, PREVIEW_SECS) if ex else fr)
        finally:
            mosh.LETTERS.reset(tok)
            mosh.EXACT.reset(tok2)
    tok = TILT.set(sway.posed(params, tt, PREVIEW_SECS, cam) if cam in sway.TURNS and style not in sway.CARD else None)
    try:
        doc = draw(mod, style, seed, W, H, mood, season, params, tt if is_live(style, category) or torn(params, category) else None, None, PREVIEW_SECS)[0]
        img = render(doc, side, supersample=2)
    finally:
        TILT.reset(tok)
    if cam in sway.TURNS and style in sway.CARD:
        from PIL import Image
        w, h = img.size
        img = Image.fromarray(sway.card(_as_np(render(doc, round(side * sway.CARD_ROOM), supersample=2)), w, h, *sway.posed(params, tt, PREVIEW_SECS, cam)))
    elif cam and cam not in sway.TURNS:
        w, h = img.size
        img = _crop(render(doc, round(side * 1.16), supersample=2), w, h, *_camera(cam, tt, 0.06), 1.16)
        if _cv2 is not None:
            from PIL import Image
            img = Image.fromarray(img)
    if ex or _cv2 is not None:
        fr = _as_np(img)
        if ex:
            fr = overlays.apply(fr, ex, tt, seed, PREVIEW_SECS)
        gl = glow_amount(style, doc.background)
        if gl:
            fr = bloom(fr, gl)
        from PIL import Image
        img = Image.fromarray(fr)
    return img


def preview_jobs(category, style, seed, W, H, mood, season, params, side=560):
    """The frame jobs for a design's moving preview, or [] when it has nothing that moves on Auto."""
    from . import overlays
    ex = overlays.pick("auto", season, category, style)
    from . import batch, bolts, flames, geoart110, mosh, press, riders
    if style.startswith(("metal_", "graf_", "bling_")):
        params = press.settle(params, style, seed)
    from .blingmore import alight
    from .bricks9 import charged
    params = charged(params, style, seed)
    params = alight(params, style, seed)
    params, melts = mosh.split(params, batch.CATEGORIES[category][1].__name__, style, (category, seed, W, H, mood, season))
    params, top = geoart110.split(params, batch.CATEGORIES[category][1].__name__, style)
    params, burns = flames.split(params, press.home(batch.CATEGORIES[category][1].__name__, style))
    params, rides = riders.split(params, batch.CATEGORIES[category][1].__name__, style, seed)
    rides = riders.boxed(rides, category, style, seed, W, H, mood, season, params)
    top = "+".join(q for q in (top, burns, rides, melts) if q) or None
    params, top = bolts.split(params, press.home(batch.CATEGORIES[category][1].__name__, style), top, style)
    from . import codec
    params, hurt = codec.split(params, press.home(batch.CATEGORIES[category][1].__name__, style), style, seed)
    hurt = (codec.settle(hurt, rides, category, style, seed, W, H, mood, season, params), ex, rides) if hurt else None
    if top:
        ex = top + (f"+{ex}" if ex else "")
    from . import sway
    logo, cam = sway.way(params, style, seed), None
    if logo == "still" and not (is_live(style, category) or ex or hurt):
        return []
    if not (moves(style, category) or ex or hurt or torn(params, category) or logo != "auto" and sway.can(style)):
        return []
    if sway.can(style) and opencv() is not None and (logo != "auto" or style in sway.SOLID or style in sway.GRAF or style in sway.MODELS):
        cam = plan(style, "scene", "auto", ex, category, seed, None, logo)[0]
        cam = None if cam == "none" else cam
    n = int(PREVIEW_SECS * PREVIEW_FPS)
    if sway.jewels(style, params):                               # solid letters: twice as many, they are drawn fast
        n *= 2
    return [(category, style, seed, W, H, mood, season, params, i / n, side, ex, cam, hurt) for i in range(n)]


def preview_tile(category, style, seed, W, H, mood, season, params, side=560):
    """The moving preview of a seamless pattern: it slides by one tile, as its video does. [] for other designs."""
    from . import batch
    from .export import render
    kind, mod = batch.CATEGORIES[category]
    if kind != "pattern":
        return []
    _load_cv()
    doc, info, _m = batch.make_one(mod, style, seed, W, H, mood, season, params)
    reps = max(1, int(info.get("repeats") or 4))
    oh = int(side * 9 / 16)
    img = render(doc, max(64, int(oh / 3 * reps)), supersample=2)
    from PIL import Image
    n = int(PREVIEW_SECS * PREVIEW_FPS)
    return [Image.fromarray(_as_np(f)) for f in _tile_frames(img, reps, n, (side, oh))]


OVERLAY_BG = {"alpha": "Transparent (MOV ProRes 4444)", "black": "On black (MP4)", "green": "On green screen (MP4)"}
_ADDITIVE = {"fireworks", "sparkles"}          # light that adds up: their alpha is how bright they are


def overlay_frame(kind, t, seed, secs, w, h):
    """One frame of an extra on its own: (rgb, alpha) uint8. Blended extras are drawn over black and over grey and the
    difference gives their coverage; glowing ones (fireworks, sparkles) take their brightness as coverage."""
    from . import overlays, overlays2
    np = _np
    base = overlays2.split(kind)[0]
    if base in overlays2.GRAPHICS:                    # panels and text: their own colours and coverage
        return overlays2.layer(kind, t, seed, secs, w, h)
    if base in overlays2.GLOWS:
        black = overlays2.light(base, t, seed, secs, w, h)
    else:
        black = overlays.apply(np.zeros((h, w, 3), np.uint8), kind, t, seed, secs)
    if kind in _ADDITIVE or base in overlays2.GLOWS:
        a = black.max(axis=2)
        safe = np.maximum(a, 1).astype(np.float32)[..., None]
        rgb = np.clip(black.astype(np.float32) * 255.0 / safe, 0, 255).astype(np.uint8)
        return rgb, a
    g = 128
    grey = overlays.apply(np.full((h, w, 3), g, np.uint8), kind, t, seed, secs)
    diff = (grey.astype(np.int16) - black.astype(np.int16)).max(axis=2)          # = g * (1 - a)
    a = np.clip(255 - diff * 255 // g, 0, 255).astype(np.uint8)
    safe = np.maximum(a, 1).astype(np.float32)[..., None]
    rgb = np.clip(black.astype(np.float32) * 255.0 / safe, 0, 255).astype(np.uint8)   # un-premultiply
    return rgb, a


def make_overlay_video(kind, path, seconds=10, fps=60, size="4k", shape="wide", bg="alpha", quality="high",
                       encoder="auto", seed=1, progress=None, stop=None):
    """A clip of an extra on its own (confetti, snow, fireworks...) for editors to lay over their footage: with a
    transparent background (ProRes 4444 MOV), on black (for Screen / Add blending) or on green screen. Loops seamlessly."""
    _load_cv()
    np = _np
    w, h = _out_size(size, *{"vertical": (9, 16), "square": (1, 1)}.get(shape, (16, 9)))
    n = max(2, int(round(seconds * fps)))
    if bg == "alpha":
        enc = ["-c:v", "prores_ks", "-profile:v", "4", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", "-vendor", "apl0"]
        enc_name, pix = "ProRes 4444", "rgba"
    else:
        enc, enc_name = _encoder_args("mp4", quality, encoder)
        pix = "rgb24"
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{w}x{h}",
           "-r", str(fps), "-i", "-", "-an"] + enc + ["-r", str(fps), path]
    flags = 0x08000000 if os.name == "nt" else 0
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags)
    green = np.array([0, 177, 64], np.float32)
    try:
        for i in range(n):
            if stop and stop():
                break
            rgb, a = overlay_frame(kind, i / n, seed, seconds, w, h)
            if bg == "alpha":
                fr = np.dstack([rgb, a])
            else:
                m = a.astype(np.float32)[..., None] / 255.0
                base = green if bg == "green" else np.zeros(3, np.float32)
                fr = (rgb.astype(np.float32) * m + base * (1 - m)).astype(np.uint8)
            proc.stdin.write(np.ascontiguousarray(fr).tobytes())
            if progress and i % 10 == 0:
                progress(None, done=i, total=n)
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed: " + err[-400:])
    except BaseException:
        try:
            proc.kill()
        except Exception:
            pass
        raise
    return path, enc_name


OVERLAY_WORDS = {
    "snow": ("Falling Snow", "snow, snowfall, snowflakes, winter, christmas, cold, flakes, holiday, weather"),
    "fireworks": ("Fireworks", "fireworks, celebration, new year, festival, party, explosion, sparks, night, holiday"),
    "hearts": ("Floating Hearts", "hearts, love, valentine, romance, romantic, floating, rising, wedding"),
    "confetti": ("Falling Confetti", "confetti, celebration, party, birthday, festive, falling, colorful, ribbons, congratulations, winner"),
    "leaves": ("Falling Autumn Leaves", "leaves, autumn, fall, foliage, falling, seasonal, thanksgiving, nature, orange"),
    "petals": ("Drifting Petals", "petals, flower, spring, wedding, romantic, blossom, sakura, falling, floral"),
    "sparkles": ("Twinkling Sparkles", "sparkles, glitter, magic, twinkle, shine, stars, glow, festive, glamour"),
    "bubbles": ("Rising Bubbles", "bubbles, soap bubbles, floating, rising, summer, water, playful, light"),
    "light_leaks": ("Warm Light Leaks", "light leaks, light leak, film, analog, warm, glow, flare, vintage, transition, dreamy"),
    "bokeh": ("Soft Bokeh Lights", "bokeh, lights, defocused, blur, glow, sparkle, festive, dreamy, background, circles"),
    "dust": ("Floating Dust Particles", "dust, particles, specks, floating, air, light beam, atmosphere, cinematic, motes"),
    "rain": ("Falling Rain", "rain, rainfall, raindrops, storm, weather, wet, drizzle, downpour, streaks"),
    "starfield": ("Warp Speed Stars", "stars, starfield, space, warp, hyperspace, speed, flying, galaxy, travel, sci fi"),
    "lens_flare": ("Lens Flare", "lens flare, flare, sun, light, glare, optical, anamorphic, cinematic, glow, ghosts"),
    "news": ("Breaking News Lower Third", "breaking news, news, lower third, broadcast, tv, headline, live, news ticker, "
             "crawl, television, report, banner, template"),
    "ticker": ("Stock Market Ticker", "stock ticker, stock market, ticker, finance, trading, stocks, shares, prices, "
               "market data, crawl, scrolling, broadcast, business news, wall street, exchange"),
    "crypto_ticker": ("Crypto Price Ticker", "crypto, cryptocurrency, ticker, prices, coins, blockchain, trading, market, "
                      "digital currency, crawl, scrolling, finance, exchange"),
    "special_report": ("Special Report Lower Third", "special report, news, lower third, broadcast, tv, headline, live, "
                       "crawl, television, report, banner, template"),
    "weather_alert": ("Weather Alert Lower Third", "weather alert, weather warning, storm, news, lower third, broadcast, "
                      "tv, severe weather, crawl, banner, template"),
    "weather": ("Weather Forecast Lower Third", "weather forecast, weather, forecast, temperature, sun, rain, clouds, "
                "broadcast, tv, lower third, five day forecast, meteorology, template"),
    "market_widget": ("Stock Market Index Widget", "stock market, index, chart, line chart, finance, trading, broadcast, "
                      "market data, stocks, business news, graph, widget"),
    "live_stream": ("Live Stream Badge and Floating Hearts", "live, live stream, streaming, badge, viewers, hearts, "
                    "reactions, social media, broadcast, likes, influencer"),
    "subscribe": ("Subscribe Button Click", "subscribe, subscribe button, click, cursor, bell, notification, social media, "
                  "channel, video, call to action, follow"),
    "scoreboard": ("Sports Score Bug", "scoreboard, score, sports, game, broadcast, tv, clock, match, teams, "
                   "score bug, lower third, live sports"),
    "viewfinder": ("Camera Viewfinder REC", "viewfinder, camera, recording, rec, camcorder, frame, timecode, video, "
                   "battery, focus, record"),
    "lower_third": ("Name and Title Lower Third", "lower third, name title, caption, interview, broadcast, tv, "
                    "presenter, speaker, label, template, corporate"),
    "notifications": ("Phone Notification Pop Ups", "notification, phone, smartphone, pop up, message, alert, app, "
                      "mobile, banner, social media, payment, delivery"),
    "like_button": ("Like Button Click", "like, like button, heart, click, cursor, social media, reaction, love, "
                    "counter, engagement"),
    "live_chat": ("Live Chat Stream", "live chat, chat, comments, messages, live stream, streaming, social media, "
                  "viewers, scrolling, community"),
    "on_air": ("On Air Sign with Audio Bars", "on air, podcast, radio, broadcast, live, studio, audio, sound bars, "
               "equalizer, microphone, recording"),
    "swipe_up": ("Swipe Up Call to Action", "swipe up, call to action, arrow, social media, story, link, button, "
                 "vertical, mobile, shop now, learn more"),
    "loading": ("Loading Progress Bar", "loading, progress bar, loading bar, percent, download, upload, installing, "
                "progress, ui, interface, waiting"),
    "countdown": ("Countdown Timer 5 to 1", "countdown, timer, numbers, five, start, launch, intro, clock, counting, "
                  "ring, seconds, begin"),
    "sale_badge": ("Sale Discount Badge", "sale, discount, percent off, badge, starburst, deal, offer, shopping, "
                   "promo, black friday, price, retail"),
    "rating_stars": ("Five Star Rating Reviews", "rating, stars, five stars, review, reviews, feedback, customer, "
                     "quality, score, testimonial, satisfaction"),
    "location_pin": ("Location Pin Drop", "location, pin, map pin, gps, marker, navigation, destination, map, "
                     "here, place, travel, delivery"),
    "chat_bubbles": ("Chat Message Bubbles with Typing", "chat, messages, text message, bubbles, typing, conversation, "
                     "messaging, phone, sms, social media, communication"),
    "battery_charge": ("Battery Charging", "battery, charging, charge, power, energy, percent, phone battery, "
                       "electric, full, low battery, lightning"),
    "audio_player": ("Audio Podcast Player", "audio player, podcast, music player, waveform, now playing, radio, "
                     "streaming, play button, sound, episode"),
    "kpi_ring": ("Percentage Ring Infographic", "percentage, progress ring, donut chart, infographic, kpi, statistics, "
                 "data, growth, percent, chart, business"),
    "speed_gauge": ("Speedometer Gauge", "speedometer, gauge, speed, meter, dashboard, needle, performance, "
                    "internet speed, rpm, fast, measurement"),
}


def overlay_meta(kind, bg, shape, size, fps):
    """Stock title and keywords for an overlay clip."""
    from .overlays2 import split
    kind, sc = split(kind)
    name, words = OVERLAY_WORDS.get(kind, (kind.title(), kind))
    if sc != 1.0:
        name = "Large " + name
        words += ", large, big, bold"
    where = {"alpha": "with Alpha Channel", "black": "on Black Background", "green": "on Green Screen"}[bg]
    from .overlays3 import NOLOOP
    loop = kind not in NOLOOP
    title = f"{name} Overlay {where}" + (", Seamless Loop" if loop else "")
    if kind not in ("snow", "fireworks", "hearts", "confetti", "leaves", "petals", "sparkles", "bubbles", "light_leaks",
                    "bokeh", "dust", "rain", "starfield", "lens_flare"):
        title = f"{name} {where}" + (", Seamless Loop" if loop else "") + ", Generic Text"
    if shape == "vertical":
        title += ", Vertical"
    extra = {"alpha": "alpha channel, transparent, transparent background, prores 4444",
             "black": "black background, screen blend, isolated on black",
             "green": "green screen, chroma key, keying, isolated"}[bg]
    loopw = "seamless loop, loop, loopable, " if loop else ""
    kws = [w.strip() for w in f"{words}, overlay, {extra}, {loopw}motion graphics, vfx, animation, "
           f"particles, effect, compositing, {'4k' if size == '4k' else 'hd'}, {fps}fps".split(",") if w.strip()]
    if shape == "vertical":
        kws += ["vertical", "vertical video", "social media"]
    return title, list(dict.fromkeys(kws))[:49]


def _xmp(title, keywords, desc):
    from xml.sax.saxutils import escape as e
    lis = "".join(f"<rdf:li>{e(k)}</rdf:li>" for k in keywords)
    return ('<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>'
            '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" '
            'xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/">'
            f'<dc:title><rdf:Alt><rdf:li xml:lang="x-default">{e(title)}</rdf:li></rdf:Alt></dc:title>'
            f'<dc:description><rdf:Alt><rdf:li xml:lang="x-default">{e(desc)}</rdf:li></rdf:Alt></dc:description>'
            f'<dc:subject><rdf:Bag>{lis}</rdf:Bag></dc:subject>'
            f'<photoshop:Headline>{e(title)}</photoshop:Headline>'
            '</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>').encode("utf-8")


XMP_UUID = bytes.fromhex("BE7ACFCB97A942E89C71999491E3AFAC")     # where Adobe apps keep XMP in MP4 / MOV files


def embed_meta(path, title, keywords, desc=""):
    """Write the title, description and keywords into the video file itself: as the usual MP4/MOV tags (title,
    description, comment, keywords) and as an Adobe XMP packet (dc:title, dc:description, dc:subject), which is what
    stock sites and Adobe apps read. The video itself is copied, not re-encoded."""
    if path.lower().endswith(".gif"):                                         # (there is no place for them in one)
        return
    desc = desc or title
    tmp = path + ".meta" + os.path.splitext(path)[1]
    kw = ", ".join(keywords)
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-i", path, "-map", "0", "-c", "copy", "-map_metadata", "-1",
           "-metadata", f"title={title}", "-metadata", f"description={desc}", "-metadata", f"comment={kw}",
           "-metadata", f"keywords={kw}", "-metadata", f"synopsis={desc}", "-movflags", "+faststart", tmp]
    flags = 0x08000000 if os.name == "nt" else 0
    r = subprocess.run(cmd, capture_output=True, creationflags=flags)
    if r.returncode == 0 and os.path.exists(tmp):
        os.replace(tmp, path)
    elif os.path.exists(tmp):
        os.remove(tmp)
    x = _xmp(title, keywords, desc)
    with open(path, "ab") as f:                                  # a top-level 'uuid' box at the end of the file
        f.write((8 + 16 + len(x)).to_bytes(4, "big") + b"uuid" + XMP_UUID + x)
    return r.returncode == 0


# keywords about printing or vector files: they describe the still artwork, not a video
PRINT_WORDS = {"vector", "illustration", "flat", "eps", "vector illustration", "clip art", "clipart", "scrapbook paper",
               "textile print", "gift wrap", "wrapping paper", "fabric print", "apparel", "fabric", "print", "stationery",
               "digital paper", "packaging", "brochure", "flyer", "card", "poster", "printable", "sticker", "t-shirt",
               "cloth", "decor", "swatch", "invitation", "template", "editable", "isolated", "graphic", "design element"}


EXTRA_WORDS = {"snow": ["falling snow", "snowfall", "snowflakes", "winter", "snowy"],
               "fireworks": ["fireworks", "celebration", "festive", "party", "night sky"],
               "hearts": ["floating hearts", "love", "romantic", "hearts", "valentine"]}


def video_meta(meta, size, fps, loops, live_desc=None, extra=None):
    """Stock-site title and keywords for a video made from a design's metadata."""
    base = (meta.get("title") or "Abstract Background").split(",")[0].strip()
    base = base.replace(" Background", "").replace(" Vector Illustration", "").strip()
    if loops and base.lower().startswith("seamless "):
        base = base[9:]
    fx_ = None
    if (extra or "").startswith("bolt:"):                        # lightning on it
        extra, base = extra.partition("+")[2], base + ", Lightning And Electricity"
    if "ride:" in (extra or ""):
        k = extra.split("ride:")[1].split("~")[0]
        base += {"eye": ", Flying Eyeballs", "mirror": ", Mirror Balls", "gold": ", Gold Balls", "bubble": ", Soap Bubbles"}.get(k, ", Flying Marbles")
        extra = "+".join(q for q in extra.split("+") if not q.startswith("ride:"))
    if "fire:" in (extra or ""):
        base += ", Burning Flames And Fire"
        extra = "+".join(q for q in extra.split("+") if not q.startswith("fire:"))
    if "mosh:" in (extra or ""):
        base += ", Datamosh Glitch" if "=mosh" in extra else ", Old Video Tape Look" if "=vhs" in extra else ", Text Art Look" if "=ascii" in extra else ", Kaleidoscope" if "=kaleido" in extra else ", Heat Camera Look" if "=heat" in extra else ", Glitch Art"
        extra = "+".join(q for q in extra.split("+") if not q.startswith("mosh:"))
    if (extra or "").startswith("lava:"):                        # liquid wax over a logo
        extra, base = extra.partition("+")[2], base + ", Liquid Lava Blobs"
    if (extra or "").startswith("fx:"):                          # a picture effect: it names the clip too
        from .vidfx import WORDS
        name, _p, extra = extra[3:].partition("+")
        fx_ = WORDS.get(name)
        if fx_:
            base = f"{base}, {fx_[0]}"
    with_ = {"snow": " with Falling Snow", "fireworks": " with Fireworks", "hearts": " with Floating Hearts"}.get(extra or "", "")
    title = f"{base}{with_}, Seamless Loop Animation" if loops else f"{base}{with_}, Animated Background"
    kw = (["seamless loop", "loop", "looping"] if loops else []) + [
        "animation", "motion graphics", "animated background", "4k" if size == "4k" else "hd", "background", "motion"]
    if fps >= 50:
        kw.append("60fps" if fps == 60 else f"{fps}fps")
    if fx_:
        kw += fx_[1]
    if live_desc and any(w in live_desc for w in ("light", "glow", "neon", "pulse", "flicker")):
        kw += ["glowing", "moving lights"]
    kw += [w for w in EXTRA_WORDS.get(extra or "", []) if w not in kw]
    for k in meta.get("keywords", []):
        if k not in kw and k not in PRINT_WORDS:
            kw.append(k)
    return title[:200], kw[:49]

