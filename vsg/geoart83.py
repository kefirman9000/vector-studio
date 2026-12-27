"""Drawn with patterns (own designs):
  pattern_snake - a long snake that loops over itself, every stretch of it in another pattern
  comb_strokes  - strokes that follow a hidden stream, made of fine teeth that go from thick to thin"""
import math

import numpy as np

from . import anim, params
from .core import Doc, Shape, polygon
from .geoart import _out
from .overprint import SC, _to_path

TAU = math.tau
INKS = [("Gold On Black", "#14150F", ["#D9B24A", "#F4E4B0", "#A87F24"], True), ("Bone On Wine", "#5E2438", ["#FFFFFF", "#1A0A10", "#F2C8A0"], True), ("Emerald On Night", "#0C1B1C", ["#5AE0A8", "#F2F7E8", "#1F9A7A"], True), ("Black On Paper", "#F6F2E8", ["#16130F", "#1F8A4A", "#C8402A"], False),
        ("Indigo On Cream", "#F3ECDC", ["#23307A", "#E0563A", "#E8A83A"], False), ("Coral On Navy", "#141C3A", ["#FF6A4A", "#FFE0B0", "#4AB8D8"], True), ("Violet On Lilac", "#EDE4F4", ["#4A2A8A", "#E04A8A", "#2A9AA8"], False), ("Neon On Black", "#08080C", ["#3AF0A0", "#FF4AB8", "#FFE84A"], True),
        ("Copper On Teal", "#0E3A40", ["#F0A070", "#FFF0DC", "#6AD0C0"], True), ("Red On White", "#FFFFFF", ["#C81A24", "#141414", "#F0A0A0"], False)]


def _pick(rng):
    want = params.get().background
    P = [q for q in INKS if (not q[3] if want in ("white", "light") else q[3] if want in ("dark", "black") else True)]
    nm, bg, C, dark = rng.choice(P)
    return nm, "#FFFFFF" if want == "white" else bg, C, dark


def _i(P):
    return [(int(round(x * SC)), int(round(y * SC))) for x, y in P]


def _track(rng, X, Y):
    """The way the snake lies, as a dense line, from the tail to the head, and how thick it may be: where it crosses itself it does so steeply."""
    best = None
    for _ in range(60):
        k = rng.choice(["knot", "knot", "coil", "coil", "wave"])
        w = np.linspace(0, 1, 1400)
        if k == "knot":                                                       # a figure of loops, not quite closed
            p, q = rng.choice([(2, 3), (3, 2), (3, 4), (1, 2), (2, 1)] if X > 0.8 * Y else [(3, 2), (4, 3), (2, 1), (2, 3)])
            a0 = rng.uniform(0, TAU)
            u = a0 + TAU * rng.uniform(0.70, 0.86) * w
            x, y = np.sin(p * u + rng.choice([0.5, 1.0, 1.57])), np.sin(q * u)
        elif k == "coil":                                                     # loops in a row
            n = rng.choice([1.5, 2, 2.5, 3]) if max(X, Y) > 1.3 * min(X, Y) else rng.choice([1.5, 2])
            u = TAU * n * w + rng.uniform(0, TAU)
            b = rng.uniform(0.30, 0.44)
            x, y = 2 * w - 1 + b * np.cos(u) * 1.2, np.sin(u)
            if Y > X:
                x, y = y, x
        else:                                                                 # bends up and down, without a crossing
            n = rng.choice([2.5, 3.5, 4.5])
            x, y = 2 * w - 1, np.sin(TAU * n / 2 * w * 2 + rng.uniform(0, 1))
            x = x + 0.10 * np.sin(TAU * n * w * 2)
            if Y > X:
                x, y = y, x
        if rng.random() < 0.5:
            x = -x
        if rng.random() < 0.5:
            x, y = x[::-1], y[::-1]
        P = np.stack([x, y], 1)
        lo, hi = P.min(0), P.max(0)
        P = (P - (lo + hi) / 2) / ((hi - lo) / 2) * np.array([X, Y])
        d = np.hypot(*np.diff(P, axis=0).T)
        s = np.concatenate([[0], np.cumsum(d)])
        L = s[-1]
        g = np.linspace(0, L, 1200)
        P = np.stack([np.interp(g, s, P[:, 0]), np.interp(g, s, P[:, 1])], 1)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        a = np.unwrap(np.arctan2(T[:, 1], T[:, 0]))
        bend = np.abs(np.gradient(a, g))
        r = 0.86 / max(np.quantile(bend[20:-20], 0.995), 1e-6)                # half as thick as its tightest bend allows
        Q, U, G = P[::8], T[::8], g[::8]
        D = np.hypot(Q[:, None, 0] - Q[None, :, 0], Q[:, None, 1] - Q[None, :, 1])
        apart = np.abs(G[:, None] - G[None])
        steep = np.abs(U[:, None, 0] * U[None, :, 1] - U[:, None, 1] * U[None, :, 0])
        lim = 0.17 * min(X, Y)
        r = min(r, lim)
        for _s in range(12):                                                  # side by side it must not touch itself
            near = (apart > 5.0 * r) & (D < 2.35 * r)
            if near.any() and (steep[near] < 0.55).any():
                r *= 0.9
            else:
                break
        else:
            continue
        # the head needs room: nothing lies near it except what it lies on
        head = P[-1] + T[-1] * 2.2 * r
        if abs(head[0]) > X + 0.8 * r or abs(head[1]) > Y + 0.8 * r:
            continue
        if (np.hypot(*(P[:-120] - head).T) < 2.0 * r).any() or (np.hypot(*(P[120:] - P[0]).T) < 1.6 * r).any():
            continue
        if best is None or r ** 1.7 * L > best[3]:
            best = (P, T, r, r ** 1.7 * L, g, L, k)
        if r > 0.125 * min(X, Y) and rng.random() < 0.5:
            best = (P, T, r, 0, g, L, k)
            break
    return best


def _through(P, u):
    """A smooth line through the points P, at the places u (0..len-1)."""
    P = np.array([P[0], *P, P[-1]], float)
    i = np.clip(u.astype(int), 0, len(P) - 4)
    f = (u - i)[:, None]
    a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return [tuple(q) for q in 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)]


def pattern_snake(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    t = anim.t() or 0.0
    nm, bg, C, dark = _pick(rng)
    fr = ch(["ring", "frame", "none", "none"])
    pad = 0.80 if fr == "none" else 0.66 if fr == "frame" else 0.60
    got = None
    while got is None:
        got = _track(rng, W / m / 2 * pad * (1.0 if W / m < 1.3 else 0.96), H / m / 2 * pad * (1.0 if H / m < 1.3 else 0.96))
    P, T, r, _a, g, L, _k = got
    P = P * m + np.array([W / 2, H / 2])
    g, L, r = g * m, L * m, r * m
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    n = len(P)
    w = g / L
    R = r * np.clip(np.minimum(1.0, (w / 0.20 + 0.02)) ** 0.62, 0.03, 1) * (1 - 0.20 * np.exp(-((w - 0.985) / 0.022) ** 2))      # thin at the tail, a neck before the head
    at = lambda s: (np.array([np.interp(s, g, P[:, 0]), np.interp(s, g, P[:, 1])]), np.array([np.interp(s, g, N[:, 0]), np.interp(s, g, N[:, 1])]), float(np.interp(s, g, R)))

    def spot(s, q):                                                           # s along the snake, q across (-1..1)
        p, e, h = at(s)
        return tuple(p + e * h * q)

    def cell(s0, s1, q0, q1, k=5):
        a = [spot(s0 + (s1 - s0) * i / k, q0) for i in range(k + 1)]
        b = [spot(s0 + (s1 - s0) * i / k, q1) for i in range(k + 1)]
        return a + b[::-1]

    doc = Doc(W, H, bg)
    doc.layer("Around")
    ink, two, three = C
    put = lambda layer, Q, c: Q and doc.add(layer, Shape(_to_path([_i(z) for z in Q]), fill=c))
    # round it: a ring or a frame, small stars
    cx, cy = W / 2, H / 2
    star = lambda x, y, s: [(x + s * (1 if i % 2 == 0 else 0.26) * math.sin(TAU * i / 8), y - s * (1 if i % 2 == 0 else 0.26) * math.cos(TAU * i / 8)) for i in range(8)]
    if fr != "none":
        a, b = W / 2 - 0.055 * m, H / 2 - 0.055 * m
        for d, h in ((0, 0.0045), (0.020, 0.0016), (0.028, 0.0016)):
            if fr == "ring":
                o = [(cx + (a - d * m) * math.cos(TAU * i / 300), cy + (b - d * m) * math.sin(TAU * i / 300)) for i in range(300)]
                q = [(cx + (a - (d + h) * m) * math.cos(TAU * i / 300), cy + (b - (d + h) * m) * math.sin(TAU * i / 300)) for i in range(300)]
            else:
                o = [(cx - a + d * m, cy - b + d * m), (cx + a - d * m, cy - b + d * m), (cx + a - d * m, cy + b - d * m), (cx - a + d * m, cy + b - d * m)]
                e = d + h
                q = [(cx - a + e * m, cy - b + e * m), (cx + a - e * m, cy - b + e * m), (cx + a - e * m, cy + b - e * m), (cx - a + e * m, cy + b - e * m)]
            doc.add("Around", Shape(_to_path([_i(o), _i(q)[::-1]]), fill=ink, evenodd=True))
        k = 4 * ch([4, 6, 8])
        for i in range(k):                                                    # beads on it
            u = TAU * (i + 0.5 * 0) / k
            if fr == "ring":
                x, y = cx + (a - 0.0145 * m) * math.cos(u), cy + (b - 0.0145 * m) * math.sin(u)
            else:
                j, f = divmod(i, k // 4)
                f = f / (k // 4)
                a_, b_ = a - 0.0145 * m, b - 0.0145 * m
                x, y = [(cx - a_ + 2 * a_ * f, cy - b_), (cx + a_, cy - b_ + 2 * b_ * f), (cx + a_ - 2 * a_ * f, cy + b_), (cx - a_, cy + b_ - 2 * b_ * f)][j]
            q = 0.012 * m
            doc.add("Around", Shape(polygon([(x + q * 1.5 * math.cos(TAU * z / 24), y + q * 1.5 * math.sin(TAU * z / 24)) for z in range(24)]), fill=bg))
            doc.add("Around", Shape(polygon([(x, y - q), (x + q, y), (x, y + q), (x - q, y)]), fill=two))
    free = []
    for _ in range(900):
        if len(free) >= ch([26, 34, 44]) * max(W, H) / m:
            break
        x, y = v(0.09, 0.91) * W, v(0.09, 0.91) * H
        if fr == "ring" and ((x - cx) / (W / 2 - 0.12 * m)) ** 2 + ((y - cy) / (H / 2 - 0.12 * m)) ** 2 > 1:
            continue
        if np.hypot(P[:, 0] - x, P[:, 1] - y).min() < r * 1.0 + 0.030 * m or math.hypot(x - P[-1, 0], y - P[-1, 1]) < 5.2 * r or any(math.hypot(x - a, y - b) < 0.055 * m for a, b, _q in free):
            continue
        free.append((x, y, v(0, 1)))
    for i, (x, y, q) in enumerate(free):
        s = m * (0.005 + 0.010 * q) * (1 + 0.35 * math.sin(TAU * (t + q * 7)) if anim.t() is not None else 1)
        put("Around", [star(x, y, s * 1.35)] if i % 3 else [[(x + s * 0.45 * math.cos(TAU * z / 16), y + s * 0.45 * math.sin(TAU * z / 16)) for z in range(16)]], two if i % 2 else three)
    # the body: from the tail to the head, piece by piece, each with a gap of page colour at its sides, so that it passes over what lies below
    kinds = ["ribs", "scales", "lengths", "ladder", "chevrons", "beads", "diamonds", "bars", "waves"]
    rng.shuffle(kinds)
    parts = []
    s = 0.0
    while s < L * 0.955:                                                      # patterns change along it
        e = min(L * 0.955, s + r * v(5.0, 9.0))
        if L * 0.955 - e < 3 * r:
            e = L * 0.955
        parts.append((s, e))
        s = e
    move = (2.0 * t) if anim.t() is not None else 0.0                         # how many steps the patterns have moved on
    gap = 0.011 * m
    step = r * 0.6
    base = bg
    todo = []
    for z, (s0, s1) in enumerate(parts):
        kd = kinds[z % len(kinds)]
        solid = kd in ("ladder", "beads", "waves")
        u = r * {"ribs": 0.155, "scales": 0.52, "lengths": 1.0, "ladder": 0.42, "chevrons": 0.44, "beads": 0.62, "diamonds": 0.95, "bars": 0.30, "waves": 0.9}[kd]
        todo.append((s0, s1, kd, solid, u))
    S = np.arange(0, L * 0.955 + step, step)
    pieces = [(a, min(b, L * 0.957)) for a, b in zip(S[:-1], S[1:]) if a < L * 0.957]
    from .overprint import _clip
    import pyclipper as pc
    lap = 0.05 * r                                                            # every piece reaches back over the one before: no seams
    for a_, b_ in pieces:                                                     # pieces in order; what belongs to a piece is cut to it
        a, b = a_ + lap, b_ + lap
        doc.add("Around", Shape(polygon([spot(a, -1 - gap / max(at(a)[2], 1)), *[spot(a + (b - a) * i / 4, -1 - gap / max(at(a + (b - a) * i / 4)[2], 1)) for i in range(1, 5)],
                                         *[spot(b - (b - a) * i / 4, 1 + gap / max(at(b - (b - a) * i / 4)[2], 1)) for i in range(5)]]), fill=base))
        a, b = max(0.0, a_ - lap), min(b_ + lap, L * 0.957)
        ink_, tw_ = [], []
        for s0, s1, kd, solid, u in todo:
            if s1 < a or s0 > b:
                continue
            for q0, q1 in ((0.05, 0.17), (0.25, 0.31)) if s0 > 0 and s0 + 0.31 * r > a and s0 < b else ():      # a band where the pattern changes
                c0, c1 = max(a, s0 + q0 * r), min(b, s0 + q1 * r)
                if c1 > c0:
                    ink_.append(_i(cell(c0, c1, -1, 1, 6)))
            lo, hi = max(a, s0 + (0.42 * r if s0 > 0 else 0)), min(b, s1)
            if hi <= lo:
                continue
            k0 = math.floor((lo - s0) / u - move) - 1
            k1 = math.ceil((hi - s0) / u - move) + 1
            Q, Q2 = [], []
            for k in range(k0, k1 + 1):
                c = s0 + (k + move) * u
                if kd == "ribs":                                              # fine rings
                    Q.append([spot(c + 0.45 * u * 0 + r * 0.16 * (1 - q * q), q) for q in np.linspace(-1, 1, 13)] + [spot(c + u * 0.42 + r * 0.16 * (1 - q * q), q) for q in np.linspace(1, -1, 13)])
                elif kd == "bars":                                            # thick to thin across the stretch
                    f = np.clip((c - s0) / max(s1 - s0, 1), 0, 1)
                    Q.append(cell(c, c + u * (0.18 + 0.62 * f), -1, 1))
                elif kd == "scales":
                    for j in range(5):
                        q = -1 + 2 * (j + 0.5 * (k % 2)) / 4.5
                        for h, lay in ((0.27, Q), (0.15, Q2)):
                            A = [(c + u * 1.15 * math.sin(math.pi * i / 14) * h / 0.27, q - h * math.cos(math.pi * i / 14)) for i in range(15)]
                            B = [(c + u * 1.15 * math.sin(math.pi * i / 14) * (h - 0.055) / 0.27, q - (h - 0.055) * math.cos(math.pi * i / 14)) for i in range(15)]
                            lay.append([spot(x, max(-1, min(1, y))) for x, y in A + B[::-1]])
                elif kd == "chevrons":
                    e = r * 0.55
                    Q.append([spot(c + e * (1 - abs(q)), q) for q in (-1, -0.5, 0, 0.5, 1)] + [spot(c + u * 0.5 + e * (1 - abs(q)), q) for q in (1, 0.5, 0, -0.5, -1)])
                elif kd == "ladder":                                          # one half full, the other in steps
                    Q.append(cell(c, c + u * 0.80, -0.04, 0.94))
                elif kd == "beads":
                    Q2.append([spot(c + u * 0.36 * math.cos(TAU * i / 26), 0.36 * u / r * math.sin(TAU * i / 26) * r / max(at(c)[2], 1)) for i in range(26)])
                elif kd == "diamonds":
                    f = lambda h: [spot(c + u * 0.5 * h, 0), spot(c, 0.92 * h), spot(c - u * 0.5 * h, 0), spot(c, -0.92 * h)]
                    Q.append(f(0.92))
                    Q2.append(f(0.50))
                    for sg in (-1, 1):
                        Q2.append([spot(c + u * 0.5 + u * 0.17 * math.cos(TAU * i / 12), sg * 0.70 + 0.17 * u / r * math.sin(TAU * i / 12)) for i in range(12)])
                elif kd == "waves":
                    pass
            if kd == "lengths":                                               # lines that run along it
                for j in range(9):
                    q = -0.94 + 1.88 * (j + 0.5) / 9
                    h = 0.018 + 0.072 * (1 - abs((j + 0.5) / 9 * 2 - 1))
                    Q.append(cell(lo, hi + 0.03 * r, q - h, q + h))
            if kd == "ladder":
                Q.append(cell(lo, hi + 0.03 * r, -0.96, -0.16))
            if kd == "beads":
                Q.append(cell(lo, hi + 0.03 * r, -0.96, -0.58))
                Q.append(cell(lo, hi + 0.03 * r, 0.58, 0.96))
            if kd == "waves":
                X = np.linspace(lo, hi + 0.03 * r, 10)
                for j in range(6):
                    q = lambda x: -0.80 + 1.60 * j / 5 + 0.10 * math.sin(TAU * ((x - s0) / u - move))
                    Q.append([spot(x, q(x) - 0.075) for x in X] + [spot(x, q(x) + 0.075) for x in X[::-1]])
            stretch = _i(cell(lo, hi, -1, 1, 6))
            stretch = stretch if pc.Area(stretch) > 0 else stretch[::-1]
            for lay, out in ((Q, ink_), (Q2, tw_)):
                J = [q if pc.Area(q) > 0 else q[::-1] for q in (_i(z) for z in lay) if abs(pc.Area(q)) > 1]
                if J:
                    out += _clip(J, [stretch], pc.CT_INTERSECTION)
        # its outline on both sides
        for sg in (-1, 1):
            ink_.append(_i([spot(a + (b - a) * i / 6, sg * (1 + 0.0032 * m / max(at(a)[2], 1))) for i in range(7)] + [spot(b - (b - a) * i / 6, sg * (1 - 0.0010 * m / max(at(a)[2], 1))) for i in range(7)]))
        if ink_:
            doc.add("Around", Shape(_to_path(ink_), fill=ink))
        if tw_:
            doc.add("Around", Shape(_to_path(tw_), fill=two))
    # the head
    p, e, _h = at(L * 0.955)
    f = T[int(0.955 * (n - 1))]
    e = np.array([-f[1], f[0]])
    h = r
    nod = 0.10 * math.sin(TAU * t) if anim.t() is not None else 0.0
    ca, sa = math.cos(nod), math.sin(nod)
    f, e = f * ca + e * sa, e * ca - f * sa
    at2 = lambda Q: [tuple(p + f * h * x + e * h * y) for x, y in Q]
    top = [(-0.10, 0.80), (0.35, 0.90), (0.95, 1.18), (1.55, 1.20), (2.20, 0.92), (2.75, 0.62), (2.98, 0.30), (3.02, 0.0)]
    u_ = np.linspace(0, len(top) - 1, 60)
    H_ = _through(top, u_)
    skull = H_ + [(x, -y) for x, y in H_[::-1]]
    big = lambda Q, k: [(1.4 + (x - 1.4) * k, y * k) for x, y in Q]
    lick = (0.5 + 0.5 * math.sin(TAU * 3 * t)) if anim.t() is not None else 0.8
    tl = 0.5 + 0.75 * lick
    tongue = [(2.9, 0.07), (3.0 + tl * 0.62, 0.06), (3.0 + tl * 1.05, 0.30), (3.0 + tl * 1.12, 0.22), (3.0 + tl * 0.78, 0.0), (3.0 + tl * 1.12, -0.22), (3.0 + tl * 1.05, -0.30), (3.0 + tl * 0.62, -0.06), (2.9, -0.07)]
    put("Around", [at2(tongue)], three if three != ink else two)
    put("Around", [at2(big(skull, 1.14))], bg)
    full = rng.random() < 0.5                                                 # a dark or a light head
    put("Around", [at2(skull)], ink)
    if not full:
        put("Around", [at2(big(skull, 0.90))], bg)
    c1, c2 = (bg, ink) if full else (ink, bg)
    for sg in (-1, 1):                                                        # seen from above: two eyes, nostrils, a mark on the brow
        E = lambda a, b, k=28: [(1.72 + a * math.cos(TAU * i / k) * 0.94 - sg * b * math.sin(TAU * i / k) * 0.34, sg * 0.66 + b * math.sin(TAU * i / k) * 0.94 + sg * a * math.cos(TAU * i / k) * -0.34) for i in range(k)]
        put("Around", [at2(E(0.34, 0.22))], two if two != bg else c1)
        put("Around", [at2(E(0.26, 0.055))], "#0A0A0A" if dark or two != "#141414" else "#FFFFFF")
        put("Around", [at2([(2.62 + 0.09 * math.cos(TAU * i / 14), sg * 0.24 + 0.05 * math.sin(TAU * i / 14)) for i in range(14)])], c1)
    put("Around", [at2([(1.05 + 0.42 * x, 0.30 * y) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))])], c1)
    put("Around", [at2([(1.05 + 0.20 * x, 0.14 * y) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))])], c2)
    for k in range(3):
        x = 0.16 + 0.22 * k
        put("Around", [at2([(x, y) for y in np.linspace(-0.62, 0.62, 9)] + [(x + 0.09, y) for y in np.linspace(0.62, -0.62, 9)])], c1)
    inf = _out("pattern_snake", f"{nm} Snake", f"Coiled Snake With Decorative Patterns, {nm}, Line Art Serpent With Stars, Mystic Boho Poster Design", [f"Patterned Serpent, {nm}", "Mystical Snake Line Art", "Ornamental Snake Print"], "A long snake that loops over itself, every stretch in another pattern.",
               ["snake", "serpent", "coiled", "pattern", "line art", "mystic", "boho", "ornament", "reptile", "scales", "stars", "celestial", "tattoo", "poster", nm.split()[0].lower()], [ink, two, three], bg)
    inf["own_page"] = True
    return doc, inf


def comb_strokes(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    t = anim.t() or 0.0
    nm, bg, C, _dark = _pick(rng)
    st = np.random.default_rng(rng.getrandbits(32))
    K = [(st.uniform(0.6, 2.6), st.uniform(0, TAU), st.uniform(0, TAU), 1 / (i + 1.2)) for i in range(4)]
    kind = ch(["wind", "wind", "whirl", "waves"])
    wx, wy = v(0.3, 0.7) * W, v(0.3, 0.7) * H
    a0 = v(0, TAU)

    def way(x, y):
        a = sum(k * math.sin(q * (x * math.cos(d) + y * math.sin(d)) / m * 2.4 + p) for q, d, p, k in K)
        if kind == "whirl":
            return math.atan2(y - wy, x - wx) + math.pi / 2 + 0.55 * a
        if kind == "waves":
            return 0.9 * a + a0 * 0.0
        return a0 + 1.5 * a

    big = ch([0.040, 0.050, 0.062]) * m                                       # width of a stroke
    pad = 0.055 * m
    cell = big * 0.25
    gx, gy = int(W / cell) + 2, int(H / cell) + 2
    used = np.zeros((gx, gy), bool)
    room = lambda x, y, h: not used[max(0, int((x - h) / cell)):int((x + h) / cell) + 1, max(0, int((y - h) / cell)):int((y + h) / cell) + 1].any()
    doc = Doc(W, H, bg)
    doc.layer("Strokes")
    by = {}
    ds = big * 0.12
    seeds = [(v(pad, W - pad), v(pad, H - pad)) for _ in range(5200)]
    inks = [C[0]] * ch([3, 5, 8]) + [C[1]] * 2 + [C[2]]
    one = rng.random() < 0.35
    for z, (x0, y0) in enumerate(seeds):
        w = big * (1.0 if z < 500 else 0.62 if z < 1800 else 0.36)
        gap = 0.62 * w
        if not room(x0, y0, gap):
            continue
        line = [(x0, y0)]
        for sg in (1, -1):
            x, y = x0, y0
            last = way(x, y)
            half = []
            for _ in range(int(v(40, 150) * (1.4 if w == big else 0.8))):
                a = way(x, y)
                if abs(math.remainder(a - last, TAU)) * w > 0.95 * ds * 1.7:  # it would bend too hard for its width
                    break
                last = a
                x += sg * ds * math.cos(a)
                y += sg * ds * math.sin(a)
                if not (pad < x < W - pad and pad < y < H - pad) or not room(x, y, gap):
                    break
                half.append((x, y))
            line = half[::-1] + line if sg == -1 else line + half
        if len(line) * ds < 1.3 * w:
            continue
        for x, y in line:
            i, j, h = int(x / cell), int(y / cell), max(1, int(0.50 * w / cell))
            used[max(0, i - h):i + h + 1, max(0, j - h):j + h + 1] = True
        Q = np.array(line)
        T = np.gradient(Q, axis=0) if len(Q) > 2 else np.repeat(Q[1:] - Q[:1], 2, 0)
        T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
        N = np.stack([-T[:, 1], T[:, 0]], 1) * w * 0.44
        L = (len(Q) - 1) * ds
        u = w * 0.115
        turn = ch([True, False])
        col = C[0] if one else ch(inks)
        n = int(L / u)
        if n < 4:
            continue
        cyc = max(1, round(L / (w * v(4.5, 9))))                              # thick to thin, over and over
        go = t * ch([-1, 1]) if anim.t() is not None else 0.0
        x = np.arange(n) * u + u * 0.5
        f = np.mod(x / L * cyc + go + 0.0, 1.0)
        f = f if turn else 1 - f
        # after the thinnest the thickest: an edge; a very short run in between keeps it from blinking
        thick = np.where(f < 0.94, 0.10 + 0.95 * (f / 0.94) ** 1.2, 0.10 + 0.95 * (1 - f) / 0.06) * u * 0.5
        s = np.arange(len(Q)) * ds
        P = by.setdefault(col, [])
        p = np.stack([np.interp(x, s, Q[:, 0]), np.interp(x, s, Q[:, 1])], 1)
        e = np.stack([np.interp(x, s, N[:, 0]), np.interp(x, s, N[:, 1])], 1)
        d = np.stack([np.interp(x, s, T[:, 0]), np.interp(x, s, T[:, 1])], 1) * thick[:, None]
        G = np.round(np.stack([p + e - d, p + e + d, p - e + d, p - e - d], 1) * SC).astype(np.int64).tolist()
        P += [[tuple(q) for q in r] for r in G]
    for c, P in by.items():
        P = [q if (q[1][0] - q[0][0]) * (q[2][1] - q[1][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[1][0]) > 0 else q[::-1] for q in P]
        for i in range(0, len(P), 2500):
            doc.add("Strokes", Shape(_to_path(P[i:i + 2500]), fill=c))
    what = {"wind": "Wind", "whirl": "Whirlpool", "waves": "Waves"}[kind]
    inf = _out("comb_strokes", f"{nm} Comb Strokes", f"Flowing Strokes Of Fine Lines Fading From Thick To Thin, {what} Flow Field, {nm}, Abstract Generative Line Art Background", [f"Flow Field Line Art, {nm}", f"{what} In Comb Lines", "Hatched Strokes Pattern"], "Strokes that follow a hidden stream, made of fine teeth.",
               ["flow field", "generative", "lines", "hatching", "strokes", "wind", "movement", "op art", "engraving", "texture", nm.split()[0].lower()], C, bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"pattern_snake": "Coiled snakes made of patterns", "comb_strokes": "Flowing strokes made of fine lines"}
GENERATORS = {"pattern_snake": pattern_snake, "comb_strokes": comb_strokes}
