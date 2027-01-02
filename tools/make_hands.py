"""Makes the poses in BENT of vsg/handposes.py: the man's reference hand, bent as vsg/handpose.py says, each as a grid that says how far a place is from the skin. The hand signs
there are 3D models given by the owner and stay as they are. Needs scipy and scikit-fmm; only for whoever changes a pose."""
import base64
import os
import sys
import zlib

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from vsg import batch, handpose as H  # noqa: E402,F401
CELL = 0.0140


def grid(pose, who="man"):
    """(lowest corner, distances)"""
    from scipy import ndimage
    import skfmm
    lo, hi = np.array((-0.95, -0.74, -0.45)), np.array((1.05, 1.30, 1.05))
    n = np.ceil((hi - lo) / CELL).astype(int)
    G = np.stack(np.meshgrid(*(lo[k] + np.arange(n[k]) * CELL for k in range(3)), indexing="ij"), -1).reshape(-1, 3)
    d = np.concatenate([H.solid(q, pose, who) for q in np.array_split(G, 24)]).reshape(n)
    lab, m = ndimage.label(d < 0)                                             # crumbs go
    if m > 1:
        big = 1 + int(np.argmax(np.bincount(lab.ravel())[1:]))
        d = np.where((lab > 0) & (lab != big), 0.02, d)
    hole, m = ndimage.label(d >= 0)                                           # and hollows nobody sees
    d = np.where((hole > 0) & (hole != hole[0, 0, 0]), -0.01, d)
    d = np.asarray(skfmm.distance(d, dx=CELL, narrow=0.16).filled(0.2) * np.sign(np.where(d == 0, 1, d)) * np.sign(np.where(d == 0, 1, d)))
    return lo, np.where(np.abs(d) >= 0.16, np.sign(d) * 0.16, d), n


def bake(pose):
    from scipy import ndimage
    import skfmm
    lo, d, n = grid(pose)

    def far(d):
        q = skfmm.distance(d, dx=CELL, narrow=0.14)
        return np.where(np.ma.getmaskarray(q), np.sign(d) * 0.14, np.ma.getdata(q))
    d = far(ndimage.gaussian_filter(d, 0.5))
    soft = 1.8 if pose == "hold" else 0.8
    whole = ndimage.gaussian_filter(far(far(d - 0.032) + 0.032), soft)        # narrow folds in the palm close: no creases where the parts meet
    front = np.clip((lo[2] + CELL * np.arange(n[2]) - 0.13) / 0.08, 0, 1)[None, None]                          # but fingers that lie before it stay apart
    d = whole * (1 - front) + ndimage.gaussian_filter(d, 1.5 if pose == "hold" else 0.5) * front
    on = np.argwhere(d < 0.05)
    a, b = np.maximum(on.min(0) - 3, 0), np.minimum(on.max(0) + 4, n)
    d = d[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
    v = np.clip(np.round(d * 500), -12, 28).astype(np.int16)                  # only near the skin it has to be known well
    z = zlib.compress(np.diff(v, axis=2, prepend=0).astype(np.int8).tobytes(), 9)
    return tuple(round(float(x), 5) for x in lo + a * CELL), d.shape, base64.b64encode(z).decode()


def main():
    from multiprocessing import Pool
    from vsg import handposes as K
    with Pool(4) as p:
        K.SOLID.update(zip(K.BENT, p.map(bake, K.BENT)))
    with open(os.path.join(ROOT, "vsg", "handposes.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f'"""{K.__doc__}"""\nBENT = {K.BENT}\nCELL, STEP = {CELL}, 500\nSOLID = {{\n' + "".join(f'    "{k}": ({a}, {tuple(map(int, b))}, "{c}"),\n' for k, (a, b, c) in K.SOLID.items()) + "}\n")


if __name__ == "__main__":
    main()
