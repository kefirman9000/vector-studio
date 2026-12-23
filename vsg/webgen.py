"""The phone swipe page's side of the design code (runs in the browser through Pyodide): list the categories and
styles, and draw one design as SVG with what's needed to rebuild it later on the PC."""
import json
import random

from . import batch, palettes
from .export import to_svg


# "Anything" in wallpaper mode: the categories that fill a tall screen well, and how often each comes up
WALL = {"Retro 3D & dither": 5, "Modern abstract backgrounds": 4, "Abstract backgrounds": 3, "Seamless patterns": 3,
        "Tech & digital": 1.5, "Retro & love": 1.5, "Abstract face art": 1, "Pop graffiti figures": 1, "Textures": 1,
        "Botanical": 1, "Mandalas & geometric": 1, "Isometric": 1, "Kids": 0.7, "Music": 0.7, "Travel & summer": 0.5}
# styles in those categories that are sheets, screens or signs rather than pictures: only when picked by name
NOT_WALL = {"geo_swatches", "cloud", "code", "devices", "website", "hands_tech", "laptop_code", "outline_tech", "hud_set",
            "y2k_windows", "os_desktop", "os_frame", "os_kit", "server_aisle", "mech_drawing", "raised_hands", "loveletters",
            "neon_sign", "splitflap", "filmleader", "colorbars", "hands_unity", "pop_frame", "neo_brutal_subjects", "glass",
            "icon_set", "tech_devices", "growth", "fintech_phone", "phone_apps", "trading_desk", "music_notes_pack", "signal"}


def catalog():
    out = []
    for name, (kind, mod) in batch.CATEGORIES.items():
        out.append({"name": name, "wall": name in WALL, "styles": [[k, v] for k, v in mod.STYLES.items() if k != "festive"]})
    return json.dumps(out)


EDITABLE = {"scale", "density", "stroke", "variation", "color_seed", "background", "bg_color", "custom_palette", "max_colors", "spectrum", "repeats",
            "people_faces", "word"}


def make(category, style, seed, weights_json="{}", turn=0.0, tilt=1.0, params_json="{}", mood="random", W=0, H=0, wall=False):
    """weights: {"category|style": weight} learned from the phone's own ratings. turn / tilt: the view of
    isometric scenes (0 / 1 = classic). params: the phone editor's settings (scale, density, colors...).
    W, H: the artboard (0 = the category's own). wall: wallpaper mode (suitable categories, phone-sized patterns)."""
    from . import iso
    seed = int(seed)
    weights = json.loads(weights_json or "{}")
    rng = random.Random(seed ^ 0x5EED)
    cats = list(batch.CATEGORIES)
    if category in batch.CATEGORIES:
        cat = category
    elif wall:
        cat = rng.choices(list(WALL), list(WALL.values()))[0]
    else:
        cat = rng.choice(cats)
    kind, mod = batch.CATEGORIES[cat]
    styles = [k for k in mod.STYLES if k != "festive" and k in mod.GENERATORS]
    if wall and cat in WALL:
        styles = [k for k in styles if k not in NOT_WALL] or styles
    if style and style in mod.GENERATORS:
        st = style
    else:
        ws = [float(weights.get(f"{cat}|{k}", 1.0)) for k in styles]
        st = rng.choices(styles, ws)[0]
    if not (W and H):
        W, H = batch.SIZES[kind][0][1:]
    W, H = int(W), int(H)
    before = iso.SCENES[0]
    edits = {k: v for k, v in json.loads(params_json or "{}").items() if k in EDITABLE}
    if cat != "Metal band logos" and st != "word_town":
        edits.pop("word", None)
    if "word" in edits:
        edits["word"] = str(edits["word"]).strip()[:40]
    if wall and kind == "pattern":
        edits.setdefault("repeats", 1)               # one tile across: motifs big enough to see on a phone
    rp = dict(edits)
    if float(turn) or float(tilt) != 1.0:
        rp.update(iso_turn=float(turn), iso_tilt=float(tilt))
    mood = mood if mood in palettes.MOODS else "random"
    doc, info, meta = batch.make_one(mod, st, seed, W, H, mood, None, rp)
    is3d = iso.SCENES[0] > before and st != "hacked_chip" and not st.startswith("chip_")      # the chips pick their own angles
    return json.dumps({"svg": to_svg(doc), "category": cat, "style": st, "label": mod.STYLES.get(st, st), "seed": seed,
                       "W": W, "H": H, "mood": mood, "color_seed": int(edits.get("color_seed") or 0), "params": edits, "title": meta.get("title", ""),
                       "colors": [c for c in [info.get("bg")] + list(info.get("colors") or []) if isinstance(c, str)][:6], "is3d": is3d,
                       "iso_turn": float(turn), "iso_tilt": float(tilt)})
