"""Works out how cut diamonds look (vsg/stonecuts.py). Light is followed through the true shapes of a brilliant, a square and a long cut, for red, green and
blue apart (that is what makes the fire), and what is seen from above becomes flat areas with straight edges. Needs numpy and opencv; run it again after a change here."""
import base64
import math
import os
import struct
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

TAU, rad = math.tau, math.radians
N = 2.395, 2.417, 2.465                                                       # how strongly diamond bends the three colours (a little more apart than in truth)


def plane(az, tilt, p):
    n = np.array([math.sin(tilt) * math.cos(az), math.sin(tilt) * math.sin(az), math.cos(tilt)])
    return (*n, float(n @ np.array(p, float)))


def brilliant():
    """57 facets, one unit in radius."""
    g, table = 0.02, 0.57
    top = g + (1 - table) * math.tan(rad(34.5))
    P = [(0, 0, 1, top)]
    for i in range(8):
        a, b, r = TAU * i / 8, TAU * i / 8 + TAU / 16, table * math.cos(TAU / 16)
        P += [plane(a, rad(34.5), (math.cos(a), math.sin(a), g)), plane(b, rad(21.5), (r * math.cos(b), r * math.sin(b), top)), plane(a, math.pi - rad(40.8), (math.cos(a), math.sin(a), -g))]
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        P += [plane(a, rad(41.5), (math.cos(a), math.sin(a), g)), plane(a, math.pi - rad(42.2), (math.cos(a), math.sin(a), -g))]
    return np.array(P + [(math.cos(TAU * (i + 0.5) / 32), math.sin(TAU * (i + 0.5) / 32), 0, 1.0) for i in range(32)])


def square():
    """A princess cut."""
    g, P = 0.03, [(math.cos(TAU * i / 4), math.sin(TAU * i / 4), 0, 1.0) for i in range(4)]
    top = g + 0.28 * math.tan(rad(33))
    P.append((0, 0, 1, top))
    for i in range(4):
        a, b = TAU * i / 4, TAU * i / 4 + TAU / 8
        P += [plane(a, rad(33), (math.cos(a), math.sin(a), g)), plane(b, rad(24), (0.95 * math.cos(b), 0.95 * math.sin(b), top)), plane(a, math.pi - rad(56), (math.cos(a), math.sin(a), -g))]
        for da, t, e in ((0.62, 41.5, 0.94), (-0.62, 41.5, 0.94), (0.36, 40.2, 0.90), (-0.36, 40.2, 0.90), (0.12, 39.0, 0.86), (-0.12, 39.0, 0.86)):
            P.append(plane(a + da, math.pi - rad(t), (math.cos(a) * e, math.sin(a) * e, -g - (1 - e) * math.tan(rad(56)))))
    return np.array(P)


def long(hx=0.42, hy=1.0, crown=((38, 0.16), (26, 0.16)), low=((52, 0.25), (43, 0.35), (36, 0.4))):
    """A baguette with stepped slopes."""
    P, h = [], min(hx, hy)
    for az, d in ((0, hx), (TAU / 2, hx), (TAU / 4, hy), (3 * TAU / 4, hy)):
        c, s = math.cos(az), math.sin(az)
        P.append((c, s, 0, d))
        z, q = 0.03, 0.0
        for t, w in crown:
            P.append(plane(az, rad(t), ((d - q * h) * c, (d - q * h) * s, z)))
            z, q = z + w * h * math.tan(rad(t)), q + w
        top, z, q = z, -0.03, 0.0
        for t, w in low:
            P.append(plane(az, math.pi - rad(t), ((d - q * h) * c, (d - q * h) * s, z)))
            z, q = z - w * h * math.tan(rad(t)), q + w
    return np.array(P + [(0, 0, 1, top)])


def lamps(g):
    """A jeweller's shop: a few large lights and many small ones."""
    L = []

    def add(az, up, size, v):
        L.append((np.array([math.cos(up) * math.cos(az), math.cos(up) * math.sin(az), math.sin(up)]), math.cos(rad(size)), v))
    b = -TAU / 4 + g.uniform(-0.5, 0.5)
    add(b, rad(52), 30, 0.80)
    add(b + TAU / 2 + g.uniform(-0.4, 0.4), rad(42), 22, 0.46)
    add(b + 1.7, rad(34), 20, 0.62)
    add(b - 1.6, rad(40), 19, 0.56)
    for _ in range(12):
        add(g.uniform(0, TAU), rad(g.uniform(20, 74)), g.uniform(5, 9), g.uniform(1.0, 1.6))
    return L


def lit(D, L):
    z = D[:, 2]
    out = np.where(z > 0, 0.20 + 0.22 * z, 0.05)
    for d, c, v in L:
        out = np.where(D @ d > c, np.maximum(out, v), out)
    return np.where(z > math.cos(rad(8)), 0.03, out)                          # (whoever looks stands in the light: the dark arrows)


def trace(P, X, Y, n, L, bounce=14):
    """The light that comes up at the places X, Y."""
    F_, d, m = P[:, :3], P[:, 3], len(X)
    v = np.array([0, 0, -1.0])
    O = np.stack([X, Y, np.full(m, 6.0)], 1)
    nv, no = F_ @ v, O @ F_.T - d
    t = np.where(nv < 0, -no / np.where(nv < 0, nv, -1), -1e9)
    k, t0 = t.argmax(1), t.max(1)
    hit = t0 < np.where(nv > 1e-9, -no / np.where(nv > 1e-9, nv, 1), 1e9).min(1) - 1e-9
    hit &= (no[:, np.abs(nv) <= 1e-9] <= 0).all(1)
    o, F, V = O + v * t0[:, None], F_[k], np.repeat(v[None], m, 0)

    def bend(c, a, b):
        s2 = (a / b) ** 2 * (1 - c * c)
        ct = np.sqrt(np.clip(1 - s2, 0, 1))
        return np.where(s2 >= 1, 1.0, (((a * c - b * ct) / (a * c + b * ct)) ** 2 + ((a * ct - b * c) / (a * ct + b * c)) ** 2) / 2), ct
    c = -(V * F).sum(1)
    f, ct = bend(c, 1.0, n)
    out, w, D = f * lit(V + 2 * c[:, None] * F, L), 1 - f, V / n + (c / n - ct)[:, None] * F
    for _ in range(bounce):
        nd, q = D @ F_.T, d - o @ F_.T
        far = np.where(nd > 1e-9, q / np.where(nd > 1e-9, nd, 1), 1e9)
        far = np.where(far < 1e-7, 1e9, far)
        k = far.argmin(1)
        o = o + D * far[np.arange(m), k][:, None]
        F = F_[k]
        c = (D * F).sum(1)
        f, ct = bend(c, n, 1.0)
        out = out + w * (1 - f) * lit(D * n - (n * c - ct)[:, None] * F, L)
        w, D = w * f, D - 2 * c[:, None] * F
    return np.where(hit, out, 0), hit


def picture(P, seed, tilt, hx, spin, size=192):
    import cv2
    g = np.random.default_rng(seed)
    L = lamps(g)
    a, b = rad(g.normal(0, tilt)), rad(g.normal(0, tilt))
    R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]) @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    P = P.copy()
    if spin:
        t = g.uniform(0, TAU)
        P[:, :3] = P[:, :3] @ np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]).T
    low = P[:, 2] < -0.05
    P[low, :3] = P[low, :3] @ R.T                                             # (no stone is cut or set quite straight)
    w, h = round(size * hx), size
    X, Y = np.meshgrid(((np.arange(w) + 0.5) / w * 2 - 1) * hx, (np.arange(h) + 0.5) / h * 2 - 1)
    got = [trace(P, X.ravel(), Y.ravel(), n, L) for n in N]
    im, bare = np.stack([q[0].reshape(h, w) for q in got], 2), (~got[0][1].reshape(h, w)).astype(np.uint8)
    im = (np.clip(im, 0, 1.25) / 1.25 * 255).astype(np.uint8)
    if bare.any():
        im = np.stack([cv2.inpaint(np.ascontiguousarray(im[..., i]), bare, 3, cv2.INPAINT_TELEA) for i in range(3)], 2)
    return cv2.resize(cv2.medianBlur(im, 3), (w // 2, h // 2), interpolation=cv2.INTER_AREA) / 255 * 1.25


HUES = (0, 42), (42, 75), (75, 165), (165, 205), (205, 262), (262, 330)
#        shades, how much an edge may be made straighter, the least area, with fire, how hard the light is (the smaller a stone, the harder it looks)
LEVELS = ((4, 5.5, 260, False, 1.9), (4, 2.9, 80, False, 1.6), (6, 1.9, 36, True, 1.35), (7, 1.25, 18, True, 1.15), (8, 0.70, 8, True, 1.0))


def areas(im, round_, much):
    """For every level: [(shade, rings)]; shades 8 .. 13 are the colours of the fire. All lie from -1 to 1, each shade on the ones before it."""
    import cv2
    h, w = im.shape[:2]
    s = h / 2
    yy, xx = np.mgrid[0:h, 0:w]
    mask = (((xx + 0.5) / w * 2 - 1) ** 2 + ((yy + 0.5) / h * 2 - 1) ** 2 <= 1) if round_ else np.ones((h, w), bool)
    v = np.clip(im @ np.array([0.30, 0.59, 0.11]), 0, 1)
    lo, hi = np.percentile(v[mask], (4, 97))
    v = np.clip((v - lo) / (hi - lo + 1e-6), 0, 1)
    e = min(np.linspace(0.25, 1.4, 60), key=lambda e: abs((v[mask] ** e).mean() - much))      # as bright as asked
    v = v ** e
    a = np.clip(im, 0, 1)
    top = a.max(2)
    hue, fire = cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)[..., 0] * 2.0, ((top - a.min(2)) / (top + 1e-6) > 0.36) & (top > 0.42)

    def rings(M, eps, least):
        M = cv2.copyMakeBorder((M & mask).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT)
        C, tree = cv2.findContours(M, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        out = []
        for i, c in enumerate(C):
            q = cv2.approxPolyDP(c, eps, True)[:, 0] - 0.5
            if cv2.contourArea(c) < least or len(q) < 3:
                continue
            hole, turn = tree[0][i][3] >= 0, np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) > 0
            q = q[::-1] if turn == hole else q
            out.append(np.clip(np.round((q - np.array([w / 2, h / 2])) / s * 120), -127, 127).astype(int).tolist())
        return out
    got = []
    for n, eps, least, hot, hard in LEVELS:
        s_ = np.clip(0.5 - 0.12 * (hard - 1) + (v - 0.5) * hard, 0.01, 0.99)
        L = [(round(k * 7 / (n - 1)), rings(s_ >= k / n, eps, least)) for k in range(1, n)]
        if hot:
            L += [(8 + i, rings(fire & (hue >= p) & (hue < q), eps * 0.8, least * 0.8)) for i, (p, q) in enumerate(HUES)]
        got.append([q for q in L if q[1]])
    return float(v[mask].mean()), got


def one(job):
    kind, i = job
    P, tilt, hx, spin = {"round": (brilliant(), 0.9, 1.0, True), "square": (square(), 1.7, 1.0, False), "long": (long(), 2.0, 0.42, False)}[kind]
    much = {"round": 0.55, "square": 0.57, "long": 0.55}[kind] + 0.085 * math.sin(i * 2.39996)
    return areas(picture(P, 7000 + i + 500 * len(kind), tilt, hx, spin), kind == "round", much)


def pack(level):
    b = struct.pack("B", len(level))
    for shade, R in level:
        b += struct.pack("BB", shade, len(R)) + b"".join(struct.pack("B", min(255, len(r))) + b"".join(struct.pack("bb", *p) for p in r[:255]) for r in R[:255])
    return b


if __name__ == "__main__":
    MANY = {"round": 40, "square": 28, "long": 28}
    out = {}
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex:
        for kind, n in MANY.items():
            S = [q[1] for q in sorted(ex.map(one, [(kind, i) for i in range(n)]), key=lambda q: q[0])]      # the darkest first
            print(kind, [round(sum(len(r) for s in S for _k, R in s[l] for r in R) / n) for l in range(len(LEVELS))], "points at each level")
            out[kind] = base64.b85encode(zlib.compress(b"".join(pack(lv) for s in S for lv in s), 9)).decode()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "vsg", "stonecuts.py"), "w") as f:
        f.write('"""How cut diamonds look from above, worked out by tools/make_stones.py (light followed through their true shapes). Don\'t edit."""\n')
        f.write(f"MANY, LEVELS = {MANY}, {len(LEVELS)}\nDATA = {{\n")
        for k, v in out.items():
            f.write(f'    "{k}": "{v}",\n')
        f.write("}\n")
    print(os.path.getsize(f.name) // 1024, "KB")
