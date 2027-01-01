"""The tidied vector files: no colour may be changed (that is how banding starts), the picture has to stay, every name in the SVG is there once."""
import collections
import os
import re
import sys
import xml.dom.minidom

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vsg import batch, export, neat, params  # noqa: E402

STYLES = ("silk_rings", "love_silk", "color_flower", "foil_cone", "stripe_cloth", "agate_slices", "brick_hop", "grind_lava", "fun_fair", "botanical_engraving", "os_storm", "state_flags_set")


def inks(doc):
    return {c.upper() for _n, q in doc.layers for s in q for c in (s.fill, s.stroke) if c} | {(doc.background or "").upper()}


def main():
    bad, seen = [], set()
    for _cat, (_kind, mod) in batch.CATEGORIES.items():
        for st in STYLES:
            if st not in mod.STYLES or st in seen:
                continue
            seen.add(st)
            doc = batch.make_one(mod, st, 7, 1600, 1200, "random", None, params.RenderParams())[0]
            for level in ("neat", "few"):
                new = neat.tidy(doc, level)
                if inks(new) - inks(doc):
                    bad.append(f"{st} {level}: colours that were not there")
                A, B = (np.asarray(export.render(d, 1600).convert("RGB")).astype(int) for d in (doc, new))
                spot = np.abs(A - B).reshape(300, 4, 400, 4, 3).mean((1, 3)).max(-1)      # (hairlines between two colours may blend otherwise)
                near = np.min([np.abs(A - np.roll(B, (y, x), (0, 1))).max(2) for y in (-1, 0, 1) for x in (-1, 0, 1)], 0)      # (or lie a pixel further)
                off = (near > 50).mean()
                if off > 0.001 and (spot > 40).mean() > 0.0002:
                    bad.append(f"{st} {level}: {off:.2%} of the picture differs")
                svg = export.to_svg(new)
                xml.dom.minidom.parseString(svg)
                twice = [k for k, n in collections.Counter(re.findall(r' id="([^"]+)"', svg)).items() if n > 1]
                if twice:
                    bad.append(f"{st} {level}: names used twice: {twice[:4]}")
    print("\n".join(bad) or f"ok, {len(seen)} designs")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
