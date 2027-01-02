"""Makes the nets (SKIN) in vsg/handposes.py: the man's reference hand in every pose of vsg/handpose.py. The solid hands there (SOLID) are 3D models given by
the owner and stay as they are; with --solids they are bent from the open hand instead, each as a grid that says how far a place is from the skin.
Needs scipy and scikit-fmm; only for whoever changes a pose."""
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
    lo, d, n = grid(pose)
    d = ndimage.gaussian_filter(d, 0.7)
    on = np.argwhere(d < 0.05)
    a, b = np.maximum(on.min(0) - 3, 0), np.minimum(on.max(0) + 4, n)
    d = d[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
    v = np.clip(np.round(d * 500), -12, 28).astype(np.int16)                  # only near the skin it has to be known well
    z = zlib.compress(np.diff(v, axis=2, prepend=0).astype(np.int8).tobytes(), 9)
    return tuple(round(float(x), 5) for x in lo + a * CELL), d.shape, base64.b64encode(z).decode()


def surface(pose, who="man"):
    """The skin as nets (rows of rings): the five fingers and the palm. Every ring is felt out from the middle of the finger in the open hand, and bent with it."""
    from vsg import sculpt as S
    V = H.V

    def felt(mid, D, own, cap):
        """From mid outwards along the ways D (n x 3): where the skin is."""
        r = np.linspace(0, cap, 120)
        q = mid[None, None] + D[:, None] * r[None, :, None]
        d = own(q.reshape(-1, 3)).reshape(len(D), -1)
        out = np.where(d > 0, r[None], 9).min(1)
        return np.minimum(out, cap)
    nets, m = [], 24
    A = np.arange(m) * 2 * np.pi / m
    for i in range(5):
        P, N, T, s = H.line(pose, i, who)

        def own(q):
            v = H._axes(q, who)
            return S.smax(S.reference_hand(q.astype(np.float32), who), (v[i] - np.min(np.delete(v, i, 0), 0)) * 0.6, 0.03)
        go = np.gradient(P, axis=0)
        L = sum(b[4] for b in H.bones(pose, who)[i])
        ks = [int(round((x + H.BEFORE) / H.STEP)) for x in np.linspace(-0.10 if i < 4 else -0.02, L - 0.05, 26)]
        rows = []
        for k in ks:
            F = H._frame(go[k], V(0, 0, 1))
            D = np.cos(A)[:, None] * F[:, 0] + np.sin(A)[:, None] * F[:, 2]
            rows.append((k, felt(P[k], D, own, 0.15 if i < 4 else 0.22), D))
        R = np.array([q[1] for q in rows])
        R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
        R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
        out = [N[k] + (D * r[:, None]) @ T[k].T for (k, _r, D), r in zip(rows, R)]
        k = ks[-1]                                                            # the tip: felt out from one place to all sides
        F = H._frame(go[k], V(0, 0, 1))
        for b in (0.35, 0.70, 1.0, 1.25, 1.42, 1.56):
            D = np.cos(b) * (np.cos(A)[:, None] * F[:, 0] + np.sin(A)[:, None] * F[:, 2]) + np.sin(b) * F[:, 1]
            out.append(N[k] + (D * felt(P[k], D, own, 0.2)[:, None]) @ T[k].T)
        nets.append(np.array(out))
    m = 40
    A = np.arange(m) * 2 * np.pi / m

    def palm(q):
        v = H._axes(q, who)
        d = S.reference_hand(q.astype(np.float32), who)
        for i in range(5):
            P, _n, _t, s = H.line("open", i, who)
            k = ((q[:, None] - P[None, ::4]) ** 2).sum(-1).argmin(1) * 4
            d = S.smax(d, -np.maximum((0.02 if i < 4 else 0.06) - s[k], (v[i] - np.min(np.delete(v, i, 0), 0)) * 0.6), 0.03)
        return d
    rows = []
    for y in np.linspace(-0.66, 0.16, 26):
        x = np.linspace(-0.5, 0.5, 201)
        d = S.reference_hand(np.stack([x, np.full(201, y), np.full(201, 0.02)], 1).astype(np.float32), who)
        on = x[d < 0]
        cx = (on.min() + min(on.max(), 0.30)) / 2
        z, _h = H._deep(cx, y, who)
        D = np.stack([np.cos(A), 0 * A, np.sin(A)], 1)
        rows.append(np.array([cx, y, z]) + D * felt(np.array([cx, y, z]), D, palm, 0.45)[:, None])
    top = rows[-1]
    for k, up in ((0.90, 0.035), (0.68, 0.065), (0.35, 0.08), (0.02, 0.085)):  # over the knuckles
        rows.append(top.mean(0) + (top - top.mean(0)) * k + np.array([0, up, 0]))
    nets.append(np.array(rows))
    a, b = H.bones(pose, who)[4], H.rest(who)[0][0][0]
    a = a[0][2] * 0.45 + a[1][2] * 0.55
    b = b + V(0, -0.06, 0)
    F = H._frame(b - a, V(0, 0, 1))
    A = np.arange(20) * 2 * np.pi / 20
    nets.append(np.array([a + (b - a) * t + (0.085 + 0.01 * t) * w * (np.cos(A)[:, None] * F[:, 0] + np.sin(A)[:, None] * F[:, 2]) for t, w in zip(np.linspace(-0.2, 1.1, 9), (0.2, 0.75, 0.95, 1, 1, 1, 0.95, 0.7, 0.2))]))
    return nets


def main():
    from multiprocessing import Pool
    from vsg import handposes as K
    names = [k for k in K.SKIN if k != "open"]
    deep = list(K.SOLID)                                                       # (the others are only ever drawn as nets)
    with Pool(4) as p:
        solids, skins = p.map(bake, deep) if "--solids" in sys.argv else K.SOLID.values(), p.map(surface, names + ["open"])
    with open(os.path.join(ROOT, "vsg", "handposes.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f'"""{K.__doc__}"""\n')
        f.write(f"CELL, STEP = {CELL}, 500\nSOLID = {{\n" + "".join(f'    "{k}": ({a}, {tuple(map(int, b))}, "{c}"),\n' for k, (a, b, c) in zip(deep, solids)) + "}\nSKIN = {\n")
        for k, L in zip(names + ["open"], skins):
            raw = b"".join(np.round(q * 10000).astype("<i2").tobytes() for q in L)
            f.write(f'    "{k}": ({[q.shape[:2] for q in L]}, "{base64.b64encode(zlib.compress(raw, 9)).decode()}"),\n')
        f.write("}\n")


if __name__ == "__main__":
    main()
