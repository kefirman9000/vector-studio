"""THE HOLE RULE test: no letter or digit, in any font, may have its holes filled in, however it is drawn.

Every glyph is drawn three ways: as the font gives it (even-odd), with the fill rule dropped (nonzero), and with the
fill rule dropped AND every contour turned the same way (the worst case, as when a path is rebuilt). The last two
must look the same as the first. Run:  python tests/test_text_holes.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np                                                    # noqa: E402

from vsg import fonts                                                 # noqa: E402
from vsg.core import Doc, Shape, Path, _contours, _area, _reverse_sub  # noqa: E402
from vsg.export import render                                         # noqa: E402

CHARS = "ABDOPQRabdegopq04689@%&$#"


def draw(key, mode):
    d = Doc(1400, 160, "#FFFFFF")
    sh, _w, _c, _s = fonts.text(key, CHARS, 700, 80, 90, 1360, "#000000", keep_case=True)
    for g in sh:
        p = g.path
        if mode == "same_way":
            out = []
            for sp, pts in _contours(p):
                out += sp if len(pts) < 3 or _area(pts) > 0 else _reverse_sub(sp)
            p = Path(out)
        d.add("T", Shape(p, fill="#000000", evenodd=(mode == "evenodd")))
    return np.asarray(render(d, 1400).convert("L"), dtype=np.int16)


def main():
    bad = []
    for key in fonts.FONTS:
        try:
            ref = draw(key, "evenodd")
        except Exception as e:                                        # a font that is not installed on this machine
            print(f"skip {key}: {e!r}")
            continue
        for mode in ("nonzero", "same_way"):
            diff = (np.abs(draw(key, mode) - ref) > 80).mean()
            if diff > 0.002:
                bad.append((key, mode, diff))
    for b in bad:
        print("FILLED HOLES:", *b)
    print("ok" if not bad else f"{len(bad)} failures")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
