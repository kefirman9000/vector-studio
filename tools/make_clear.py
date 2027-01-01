"""Works out the clear stones (vsg/clearcuts.py): the same cuts as make_stones.py, in the clean light of a bright dome, where the dark shape of whoever looks makes the arrows,
with the window of the shop mirrored in the table. Each is seen in PHASES steps as it rocks in the light, so that in a video its facets really flash. Needs numpy and opencv."""
import base64
import math
import os
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import make_stones as M

TAU, rad = math.tau, math.radians
PHASES, LOOKS = 12, {"round": 3, "square": 2, "long": 2}


def dome(D, _L):
    el, az = np.degrees(np.arcsin(np.clip(D[:, 2], -1, 1))), np.arctan2(D[:, 1], D[:, 0])
    ease = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
    v = 0.10 + 0.90 * ease(el, 12, 26) * (0.80 + 0.20 * np.cos(az + 1.6) - 0.30 * (np.cos(4 * az + 0.6) > 0.72))
    v = v + 0.55 * ((np.abs(el - 40) < 7) & (np.cos(3 * az - 0.5) > 0.80))
    return np.where(el < 2, 0.04, v) * (0.04 + 0.96 * ease(90 - el, 13, 19))


def one(job):
    import cv2
    M.lit = dome
    kind, look, k = job
    P, hx = {"round": (M.brilliant(), 1.0), "square": (M.square(), 1.0), "long": (M.long(), 0.42)}[kind]
    t, size = TAU * (k / PHASES + 0.37 * look), 224
    a, b, s = rad(5.0) * math.sin(t), rad(6.0) * math.cos(t), (0.13, 0.36, 0.62)[look] if kind == "round" else 0.0
    rx, ry = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]), np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    P = P.copy()
    P[:, :3] = P[:, :3] @ np.array([[math.cos(s), -math.sin(s), 0], [math.sin(s), math.cos(s), 0], [0, 0, 1]]).T
    P[:, :3] = P[:, :3] @ (rx @ ry).T
    w, h = round(size * hx), size
    X, Y = np.meshgrid(((np.arange(w) + 0.5) / w * 2 - 1) * hx, (np.arange(h) + 0.5) / h * 2 - 1)
    got = [M.trace(P, X.ravel(), Y.ravel(), n, None) for n in M.N]
    im, bare = np.stack([q[0].reshape(h, w) for q in got], 2), (~got[0][1].reshape(h, w)).astype(np.uint8)
    im = (np.clip(im, 0, 1.25) / 1.25 * 255).astype(np.uint8)
    if bare.any():
        im = np.stack([cv2.inpaint(np.ascontiguousarray(im[..., i]), bare, 3, cv2.INPAINT_TELEA) for i in range(3)], 2)
    im = cv2.medianBlur(im, 3)
    hot = np.zeros((h, w), np.uint8)                                          # the window in the table, with its bar
    x, y = -0.20 * hx + 0.13 * hx * math.cos(t), -0.24 + 0.08 * math.sin(t)
    for p, q in ((-0.23, 0.02), (0.07, 0.25)) if kind != "long" else ((-0.5, 0.95),):
        R = [(x + p * hx + 0.07, y - 0.13), (x + q * hx + 0.07, y - 0.13 - 0.05), (x + q * hx - 0.05, y + 0.13 - 0.05), (x + p * hx - 0.05, y + 0.13)]
        cv2.fillPoly(hot, [np.round([((a_ / hx + 1) / 2 * w * 16, (b_ + 1) / 2 * h * 16) for a_, b_ in R]).astype(np.int32)], 1, cv2.LINE_8, 4)
    im[hot > 0] = 255
    im = cv2.resize(im, (w // 2, h // 2), interpolation=cv2.INTER_AREA) / 255 * 1.25
    return M.areas(im, kind == "round", 0.60)[1]


if __name__ == "__main__":
    out = {}
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex:
        for kind, n in LOOKS.items():
            S = list(ex.map(one, [(kind, i, k) for i in range(n) for k in range(PHASES)]))
            print(kind, [round(sum(len(r) for s in S for _k, R in s[lv] for r in R) / len(S)) for lv in range(len(M.LEVELS))], "points at each level", flush=True)
            out[kind] = base64.b85encode(zlib.compress(b"".join(M.pack(lv) for s in S for lv in s), 9)).decode()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "vsg", "clearcuts.py"), "w") as f:
        f.write('"""How clear stones look from above as they rock in the light, worked out by tools/make_clear.py (light followed through their true shapes). Don\'t edit."""\n')
        f.write(f"PHASES, LOOKS, LEVELS = {PHASES}, {LOOKS}, {len(M.LEVELS)}\nDATA = {{\n")
        for k, v in out.items():
            f.write(f'    "{k}": "{v}",\n')
        f.write("}\n")
    print(os.path.getsize(f.name) // 1024, "KB")
