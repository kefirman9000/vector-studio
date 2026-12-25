"""What lies behind the computer windows: a dithered sky, a grid that runs to the horizon, stars, stripes, rays...
Quiet enough for the windows to stay in front, and in a video everything drifts by whole rounds, so it loops."""
import math
import random

import numpy as np

from . import anim
from .core import Path, Shape, luminance, mix, polygon
from .retro_os2 import B8, blit

TAU = math.tau
KINDS = {"auto": "Auto (another one for every design)", "plain": "Plain color", "sky": "Dithered sky", "grid": "Grid to the horizon", "stars": "Twinkling stars",
         "dots": "Dots that swell", "checks": "Checkerboard", "stripes": "Slanted stripes", "rays": "Turning rays", "rings": "Growing rings",
         "waves": "Rolling waves", "tiles": "Old desktop tiles", "clouds": "Pixel clouds"}
MOTIFS = [["..#..", ".###.", "#####", ".###.", "..#.."], ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"], ["..#..", "..#..", "#####", "..#..", "..#.."],
          [".#.#.", "#####", "#####", ".###.", "..#.."], ["##..", "##..", "..##", "..##"], [".###.", "#...#", "#.#.#", "#...#", ".###."]]
CLOUD = ["......#####.........", "....#########..##...", "...############%###.", ".###################", "####################", ".##################."]


def _one(doc, paths, c):
    """Many shapes of one colour as a single one."""
    P = Path()
    for q in paths:
        P.cmds.extend(q.cmds)
    if P.cmds:
        doc.add("Behind", Shape(P, fill=c))


def _box(x, y, w, h):
    return polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def lay(doc, W, H, bg, state, dark="#0A0618", tint=None):
    """Draws a background under everything in doc. -> its kind. state: of the dice, the same in every frame. tint: a colour of the picture."""
    from .params import get
    kind = getattr(get(), "win_back", "auto")
    r = random.Random()
    r.setstate(state)
    r.random()
    lum = luminance(bg)
    if kind not in KINDS or kind == "auto":
        kind = r.choice(["plain"] * 4 + ["sky"] * 4 + ["grid", "grid", "dots", "dots", "checks", "stripes", "stripes", "rays", "rings", "waves", "waves", "tiles", "tiles"] + (["stars"] * 4 if lum < 0.12 else ["clouds"] * 2 if lum > 0.2 else []))
    if kind == "plain":
        return kind
    T, m = anim.t() or 0.0, min(W, H)
    rounds = anim.per_loop
    v = r.uniform
    # a second colour near the ground's own: darker or lighter, with a breath of the picture's colour
    c = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    full = max(c) - min(c) > 60                                               # a full colour stays one: deeper, never grey
    deep = lambda k: "#%02X%02X%02X" % tuple(round(q * (k if q == max(c) else k ** 1.5)) for q in c)
    if lum < 0.25 and max(c) < 190:
        near, far = (mix(mix(bg, "#FFFFFF", a), tint or "#FFFFFF", b) for a, b in ((0.10, 0.16), (0.16, 0.34)))
    elif full:
        near, far = deep(0.90), deep(0.78)
    else:
        near, far = mix(bg, tint or dark, 0.17), mix(bg, tint or dark, 0.36)
    old = doc.layers
    doc.layers = []
    doc.layer("Behind")
    go = r.choice([-1, 1])
    if kind in ("sky", "grid", "clouds"):
        px = m / 135
        nw, nh = math.ceil(W / px), math.ceil(H / px)
        jj, ii = np.mgrid[0:nh, 0:nw]
        y = jj / nh
        sway = 0.05 * math.sin(TAU * T * rounds(7))
        if kind == "sky":
            lean = v(-0.35, 0.35)
            V = np.clip((y + lean * (ii / nw - 0.5) + 0.05 * np.sin(TAU * (ii / nw * 1.5 + 0)) * math.cos(TAU * T * rounds(9)) + sway) * 2.0, 0, 2)
        elif kind == "grid":
            V = np.clip((1 - np.abs(y - 0.56) * 2.6 + sway) * 2.0, 0, 2)
        else:
            V = np.clip((y + sway * 0.5) * 1.6, 0, 2)
        A = np.clip(np.floor(V + B8[jj % 8, ii % 8] * 0.998), 0, 2).astype(int)
        blit(doc, "Behind", np.where(A == 0, -1, A - 1), 0, 0, px, [near, far])
        if kind == "grid":
            hy, c, t = H * 0.56, mix(far, tint or "#FFFFFF", 0.35) if lum < 0.25 else mix(far, dark, 0.22), m * 0.0022
            P, n = [_box(0, hy - t, W, t * 2)], 14
            run = (T * rounds(1.1)) % 1.0
            for i in range(n):                                                # they come nearer and nearer
                z = (i + run) / n
                yy = hy + (H - hy) * z ** 2.4
                P.append(_box(0, yy - t * (0.4 + 1.4 * z), W, 2 * t * (0.4 + 1.4 * z)))
            for i in range(-16, 17):
                a, b = W / 2 + i * W * 0.018, W / 2 + i * W * 0.17
                P.append(polygon([(a - t * 0.4, hy), (a + t * 0.4, hy), (b + t * 1.8, H), (b - t * 1.8, H)]))
            _one(doc, P, c)
        if kind == "clouds":
            w_ = len(CLOUD[0])
            C = np.array([[0 if q in "#%" else -1 for q in row] for row in CLOUD])
            for i in range(max(5, round(5 * W / H))):
                s = m * v(0.010, 0.019)
                span = W + 2 * w_ * s
                x = (v(0, 1) + go * T * (1 if s < m * 0.0145 else 2)) % 1.0 * span - w_ * s
                blit(doc, "Behind", C, x, H * v(0.02, 0.92), s, ["#FFFFFF" if lum > 0.2 else far])
    elif kind == "stars":
        px = m / 270
        B = [[], [], []]
        for i in range(round(110 * W * H / (m * m))):
            x, y, big, p, k = v(0, W), v(0, H), r.random(), r.random(), rounds(r.choice([2, 3, 4.5]))
            s = 0.5 + 0.5 * math.sin(TAU * (T * k + p))
            g = B[0 if s < 0.35 else 1 if s < 0.75 else 2]
            q = px * (1.6 if big > 0.8 else 1)
            g.append(_box(x - q / 2, y - q / 2, q, q))
            if big > 0.9:                                                     # a few with four rays that stretch and shrink
                e = q * (1.2 + 2.2 * s)
                g += [_box(x - e, y - q * 0.25, 2 * e, q * 0.5), _box(x - q * 0.25, y - e, q * 0.5, 2 * e)]
        for g, c in zip(B, (mix(bg, "#FFFFFF", 0.3), mix(bg, "#FFFFFF", 0.62), "#FFFFFF")):
            _one(doc, g, c if lum < 0.25 else mix(c, dark, 0.35))
    elif kind == "dots":
        d = m / r.choice([14, 18, 22])
        a, b, k = v(0.8, 1.6), v(0.8, 1.6), rounds(5)
        P = []
        from .core import circle
        for j in range(-1, math.ceil(H / (d * 0.866)) + 2):
            for i in range(-1, math.ceil(W / d) + 2):
                x, y = (i + 0.5 * (j % 2)) * d, j * d * 0.866
                s = 0.24 + 0.15 * math.sin(TAU * (a * x / W + b * y / H - T * k))
                P.append(circle(x, y, d * s))
        _one(doc, P, near)
    elif kind == "checks":
        d = m / r.choice([6, 8, 10])
        ox, oy = go * T * rounds(5) * 2 * d % (2 * d), T * rounds(5) * 2 * d % (2 * d)
        _one(doc, [_box(i * d + ox, j * d + oy, d, d) for j in range(-3, math.ceil(H / d) + 1) for i in range(-3, math.ceil(W / d) + 1) if (i + j) % 2 == 0], near)
    elif kind == "stripes":
        d, sl = m / r.choice([7, 10, 14]), H * v(0.5, 1.0) * go
        o = T * rounds(3.5) * 2 * d
        _one(doc, [polygon([(x, 0), (x + d, 0), (x + d + sl, H), (x + sl, H)]) for x in (i * 2 * d + o for i in range(-math.ceil((abs(sl) + 4 * d) / (2 * d)) - rounds(3.5), math.ceil((W + abs(sl)) / (2 * d)) + 1)) if -abs(sl) - 2 * d < x < W + abs(sl) + 2 * d], near)
    elif kind == "rays":
        n, R = r.choice([12, 16, 20]), math.hypot(W, H)
        a0 = go * T * TAU / n * rounds(4)
        cx, cy = W / 2, H / 2
        _one(doc, [polygon([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a)), (cx + R * math.cos(a + math.pi / n), cy + R * math.sin(a + math.pi / n))]) for a in (a0 + TAU * i / n for i in range(n))], near)
    elif kind == "rings":
        from .core import circle
        d = m / r.choice([7, 9, 12])
        run, n = (T * rounds(3)) % 1.0, math.ceil(math.hypot(W, H) / 2 / (2 * d)) + 1
        for i in range(n, -1, -1):
            for q, c in ((1, near), (0, bg)):
                rad = (2 * (i + run) + q - 1) * d
                if rad > 0:
                    doc.add("Behind", Shape(circle(W / 2, H / 2, rad), fill=c))
    elif kind == "waves":
        n, k, amp = r.choice([7, 9, 11]), r.choice([1.5, 2, 3]), v(0.35, 0.8)
        d = H / n
        for i in range(-2, n + 2, 2):
            P = []
            for e in (0, 1):
                L = [(W * u / 60, (i + e) * d + amp * d * math.sin(TAU * (k * u / 60 - go * T * rounds(5)) + 0.35 * i) + 0) for u in range(61)]
                P += L if not e else L[::-1]
            _one(doc, [polygon(P)], near)
    elif kind == "tiles":
        M = r.choice(MOTIFS)
        s = m / r.choice([75, 95, 120])
        n, step = len(M), len(M) + r.choice([3, 4, 6])
        k = rounds(4)
        ox, oy = go * T * k * step * s, T * k * step * s
        cells = [(i, j) for j in range(n) for i in range(n) if M[j][i] == "#"]
        X = [i * step * s + ox % (step * s) for i in range(-2, math.ceil(W / (step * s)) + 1)]
        Y = [j * step * s + oy % (step * s) for j in range(-2, math.ceil(H / (step * s)) + 1)]
        rows = {}
        for i, j in cells:                                                    # squares side by side become one bar: no seams
            rows.setdefault(j, []).append(i)
        bars = []
        for j, L in rows.items():
            a = b = L[0]
            for i in L[1:] + [99]:
                if i != b + 1:
                    bars.append((a, j, b + 1 - a))
                    a = i
                b = i
        _one(doc, [_box(x + a * s, y + j * s, w * s, s * 1.02) for y in Y for x in X for a, j, w in bars], near)
    doc.layers = [q for q in doc.layers if q[1]] + old
    return kind
