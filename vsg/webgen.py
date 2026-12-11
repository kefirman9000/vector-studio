"""The phone swipe page's side of the design code (runs in the browser through Pyodide): list the categories and
styles, and draw one design as SVG with what's needed to rebuild it later on the PC."""
import json
import random

from . import batch, palettes
from .export import to_svg


def catalog():
    out = []
    for name, (kind, mod) in batch.CATEGORIES.items():
        out.append({"name": name, "styles": [[k, v] for k, v in mod.STYLES.items() if k != "festive"]})
    return json.dumps(out)


EDITABLE = {"scale", "density", "stroke", "variation", "color_seed", "background", "max_colors"}


def make(category, style, seed, weights_json="{}", turn=0.0, tilt=1.0, params_json="{}", mood="random"):
    """weights: {"category|style": weight} learned from the phone's own ratings. turn / tilt: the view of
    isometric scenes (0 / 1 = classic). params: the phone editor's settings (scale, density, colors...)."""
    from . import iso
    seed = int(seed)
    weights = json.loads(weights_json or "{}")
    rng = random.Random(seed ^ 0x5EED)
    cats = list(batch.CATEGORIES)
    cat = category if category in batch.CATEGORIES else rng.choice(cats)
    kind, mod = batch.CATEGORIES[cat]
    styles = [k for k in mod.STYLES if k != "festive" and k in mod.GENERATORS]
    if style and style in mod.GENERATORS:
        st = style
    else:
        ws = [float(weights.get(f"{cat}|{k}", 1.0)) for k in styles]
        st = rng.choices(styles, ws)[0]
    W, H = batch.SIZES[kind][0][1:]
    before = iso.SCENES[0]
    edits = {k: v for k, v in json.loads(params_json or "{}").items() if k in EDITABLE}
    rp = dict(edits)
    if float(turn) or float(tilt) != 1.0:
        rp.update(iso_turn=float(turn), iso_tilt=float(tilt))
    mood = mood if mood in palettes.MOODS else "random"
    doc, info, meta = batch.make_one(mod, st, seed, W, H, mood, None, rp)
    is3d = iso.SCENES[0] > before and st != "hacked_chip" and not st.startswith("chip_")      # the chips pick their own angles
    return json.dumps({"svg": to_svg(doc), "category": cat, "style": st, "label": mod.STYLES.get(st, st), "seed": seed,
                       "W": W, "H": H, "mood": mood, "color_seed": int(edits.get("color_seed") or 0), "params": edits, "title": meta.get("title", ""), "is3d": is3d,
                       "iso_turn": float(turn), "iso_tilt": float(tilt)})
