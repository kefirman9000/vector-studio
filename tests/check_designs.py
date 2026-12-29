"""Do the designs still look the way they did? Draws a sample of every category, and frames of videos, and compares small pictures of them with
tests/designs.json. Designs people have kept are only remembered by their number, so a style that draws something else for an old number changes
what they saved.

    python tests/check_designs.py             compare
    python tests/check_designs.py --update    remember them as they are now (after changing a style on purpose, or for new categories)

The settings are kept in the file too: a new setting, or a new default, doesn't change old designs."""
import base64
import datetime
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))


class _Day(datetime.date):                                                    # calendars and "this year" designs go by today
    @classmethod
    def today(cls):
        return cls(2026, 12, 29)


datetime.date = _Day
import numpy as np  # noqa: E402

from vsg import anim, batch, params  # noqa: E402
from vsg.export import render  # noqa: E402

FILE = os.path.join(HERE, "designs.json")
SIZE = (32, 18)
FAR = 7.0                     # how far two small pictures may lie apart (0..255): other machines round a little differently
ALWAYS = [("Retro 3D & dither", k, s, t) for k in ("lava_lines", "lava_etched", "lava_ribbons", "blob_orbit", "blob_tumble", "dither_blobs", "lava_classic") for s, t in ((8556682, None), (3, 0.3))]


def sample():
    """Two styles of every category, always the same ones, and every fourth of them as a frame of a video."""
    out = list(ALWAYS)
    for n, (cat, (_kind, mod)) in enumerate(batch.CATEGORIES.items()):
        keys = sorted(k for k in mod.STYLES if k not in ("festive", "metal_own"))
        for i in (0, 1):
            k = keys[(n * 7 + i * (len(keys) // 2 + 1)) % len(keys)]
            out.append((cat, k, 1000 + n * 10 + i, 0.3 if (n + i) % 4 == 0 and anim.is_live(k, cat) else None))
    return list(dict.fromkeys(out))


def look(cat, style, seed, t, p):
    W, H = batch.size_for(cat, 16 / 9)
    doc = anim.draw(batch.CATEGORIES[cat][1], style, seed, W, H, "random", None, dict(p), t)[0]
    return np.asarray(render(doc, 480).convert("RGB").resize(SIZE), np.uint8)


def main():
    update = "--update" in sys.argv
    old = json.load(open(FILE, encoding="utf-8")) if os.path.exists(FILE) else {"params": params.RenderParams().to_dict() | {"cal_year": 2026}, "designs": {}}
    want = [(*json.loads(k), v) for k, v in old["designs"].items()] if not update else [(*q, None) for q in sample()]
    changed, broken, new, start = [], [], {}, time.time()
    for cat, style, seed, t, was in want:
        name = f"{cat} / {style} / {seed}" + (" (video)" if t is not None else "")
        if cat not in batch.CATEGORIES or style not in batch.CATEGORIES[cat][1].STYLES:
            changed.append(f"{name}: the style is gone")
            continue
        try:
            a = look(cat, style, seed, t, old["params"])
        except Exception:
            broken.append(f"{name}\n{traceback.format_exc()}")
            continue
        new[json.dumps([cat, style, seed, t])] = base64.b64encode(a.tobytes()).decode()
        if was is not None:
            far = float(np.abs(a.astype(int) - np.frombuffer(base64.b64decode(was), np.uint8).reshape(a.shape)).mean())
            if far > FAR:
                changed.append(f"{name}: looks different ({far:.0f})")
    print(f"{len(want)} designs in {time.time() - start:.0f} s")
    for q in broken:
        print("BROKEN  " + q)
    if update:
        json.dump({"params": old["params"], "designs": new}, open(FILE, "w", encoding="utf-8", newline="\n"), indent=0)
        print(f"remembered {len(new)}")
        return 1 if broken else 0
    for q in changed:
        print("CHANGED " + q)
    if changed:
        print("\nOld designs come out differently. Keep the old way for them (see word_set in vsg/params.py), or, if it is meant: python tests/check_designs.py --update")
    print("ok" if not changed and not broken else f"{len(changed)} changed, {len(broken)} broken")
    return 1 if changed or broken else 0


if __name__ == "__main__":
    sys.exit(main())
