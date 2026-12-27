"""Samples of new genres, after the later references and what sells well (own designs):
  bent_letters - block letters pulled out into long bent coloured bars
  holo_blobs   - see-through shapes with soft holographic colours
  vinyl_pile   - a pile of records seen from above
  tv_wall      - old televisions, blank for your own text or with something odd on the screen
  drip_set     - a sheet of dripping shapes in one colour"""
import math

import pyclipper as pc

from . import wordbank as _wb
from .core import luminance, mix
from .geoart import AND, SUB, _clip, _grad, _out, _rot
from .geoart11 import _steps
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart17 import ALL
from .geoart20 import _drips, _merge, _star
from .geoart21 import _start
from .geoart22 import _pie
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC

# ---------------------------------------------------------------- letters on long bent bars
BENT = [("#FFFFFF", "#0B0B0B", ["#EE2230", "#F7E600", "#6FC4EA", "#F59AC0", "#7350A8", "#13B0B8"]), ("#FFF0D8", "#1A1030", ["#FF5A36", "#FFC21F", "#2E6BFF", "#FF8AC0", "#12B886"]), ("#1B1464", "#0A0830", ["#FF4F8B", "#FFD23F", "#3DDCE8", "#FF8A3D", "#B79CFF"]), ("#FFD21F", "#141414", ["#FF3B30", "#FFFFFF", "#0FA3B1", "#FF8AC8", "#5A3FD0"]), ("#C9F0E4", "#12242A", ["#FF6B5A", "#FFD166", "#118AB2", "#F78FB3", "#7A5CD0"])]
WORDS = ["WOW", "JAM", "FUN", "ZAP", "YES", "HEY", "LOUD", "GLOW", "BOLD", "WILD", "JUMP", "MOVE"]
WORDS = _wb.plus(WORDS, _wb.fit(_wb.SHORT, 4, 3))


def _fine(q, n=5):
    """A stroke with its round parts divided further; corners and straight parts stay."""
    if len(q) < 3:
        return q
    d = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(q, q[1:])]
    turn = lambda i: abs((math.atan2(d[i][1], d[i][0]) - math.atan2(d[i - 1][1], d[i - 1][0]) + math.pi) % TAU - math.pi)
    loop = math.dist(q[0], q[-1]) < 1e-6
    out = [q[0]]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        L = math.hypot(*d[i])

        def way(j):
            if (0 < j < len(q) - 1 or loop) and turn(j % (len(q) - 1)) < 0.6:
                e, f = d[(j - 1) % len(d)], d[j % len(d)]
                l0, l1 = math.hypot(*e) or 1, math.hypot(*f) or 1
                v = (e[0] / l0 + f[0] / l1, e[1] / l0 + f[1] / l1)
                h = math.hypot(*v) or 1
                return v[0] / h * L, v[1] / h * L
            return d[i]
        t0, t1 = way(i), way(i + 1)
        if L < 1e-9 or (abs(t0[0] - d[i][0]) + abs(t0[1] - d[i][1]) + abs(t1[0] - d[i][0]) + abs(t1[1] - d[i][1]) < 1e-6):
            out.append(b)
            continue
        for z in range(1, n + 1):
            t = z / n
            h0, h1, h2, h3 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t
            out.append((h0 * a[0] + h1 * t0[0] + h2 * b[0] + h3 * t1[0], h0 * a[1] + h1 * t0[1] + h2 * b[1] + h3 * t1[1]))
    return out


def bent_letters(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, BENT)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    word = rng.choice(WORDS)
    lw = 0.0055
    rows = [word] if X >= Y * 0.95 else [word[:(len(word) + 1) // 2], word[(len(word) + 1) // 2:]]
    way = rng.choice(["hook", "swing", "wave"])
    side, up = rng.choice([1, -1]), rng.choice([1, 1, -1])                    # the bars leave to the left or right, below or above
    fat = 0.27
    glyphs, wide = [], 0
    for q in rows:
        x = 0
        L = []
        for ch in q:
            g = ALL[ch]
            g0 = min(a for z in g for a, _ in z)
            g = [[(a - g0, b) for a, b in z] for z in g]
            gw = max(a for z in g for a, _ in z)
            L.append((g, x))
            x += gw + fat + 0.15
        glyphs.append((L, x - fat - 0.15))
        wide = max(wide, x - 0.15)
    s = min(X * 0.86 / wide, Y * (0.46 if len(rows) == 1 else 0.3) / (1 + fat))
    hy = len(rows) * (1 + fat) * s + (len(rows) - 1) * 0.14 * s
    cy0 = Y / 2 - up * min(0.13 * Y, (Y - hy) * 0.3)                          # leaves room on the side of the bars
    sides, face = [], []
    c = rng.randrange(len(cs))
    for j, (L, w) in enumerate(glyphs):
        for i, (g, gx) in enumerate(L):
            x0, y0 = X / 2 - w * s / 2 + gx * s, cy0 - hy / 2 + fat * s / 2 + j * (1.14 + fat) * s + 0.05 * s * (-1) ** i
            P = _merge([z for q in g for z in (pen(k, [(x0 + a * s, y0 + b * s) for a, b in _fine(q)[:-1]], fat * s, True, False) if len(q) > 3 and math.dist(q[0], q[-1]) < 1e-6 else pen(k, [(x0 + a * s, y0 + b * s) for a, b in _fine(q)], fat * s, False, False))])
            P = [z for z in pc.CleanPolygons(P, 0.3 * SC) if len(z) > 2]
            face += P
            for z in P:
                R = [(u / SC / m, v / SC / m) for u, v in z]
                c += 1
                bend = lambda h: abs((math.atan2(R[(h + 1) % len(R)][1] - R[h][1], R[(h + 1) % len(R)][0] - R[h][0]) - math.atan2(R[h][1] - R[h - 1][1], R[h][0] - R[h - 1][0]) + math.pi) % TAU - math.pi)
                z0 = next((h for h in range(len(R)) if bend(h) > 0.45), 0)     # begins at a corner
                R = R[z0:] + R[:z0]
                for h in range(len(R)):
                    p0, p1, p2 = R[h - 1], R[h], R[(h + 1) % len(R)]
                    b = abs((math.atan2(p2[1] - p1[1], p2[0] - p1[0]) - math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + math.pi) % TAU - math.pi)
                    if b > 0.45:
                        c += 1
                    sides.append((p1, p2, cs[c % len(cs)], c))
    # one path for the whole word, from far away to the letters: (dx, dy, size)
    N, path = 130, []
    far = 1.25 * max(X, Y)
    for q in range(N + 1):
        t = 1 - q / N
        if way == "hook":                                                     # down, then round the corner and off the page
            a = min(t * 3.2, 1) * math.pi / 2
            rr = 0.24 * Y
            u, v = rr * (1 - math.cos(a)), rr * math.sin(a)
            if t > 1 / 3.2:
                u += (t - 1 / 3.2) / (1 - 1 / 3.2) * far
            path.append((side * u, up * v, 1.0))
        elif way == "swing":
            a = t * 2.1
            path.append((side * far * 0.62 * (1 - math.cos(a)), up * 0.36 * Y * math.sin(a), 1.0 + 0.25 * t))
        else:
            path.append((side * t * far, up * 0.2 * Y * math.sin(min(t * 9, 40)) * (1 - 0.35 * t), 1.0))
    at = lambda p, w: (X / 2 + (p[0] - X / 2) * w[2] + w[0], cy0 + (p[1] - cy0) * w[2] + w[1])
    near = lambda q: any(-0.1 < at(p, path[q])[0] < X + 0.1 and -0.1 < at(p, path[q])[1] < Y + 0.1 for p, _e, _c, _k in sides)
    up_ = lambda P: [z if pc.Orientation(z) else z[::-1] for z in P or [] if abs(pc.Area(z)) > 1]
    # from the letters backwards: every piece of a side shows only where nothing nearer covers it
    show, over = {}, _merge(face)
    for q in range(N - 1, -1, -1):
        if not (near(q) or near(q + 1)):
            continue
        w0, w1 = path[q], path[q + 1]
        dx, dy, dz = w1[0] - w0[0], w1[1] - w0[1], w1[2] - w0[2]
        parts = ({}, {})
        for p, e, c, run in sides:
            vx, vy = dx + (p[0] + e[0] - X) / 2 * dz, dy + ((p[1] + e[1]) / 2 - cy0) * dz
            f = (-(e[0] - p[0]) * vy + (e[1] - p[1]) * vx) <= 0
            parts[f].setdefault((run, c), []).extend(up_(k.poly([at(p, w0), at(e, w0), at(e, w1), at(p, w1)])))
        for f in (True, False):
            new = []
            for key, P in parts[f].items():
                P = _merge(P) if P else None
                if P:
                    V = _clip(P, over, SUB)
                    if V:
                        show.setdefault(key, []).extend(V)
                    new += P
            if new:
                over = _merge(over + new)
    over = [z for z in over if abs(pc.Area(z)) > (0.004 * m * SC) ** 2]
    k.put(_off(over, lw * m / 2, pc.JT_ROUND), ink)
    done, used = [], {c: 0 for c in cs}
    size = lambda P: abs(sum(pc.Area(z) for z in P))
    for P in sorted((_off(_off(_merge(P), 0.003 * m), -0.003 * m) for P in show.values()), key=size, reverse=True):       # neighbours never share a colour
        if not P or not _clip(P, k.clip, AND):
            continue
        wide = _off(P, lw * m)
        hit = {}
        for Q, c in done:
            I_ = _clip(wide, Q, AND)
            if I_:
                hit[c] = hit.get(c, 0) + size(I_)
        c = min(cs, key=lambda c: (hit.get(c, 0), used[c]))
        used[c] += size(P)
        done.append((P, c))
        P = _off(P, -lw * m / 2)
        if P:
            k.put(P, c)
    k.put(_off(face, lw * m / 2, pc.JT_ROUND), ink)                           # the letters come last, so that the word can be read
    title = f"Word {word.title()} In Black Block Letters On Long Bent Colorful Bars, Playful 3D Extruded Typography, Outlined Pop Art Lettering"
    return doc, _out("bent_letters", "Bent Bar Lettering", title, ["Bent 3D Lettering", "Extruded Pop Typography", "Playful Bold Letters"], "Black block letters on long coloured bars that all bend the same way and run off the page.", ["typography", "lettering", "3d", "extruded", "bent", "pop art", "colorful", "bold", "playful", word.lower()], cs, bg)


# ---------------------------------------------------------------- see-through colour
HOLO = [("#F6F4FB", [["#FF9AD5", "#B79CFF"], ["#7FE8FF", "#8C9BFF"], ["#FFF08A", "#FF9E7A"], ["#A5FFD6", "#5CCBFF"]]), ("#0D0B26", [["#FF4FD8", "#6A3DF0"], ["#27E8FF", "#2B4DFF"], ["#FFD84D", "#FF5C6C"], ["#5CFFB1", "#1AA7FF"]]), ("#FFF6EC", [["#FF7A5C", "#FFC15C"], ["#FF7FC4", "#8B6BFF"], ["#58D6FF", "#5C7CFF"], ["#C6FF8A", "#33C9A5"]]), ("#E9F6FF", [["#5C8BFF", "#9AE3FF"], ["#C88BFF", "#FF9ACB"], ["#7DF0D0", "#6BB8FF"], ["#FFE39A", "#FF9AA8"]])]


def _glass(rng, doc, k, X, Y, m, bg, sets, dark, kind):
    """One see-through shape many times: turned round a middle, or walking over the page. The colour goes by how many lie on each other."""
    what = rng.choice(["petal", "square", "triangle", "capsule", "bean", "arch"])

    def shape(x, y, r, a):
        G = lambda pts: k.poly(_rot([(x + u * r, y + v * r) for u, v in pts], a, x, y))
        if what == "petal":
            return G([(0.52 * math.sin(t), -math.cos(t) * (1 - 0.12 * math.cos(t))) for t in (TAU * i / 120 for i in range(120))])
        if what == "capsule":
            return G([(0.34 * math.cos(t), (-0.66 if t > math.pi else 0.66) + 0.34 * math.sin(t)) for t in (TAU * i / 120 for i in range(120))])
        if what == "bean":
            return G(smooth([(-0.75, -0.6), (-0.1, -0.95), (0.55, -0.6), (0.5, -0.05), (0.75, 0.55), (0.15, 0.95), (-0.5, 0.7), (-0.35, 0.1)], True, 16))
        if what == "arch":
            return G([(0.62 * math.cos(t), -0.2 + 0.75 * math.sin(t)) for t in (math.pi + math.pi * i / 60 for i in range(61))] + [(0.62, 0.8), (-0.62, 0.8)])
        P = G([(-0.72, -0.72), (0.72, -0.72), (0.72, 0.72), (-0.72, 0.72)]) if what == "square" else G([(0, -0.95), (0.9, 0.6), (-0.9, 0.6)])
        return _off(_off(P, -0.2 * r * m), 0.2 * r * m, pc.JT_ROUND)
    B = []
    if kind == "fan":
        n = rng.choice([7, 9, 12, 16])
        r = min(X, Y) * rng.uniform(0.3, 0.36)
        out = rng.uniform(0.35, 0.85) * r
        x, y = X / 2, Y / 2
        if rng.random() < 0.4 and X != Y:                                     # so large that it leaves the page
            r, out = r * 1.7, out * 1.7
            x, y = X * rng.choice([0.3, 0.7]), Y * rng.choice([0.35, 0.65])
        for i in range(n):
            a = TAU * i / n
            B.append(shape(x + out * math.sin(a), y - out * math.cos(a), r, a + 0.35))
    else:
        n = rng.choice([10, 13, 16])
        turn, r = rng.uniform(1.0, 3.2) * rng.choice([1, -1]), min(X, Y) * rng.uniform(0.4, 0.52)
        wav, ph = rng.uniform(0.12, 0.24), rng.uniform(0, 6)
        for i in range(n):
            t = i / (n - 1)
            q = X * (-0.05 + 1.1 * t) if X >= Y else X * (0.5 + 1.1 * wav * math.sin(ph + 4 * t))
            v = Y * (0.5 + wav * math.sin(ph + 4 * t)) if X >= Y else Y * (-0.05 + 1.1 * t)
            B.append(shape(q, v, r * (0.8 + 0.35 * math.sin(math.pi * t)), ph + turn * t))
    deep = 7
    L = [[] for _ in range(deep + 1)]
    for P in B:                                                               # L[j]: where at least j + 1 of them lie on each other
        for j in range(deep - 1, -1, -1):
            if L[j]:
                Q = _clip(L[j], P, AND)
                if Q:
                    L[j + 1] = _merge(L[j + 1] + Q) if L[j + 1] else Q
        L[0] = _merge(L[0] + P) if L[0] else list(P)
    lay = doc.layers[-1][0]
    hues = [c for q in sets for c in q]
    z0 = rng.randrange(len(hues))
    k.put(k.clip, bg)
    for z in range(9, 0, -1):
        k.put(_off(L[0], 0.007 * z * m, pc.JT_ROUND), mix(bg, hues[z0], 0.15 * (1 - z / 10)))
    a = rng.uniform(0, TAU)
    for j, P in enumerate(L):
        P = _clip(P, k.clip, AND) if P else None
        if not P:
            break
        q = (0.72 if dark else 0.55) + 0.4 * min(0.65, j / 5)
        cols = [mix(bg, hues[(z0 + j + z) % len(hues)], q) for z in (0, 2, 5)]
        if dark:
            cols = [mix(c, WHITE, 0.07 * j) for c in cols]
        xs, ys = [u / SC for r_ in P for u, _ in r_], [v / SC for r_ in P for _, v in r_]
        cx, cy, R = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), max(ys) - min(ys)) / 2
        b = a + j * 0.9
        _grad(doc, lay, P, (cx - R * math.cos(b), cy - R * math.sin(b)), (cx + R * math.cos(b), cy + R * math.sin(b)), _steps(cols, 72))
    for P in B:                                                               # thin bright rims
        k.put(_clip(P, _off(P, -0.0024 * m), SUB), mix(bg, WHITE, 0.88))
    title = "Holographic Translucent Shapes Repeated And Overlapping, Iridescent Gradient Glass Effect, Modern Abstract Background" if not dark else "Glowing Holographic Shapes Repeated On Dark, Neon Iridescent Glass Gradients, Modern Abstract Background"
    return doc, _out("holo_blobs", "Holographic Glass", title, ["Holographic Glass Shapes", "Iridescent Overlapping Forms", "Translucent Modern Abstract"], "One see-through shape is repeated many times; where the copies overlap the colours change.", ["holographic", "iridescent", "glass", "translucent", "gradient", "overlap", "glow", "y2k", "repeat", "geometric"], hues, bg)


def holo_blobs(rng, W, H, pal=None):
    bg, sets = _colors(rng, HOLO)
    dark = luminance(bg) < 0.3
    doc, k, X, Y, m = _start(W, H, bg, bg)
    kind = rng.choice(["fan", "fan", "train", "train", "blobs"])
    if kind != "blobs":
        return _glass(rng, doc, k, X, Y, m, bg, sets, dark, kind)
    B = []
    n = rng.choice([4, 5, 6])
    for i in range(n):
            x, y, r = X * (0.12 + 0.76 * i / (n - 1)), Y * (0.5 + rng.uniform(0.1, 0.24) * (-1) ** i), rng.uniform(0.3, 0.44) * max(1, X / 1.5)
            p, z = rng.uniform(0, 6), rng.choice([2, 3])
            B.append((k.poly(smooth([(x + r * (1 + 0.2 * math.sin(z * t + p)) * math.cos(t), y + r * (1 + 0.2 * math.cos((5 - z) * t + p)) * math.sin(t)) for t in (TAU * i_ / 14 for i_ in range(14))], True, 14)), rng.uniform(0, TAU)))
    ramps = []
    for i, (P, a) in enumerate(B):
        c = sets[i % len(sets)]
        ramps.append((c[0], mix(c[0], sets[(i + 1) % len(sets)][1], 0.5), c[1]))

    def fill(P, cols, a):
        if not P:
            return
        xs, ys = [u / SC for r in P for u, _ in r], [v / SC for r in P for _, v in r]
        cx, cy, L = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), max(ys) - min(ys)) / 2
        _grad(doc, k.layer if isinstance(getattr(k, "layer", None), str) else doc.layers[-1][0], _clip(P, k.clip, AND), (cx - L * math.cos(a), cy - L * math.sin(a)), (cx + L * math.cos(a), cy + L * math.sin(a)), _steps(list(cols), 64))
    glass = lambda c: mix(c, bg, 0.18 if not dark else 0.12)
    for (P, a), c in zip(B, ramps):
        for z in range(10, 0, -1):                                            # a soft glow round each one
            k.put(_off(P, 0.006 * z * m, pc.JT_ROUND), mix(bg, c[1], 0.16 * (1 - z / 11)))
    for (P, a), c in zip(B, ramps):
        fill(P, [glass(q) for q in c], a)

    def meet(a, b):
        """Light through two sheets: brighter on dark ground, deeper on light."""
        A = [int(a[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        C = [int(b[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [max(p, q) * 0.8 + min(p, q) * 0.28 for p, q in zip(A, C)] if dark else [p * q * 0.92 + 0.06 for p, q in zip(A, C)]
        return "#%02X%02X%02X" % tuple(round(255 * min(1, max(0, q))) for q in v)
    pairs = []
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            I_ = _clip(B[i][0], B[j][0], AND)
            if I_:
                cc = [meet(p, q) for p, q in zip(ramps[i], ramps[j][::-1])]
                fill(I_, cc, B[i][1] + 0.9)
                pairs.append((I_, cc, j, B[i][1]))
    for I_, cc, j, a in pairs:
        for q in range(j + 1, len(B)):
            T = _clip(I_, B[q][0], AND)
            if T:
                fill(T, [meet(p, w) for p, w in zip(cc, ramps[q])], a + 2)
    for P, a in B:                                                            # bright rims, thicker where the light falls
        rim = _clip(P, _off(P, -0.0035 * m), SUB)
        k.put(rim, mix(WHITE, bg, 0.1 if dark else 0.0))
        S = _clip(_clip(P, [[(int(u + 0.007 * m * SC), int(v + 0.009 * m * SC)) for u, v in r] for r in P], SUB), _off(P, -0.0005 * m), AND)
        if S:
            k.put(S, WHITE)
    title = "Holographic Translucent Shapes Overlapping, Soft Iridescent Gradients, Glass Effect Pastel Blobs, Modern Abstract Background" if not dark else "Glowing Holographic Shapes Overlapping On Dark, Neon Iridescent Gradients, Glass Effect Blobs, Modern Abstract Background"
    return doc, _out("holo_blobs", "Holographic Shapes", title, ["Holographic Glass Shapes", "Iridescent Gradient Blobs", "Translucent Modern Abstract"], "See-through shapes with soft shining gradients overlap and mix their colours.", ["holographic", "iridescent", "glass", "translucent", "gradient", "blobs", "overlap", "glow", "y2k"], [c for q in sets for c in q], bg)


# ---------------------------------------------------------------- records
VINYL = [("#1C1A1E", ["#E8452F", "#F2A22E", "#2E9C94", "#F1E4C8", "#274A7A"]), ("#2A1530", ["#FF5CA8", "#FFC93C", "#3FC9D6", "#FFF3E0", "#8A5CF0"]), ("#14282B", ["#D9622B", "#E9B44C", "#9BC1BC", "#F4F1BB", "#C8553D"]), ("#201A14", ["#C8102E", "#F0B323", "#00817D", "#F7E7CE", "#6B3E26"])]


def vinyl_pile(rng, W, H, pal=None):
    bg, cs = _colors(rng, VINYL)
    doc, k, X, Y, m = _start(W, H, bg, "#0C0B0E")
    black = "#17161A"
    kind = rng.choice(["pile", "sleeves", "sleeves", "rows"])
    R = rng.uniform(0.17, 0.25)
    L = []
    st = R * (1.05 if kind == "pile" else 1.62)
    if kind == "rows":                                                        # a tidy wall: every record half out of its sleeve
        nx = rng.choice([2, 3, 3]) if X > Y else rng.choice([1, 2])
        cw = X / nx
        ny = max(1, round(Y / (cw * 0.7)))
        ch = Y / ny
        R = min(cw / 3.3, ch * 0.42)
        bg = mix(rng.choice(cs), WHITE, 0.12)
        k.put(k.clip, bg)
        L = [((i + 0.5) * cw - 0.5 * R, (j + 0.5) * ch, R, True, 0.0) for j in range(ny) for i in range(nx)]
    else:
        for j in range(-1, int(Y / st) + 3):
            for i in range(-1, int(X / st) + 3):
                L.append(((i + 0.5 * (j % 2)) * st + rng.uniform(-0.22, 0.22) * st, j * st * 0.92 + rng.uniform(-0.22, 0.22) * st, R * rng.uniform(0.86, 1.1), kind == "sleeves" and rng.random() < 0.75, rng.uniform(-0.6, 0.6) + rng.choice([0, 0, math.pi / 2, math.pi])))
        rng.shuffle(L)

    def sleeve(x, y, r, a, c):
        """A cardboard cover with a picture of plain shapes."""
        q = r * 1.06
        G = lambda pts: k.poly(_rot([(x + u * q, y + v * q) for u, v in pts], a, x, y))
        E = lambda u, v, e, e2=None: G([(u + e * math.cos(t), v + (e2 or e) * math.sin(t)) for t in (TAU * i / 72 for i in range(72))])
        S = G([(-1, -1), (1, -1), (1, 1), (-1, 1)])
        for z in range(5, 0, -1):
            k.put(_off(S, 0.0034 * z * m, pc.JT_ROUND), mix(bg, "#000000", 0.1 + 0.07 * (5 - z)))
        put = lambda P, c_: (lambda Q: Q and k.put(Q, c_))(_clip(P, S, AND))
        o = [z for z in cs if z != c]
        rng.shuffle(o)
        k.put(S, c)
        t = rng.choice([z for z in ("sun", "arcs", "rays", "waves", "check", "eye", "rings", "drops", "bars", "flower") if z not in old[-3:]])
        old.append(t)
        if t == "sun":
            put(E(0, 0.1, 0.62), o[0])
            for i in range(7):
                put(G(_rect(-1, 0.1 + i * 0.1, 1, 0.13 + i * 0.112)), c)
        elif t == "arcs":
            for i, e in enumerate((1.75, 1.4, 1.05, 0.7, 0.35)):
                put(E(-1, 1, e), o[i % 3] if i % 2 == 0 or i == 3 else c)
        elif t == "rays":
            for i in range(12):
                put(G([(0, 0.35), (2 * math.cos(TAU * i / 12), 0.35 + 2 * math.sin(TAU * i / 12)), (2 * math.cos(TAU * (i + 0.5) / 12), 0.35 + 2 * math.sin(TAU * (i + 0.5) / 12))]), o[0])
            put(E(0, 0.35, 0.34), o[1])
        elif t == "waves":
            for i in range(5):
                put(G([(-1.1, 1.1)] + [(-1 + z / 20, -0.55 + 0.33 * i + 0.13 * math.sin(z * 0.24 + i)) for z in range(41)] + [(1.1, 1.1)]), (o + [c])[i % (len(o) + 1)])
        elif t == "check":
            for i in range(6):
                for j in range(6):
                    if (i + j) % 2:
                        put(G(_rect(-1 + i / 3, -1 + j / 3, -1 + (i + 1) / 3, -1 + (j + 1) / 3)), o[0])
            put(E(0, 0, 0.5), o[1])
        elif t == "eye":
            put(G([(-0.85 + 1.7 * z / 40, -0.55 * math.sin(math.pi * z / 40)) for z in range(41)] + [(0.85 - 1.7 * z / 40, 0.55 * math.sin(math.pi * z / 40)) for z in range(41)]), "#F8F1E2")
            put(E(0, 0, 0.42), o[0])
            put(E(0, 0, 0.21), "#17161A")
            put(E(-0.13, -0.15, 0.08), "#F8F1E2")
        elif t == "rings":
            for i in range(8, 0, -1):
                put(E(0.3, -0.3, 0.2 * i), o[0] if i % 2 else c)
        elif t == "drops":
            for i in range(5):
                put(G(_rect(-0.9 + 0.37 * i, -1.1, -0.62 + 0.37 * i, (0.35, -0.2, 0.6, 0.0, 0.3)[i])) + E(-0.76 + 0.37 * i, (0.35, -0.2, 0.6, 0.0, 0.3)[i], 0.14), o[i % 3])
        elif t == "bars":
            for i in range(5):
                put(G([(-1.2, 0.5 - 0.3 * i), (1.2, -0.7 - 0.3 * i + 0.6), (1.2, -0.7 - 0.3 * i + 0.8), (-1.2, 0.7 - 0.3 * i)]), o[i % 4])
        else:
            for i in range(8):
                b = TAU * i / 8
                put(E(0.45 * math.cos(b), 0.45 * math.sin(b), 0.25), o[0])
            put(E(0, 0, 0.32), o[1])
        k.put(_clip(S, _off(S, -0.012 * r * m), SUB), mix(c, WHITE, 0.45))
        put(G(_rect(0.965, -1, 1, 1)), mix(c, "#000000", 0.35))               # the open side
    old = []
    last = None
    for x, y, r, cover, tilt in L:
        x0, y0 = x, y
        if cover:                                                             # the record looks out of its sleeve
            x, y = x + 0.98 * r * math.cos(tilt), y + 0.98 * r * math.sin(tilt)
        colour = rng.random() < 0.3
        lab = rng.choice([c for c in cs if c != last])
        last = lab
        base = rng.choice([c for c in cs if c != lab]) if colour else black
        for z in range(5, 0, -1):
            k.put(k.ell(x + 0.006 * z * 0.5, y + 0.009 * z * 0.6, r + 0.0035 * z), mix(bg, "#000000", 0.12 + 0.1 * (5 - z)))
        D = k.ell(x, y, r)
        k.put(D, mix(base, "#000000", 0.25))
        k.put(k.ell(x, y, r * 0.985), base)
        lt, dk = mix(base, WHITE, 0.13 if not colour else 0.22), mix(base, "#000000", 0.4 if not colour else 0.2)
        q, n = 0.94, rng.choice([3, 4, 5])
        G = [q - (q - 0.42) * i / 15 for i in range(16)]
        for i, g in enumerate(G):                                             # grooves, with wider gaps between the songs
            if i and i % (16 // n) == 0:
                k.put(_clip(k.ell(x, y, r * (g + 0.02)), k.ell(x, y, r * (g - 0.012)), SUB), dk)
            else:
                k.put(_clip(k.ell(x, y, r * (g + 0.0035)), k.ell(x, y, r * (g - 0.0035)), SUB), lt)
        a = rng.uniform(0, TAU)
        ring = _clip(k.ell(x, y, r * 0.95), k.ell(x, y, r * 0.42), SUB)
        for f in (0, math.pi):                                                # light on the grooves, in steps
            for z in range(7):
                w = 0.42 * (1 - z / 7.5)
                T = _clip(k.poly([(x, y)] + [(x + r * 1.1 * math.cos(a + f + w * (2 * i / 12 - 1)), y + r * 1.1 * math.sin(a + f + w * (2 * i / 12 - 1))) for i in range(13)]), ring, AND)
                if T:
                    k.put(T, mix(base, WHITE, 0.045 * (z + 1)))
        for i, g in enumerate(G):
            if not (i and i % (16 // n) == 0):
                k.put(_clip(k.ell(x, y, r * (g + 0.0028)), k.ell(x, y, r * (g - 0.0028)), SUB), dk)
        k.put(k.ell(x, y, r * 0.36), lab)
        o = rng.choice([c for c in cs if c != lab])
        C_ = k.ell(x, y, r * 0.36)
        t = rng.choice(["half", "rings", "stripes", "sun", "plain"])
        w = rng.uniform(0, TAU)
        if t == "half":
            k.put(_clip(C_, k.poly(_rot(_rect(x - r, y, x + r, y + r), w, x, y)), AND), o)
        elif t == "rings":
            k.put(_clip(k.ell(x, y, r * 0.3), k.ell(x, y, r * 0.24), SUB), o)
            k.put(_clip(k.ell(x, y, r * 0.19), k.ell(x, y, r * 0.15), SUB), o)
        elif t == "stripes":
            for i in range(-3, 4, 2):
                k.put(_clip(C_, k.poly(_rot(_rect(x - r, y + i * r * 0.07, x + r, y + (i + 1) * r * 0.07), w, x, y)), AND), o)
        elif t == "sun":
            for i in range(10):
                k.put(_clip(C_, k.poly([(x, y), (x + r * math.cos(TAU * i / 10), y + r * math.sin(TAU * i / 10)), (x + r * math.cos(TAU * (i + 0.5) / 10), y + r * math.sin(TAU * (i + 0.5) / 10))]), AND), o)
            k.put(k.ell(x, y, r * 0.13), lab)
        for z in (-1, 1):                                                     # lines where the title would stand
            for i in range(2):
                e = r * (0.15 - 0.05 * i)
                k.put(pen(k, _rot([(x - e, y + z * r * (0.2 + 0.05 * i)), (x + e, y + z * r * (0.2 + 0.05 * i))], w, x, y), r * 0.012), mix(lab, "#000000", 0.55)) if t in ("plain", "rings") else None
        k.put(k.ell(x, y, r * 0.035), mix(bg, "#000000", 0.4))
        if cover:
            sleeve(x0, y0, r, tilt, rng.choice([c for c in cs if c != lab]))
    title = "Vinyl Records Half Out Of Colorful Sleeves With Abstract Cover Art, Retro Music Collection Background, Vintage LP Albums" if kind != "pile" else "Pile Of Vinyl Records Seen From Above, Retro Music Background With Colorful Labels, Vintage LP Collection, Seventies Disco Pattern"
    return doc, _out("vinyl_pile", "Pile Of Vinyl Records", title, ["Vinyl Record Pile", "Retro Music Background", "Colorful LP Collection"], "Black and coloured records with bright labels lie in a pile, seen from above.", ["vinyl", "records", "music", "retro", "vintage", "lp", "disco", "dj", "turntable", "collection", "seventies"], cs, bg)


# ---------------------------------------------------------------- televisions
#        wall, its second tone, line, cabinets
TELE = [("#4EB8B0", "#45ABA3", "#1C1A22", ["#F2962E", "#E9DCC0", "#C8452F", "#F4C542"]), ("#F5D9A8", "#EFCF97", "#2B1A14", ["#D9502E", "#2F7F86", "#8A4B2A", "#F0B63A"]), ("#F49AB4", "#EF8BA8", "#2A1024", ["#5C3FBF", "#FFD24D", "#2FA6B0", "#FFF2E0"]), ("#24304F", "#2B395C", "#0B0F1E", ["#F0B63A", "#E8584A", "#4FB6B0", "#EFE3CE"]), ("#E9E4D6", "#E0DAC9", "#22201C", ["#3E7C6B", "#D97B3A", "#C23B3B", "#46607F"])]


def tv_wall(rng, W, H, pal=None):
    wall, wall2, ink, cs = _colors(rng, TELE)
    doc, k, X, Y, m = _start(W, H, wall, ink)
    kind = rng.choice(["one", "one", "wall", "wall"])
    lw = 0.007

    def put(P, c, w=lw):
        if P:
            k.put(_off(P, w * m / 2, pc.JT_ROUND), ink)
            Q = _off(P, -w * m / 2)
            if Q:
                k.put(Q, c)
    box = lambda x0, y0, x1, y1, r: k.box(x0, y0, x1, y1, r)

    def bulge(x0, y0, x1, y1, e):
        """The glass: straight sides that swell a little."""
        P = []
        for (a, b), (c, d), (nx, ny) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
            P += [(a + (c - a) * i / 24 + nx * e * math.sin(math.pi * i / 24), b + (d - b) * i / 24 + ny * e * math.sin(math.pi * i / 24)) for i in range(24)]
        r = (x1 - x0) * 0.07
        return _off(_off(k.poly(P), -r * m), r * m, pc.JT_ROUND)

    def picture(S, x0, y0, x1, y1, q):
        w, h, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
        put_in = lambda P, c: (lambda Q: Q and k.put(Q, c))(_clip(P, S, AND)) if P else None
        if q == "blank":
            k.put(S, "#F7F6F0")
            for z in range(8):
                put_in(_clip(S, _off(S, -0.012 * (z + 1) * w * m), SUB), mix("#F7F6F0", "#B9B6A8", 0.38 * (1 - z / 8)))
        elif q == "bars":
            for i, c in enumerate(("#EFEFEF", "#F2D22E", "#35C4D6", "#3FBF5A", "#D94FC0", "#E2402F", "#2F4FD0")):
                put_in(k.poly(_rect(x0 - 0.05 + (w + 0.1) * i / 7, y0 - 0.1, x0 - 0.05 + (w + 0.1) * (i + 1) / 7 + 0.002, y1 + 0.1)), c)
        elif q == "snow":
            k.put(S, "#C9CBD0")
            p = w / 44
            R = {}
            for j in range(int((h + 0.1) / p)):
                for i in range(int((w + 0.1) / p)):
                    c = rng.choice(["#1A1B20", "#6C6F78", None, None, "#F4F5F7"])
                    if c:
                        R.setdefault(c, []).extend(k.poly(_rect(x0 - 0.05 + i * p, y0 - 0.05 + j * p, x0 - 0.05 + (i + 1) * p, y0 - 0.05 + (j + 1) * p)))
            for c, P in R.items():
                put_in(_merge(P), c)
        elif q == "eyes":
            k.put(S, rng.choice(["#FFE14D", "#6FD6E8", "#FF9BC4", "#A6E06B"]))
            a = rng.choice([0.3, 1.0, 2.2, 2.8])
            for z in (-1, 1):
                _pie(k, put, cx + z * h * 0.23, cy - h * 0.08, h * 0.3, a, ink)
            k.put(pen(k, [(cx - h * 0.16 + h * 0.32 * i / 16, cy + h * 0.32 + h * 0.07 * math.sin(math.pi * i / 16)) for i in range(17)], h * 0.03), ink)
        elif q == "sun":
            for i, c in enumerate(("#3A1C71", "#7A2F8F", "#D9487D", "#FF7A5C", "#FFB85C")):
                put_in(k.poly(_rect(x0 - 0.1, y0 - 0.1 + (h + 0.2) * i / 5, x1 + 0.1, y1 + 0.1)), c)
            put_in(k.ell(cx, cy + h * 0.12, h * 0.28), "#FFE36B")
            put_in(k.poly([(x0 - 0.1, cy + h * 0.3)] + [(x0 - 0.1 + (w + 0.2) * i / 40, cy + h * 0.24 - h * 0.1 * math.sin(i * 0.33)) for i in range(41)] + [(x1 + 0.1, y1 + 0.2), (x0 - 0.1, y1 + 0.2)]), "#1E1440")
        elif q == "rings":
            cc = ["#FF5C4D", "#FFC93C", "#2FA6A0", "#FFF3E0"]
            k.put(S, cc[0])
            for i in range(9, 0, -1):
                put_in(k.ell(cx, cy, h * 0.085 * i), cc[i % 4])
        elif q == "planet":
            k.put(S, "#17163A")
            for _ in range(26):
                put_in(k.ell(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.choice([0.004, 0.007]) * w), "#FFF6D8")
            R1 = [(cx + h * 0.52 * math.cos(t), cy + h * 0.13 * math.sin(t)) for t in (TAU * i / 72 for i in range(72))]
            ring = _clip(k.poly(_rot(R1, -0.35, cx, cy)), k.poly(_rot([(cx + (u - cx) * 0.8, cy + (v - cy) * 0.62) for u, v in R1], -0.35, cx, cy)), SUB)
            put_in(ring, "#FFC93C")
            B = k.ell(cx, cy, h * 0.29)
            put_in(B, "#FF7A5C")
            for v in (-0.14, 0.02, 0.16):
                put_in(_clip(B, k.poly(_rot(_rect(cx - h, cy + v * h, cx + h, cy + (v + 0.06) * h), -0.35, cx, cy)), AND), "#D9487D")
            put_in(_clip(ring, k.poly(_rot(_rect(cx - h, cy, cx + h, cy + h), -0.35, cx, cy)), AND), "#FFC93C")
        elif q == "heart":
            k.put(S, "#FF9BC4")
            for z, c in ((0.03, "#FF5C8A"), (0.022, "#FFE3EC"), (0.0145, "#E8264F")):
                put_in(k.poly([(cx + z * h * 16 * math.sin(t) ** 3, cy - h * 0.02 - z * h * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 80 for i in range(80))]), c)
        elif q == "game":                                                     # two bats and a ball
            k.put(S, "#0E2A1E")
            c = "#B6F5C0"
            for i in range(10):
                put_in(k.poly(_rect(cx - 0.008 * w, y0 + h * (0.02 + i * 0.1), cx + 0.008 * w, y0 + h * (0.07 + i * 0.1))), c)
            u, v = rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2)
            put_in(k.poly(_rect(x0 + 0.08 * w, cy + (u - 0.12) * h, x0 + 0.11 * w, cy + (u + 0.12) * h)), c)
            put_in(k.poly(_rect(x1 - 0.11 * w, cy + (v - 0.12) * h, x1 - 0.08 * w, cy + (v + 0.12) * h)), c)
            put_in(k.poly(_rect(cx + u * w - 0.018 * w, cy + v * h - 0.018 * w, cx + u * w + 0.018 * w, cy + v * h + 0.018 * w)), c)
        elif q == "smile":
            k.put(S, "#7A4FE0")
            for i in range(12):
                put_in(k.poly([(cx, cy), (cx + w * math.cos(TAU * i / 12), cy + w * math.sin(TAU * i / 12)), (cx + w * math.cos(TAU * (i + 0.5) / 12), cy + w * math.sin(TAU * (i + 0.5) / 12))]), "#9671F0")
            put(k.ell(cx, cy, h * 0.34), "#FFD93B")
            for z in (-1, 1):
                k.put(k.ell(cx + z * h * 0.11, cy - h * 0.08, h * 0.035, h * 0.07), ink)
            k.put(pen(k, [(cx + h * 0.2 * math.cos(t), cy + h * 0.03 + h * 0.17 * math.sin(t)) for t in (0.2 + (math.pi - 0.4) * i / 24 for i in range(25))], h * 0.032), ink)
        elif q == "palm":
            for i, c in enumerate(("#FF6F91", "#FF9671", "#FFC75F", "#F9F871")):
                put_in(k.poly(_rect(x0 - 0.1, y0 - 0.1 + (h + 0.2) * i / 4, x1 + 0.1, y1 + 0.1)), c)
            put_in(k.poly(_rect(x0 - 0.1, cy + 0.26 * h, x1 + 0.1, y1 + 0.1)), "#1F8FA8")
            put_in(k.ell(cx - 0.02 * w, y1 + 0.05 * h, w * 0.36, h * 0.17), "#F2D29B")
            put_in(pen(k, [(cx - 0.02 * w + 0.1 * w * (i / 12) ** 2, y1 - h * 0.08 - 0.52 * h * i / 12) for i in range(13)], 0.035 * w), "#5A3524")
            u, v = cx + 0.08 * w, y1 - 0.6 * h
            for a in (-2.9, -2.35, -1.6, -0.8, -0.25, 0.2, 3.0):
                e = (u + 0.27 * w * math.cos(a), v + 0.2 * w * math.sin(a) + 0.05 * w)
                f = ((u + e[0]) / 2, min(v, e[1]) - 0.05 * w)
                put_in(k.poly(smooth([(u, v), f, e, ((u + e[0]) / 2, min(v, e[1]) - 0.005 * w)], True, 8)), "#1C5B45")
        elif q == "waves":
            k.put(S, "#F4E3C1")
            for i, c in enumerate(("#E8584A", "#F2962E", "#F4C542", "#2FA6A0", "#274A7A")):
                put_in(pen(k, [(x0 - 0.05 + (w + 0.1) * t / 40, cy + (i - 2) * h * 0.13 + h * 0.13 * math.sin(t * 0.3)) for t in range(41)], h * 0.132, False, False), c)
        else:                                                                 # a test picture of our own
            k.put(S, "#2B2E3B")
            for i in range(-8, 9):
                put_in(pen(k, [(cx + i * h * 0.13, y0 - 0.1), (cx + i * h * 0.13, y1 + 0.1)], 0.003) + pen(k, [(x0 - 0.1, cy + i * h * 0.13), (x1 + 0.1, cy + i * h * 0.13)], 0.003), "#C9CDD8")
            C_ = _clip(k.ell(cx, cy, h * 0.42), S, AND)
            k.put(C_, "#8A8FA0")
            for i, c in enumerate(("#F2D22E", "#35C4D6", "#3FBF5A", "#D94FC0", "#E2402F", "#2F4FD0")):
                k.put(_clip(C_, k.poly(_rect(cx - h * 0.42 + h * 0.14 * i, cy - h * 0.1, cx - h * 0.42 + h * 0.14 * (i + 1) + 0.001, cy + h * 0.12)), AND), c)
            k.put(_clip(C_, k.poly(_rect(cx - h, cy + h * 0.12, cx + h, cy + h * 0.2)), AND), "#15161C")
        g = _clip(_off(S, -0.03 * w * m), k.poly([(x0 + w * 0.05, y0 + h * 0.42), (x0 + w * 0.05, y0 + h * 0.05), (x0 + w * 0.36, y0 + h * 0.05)]), AND)
        if g and q != "blank":
            k.put(g, WHITE) if False else k.put(_clip(g, _off(k.poly([(x0 + w * 0.05, y0 + h * 0.3), (x0 + w * 0.05, y0 + h * 0.05), (x0 + w * 0.26, y0 + h * 0.05)]), 0.0), SUB), WHITE)

    def tv(x0, y0, x1, y1, c, q, legs, horns):
        w, h = x1 - x0, y1 - y0
        side = rng.random() < 0.7
        if horns:
            hx = (x0 + x1) / 2
            for a, L in ((-0.72, 0.48), (0.62, 0.55)):
                E = (hx + L * h * math.sin(a), y0 - L * h * math.cos(a))
                k.put(pen(k, [(hx, y0), E], 0.016 * w + lw * 0.8), ink)
                k.put(pen(k, [(hx, y0), E], 0.016 * w - lw * 0.2), "#C9CDD3")
                put(k.ell(*E, 0.022 * w), "#EDEFF2")
            put(k.poly([(hx + 0.13 * w * math.cos(t), y0 + 0.01 + 0.09 * w * math.sin(t)) for t in (math.pi + math.pi * i / 24 for i in range(25))]), mix(c, ink, 0.4))
        if legs:
            for z in (-1, 1):
                u = (x0 + x1) / 2 + z * w * 0.34
                put(k.poly([(u - 0.03 * w, y1 - 0.01), (u + 0.03 * w, y1 - 0.01), (u + z * 0.07 * w + 0.014 * w, y1 + 0.2 * h), (u + z * 0.07 * w - 0.014 * w, y1 + 0.2 * h)]), "#7A4A2B")
        B = box(x0, y0, x1, y1, 0.07 * w)
        put(B, c)
        k.put(_clip(_off(B, -lw * m), k.poly(_rect(x0, y1 - 0.06 * h, x1, y1)), AND), mix(c, ink, 0.25))
        k.put(_clip(_off(B, -lw * m), k.poly(_rect(x0, y0, x1, y0 + 0.045 * h)), AND), mix(c, WHITE, 0.4))
        sx1 = x1 - (0.24 * w if side else 0.07 * w)
        sy1 = y1 - (0.1 * h if side else 0.24 * h)
        F = box(x0 + 0.05 * w, y0 + 0.08 * h, sx1, sy1, 0.06 * w)
        put(F, mix(ink, c, 0.18))
        S = bulge(x0 + 0.095 * w, y0 + 0.145 * h, sx1 - 0.045 * w, sy1 - 0.065 * h, 0.012 * w)
        k.put(_off(S, lw * m * 0.6, pc.JT_ROUND), ink)
        picture(S, x0 + 0.095 * w, y0 + 0.145 * h, sx1 - 0.045 * w, sy1 - 0.065 * h, q)
        knob = lambda u, v, r: (put(k.ell(u, v, r), "#E9DFCB"), put(k.ell(u, v, r * 0.62), mix(c, ink, 0.45)), k.put(pen(k, [(u, v), (u + r * 0.45 * math.cos(a_), v + r * 0.45 * math.sin(a_))], r * 0.18), "#F6EEDC")) if (a_ := rng.uniform(0, TAU)) is not None else None
        if side:
            u = (sx1 + x1) / 2 + 0.005 * w
            knob(u, y0 + 0.2 * h, 0.05 * w)
            knob(u, y0 + 0.39 * h, 0.05 * w)
            for i in range(6):
                k.put(pen(k, [(u - 0.055 * w, y0 + (0.55 + 0.055 * i) * h), (u + 0.055 * w, y0 + (0.55 + 0.055 * i) * h)], 0.013 * h), mix(c, ink, 0.6))
        else:
            v = (sy1 + y1) / 2 - 0.01 * h
            knob(x1 - 0.12 * w, v, 0.036 * w)
            knob(x1 - 0.22 * w, v, 0.036 * w)
            for i in range(9):
                k.put(pen(k, [(x0 + (0.1 + 0.04 * i) * w, v - 0.05 * h), (x0 + (0.1 + 0.04 * i) * w, v + 0.05 * h)], 0.012 * w), mix(c, ink, 0.6))
    shows = ["bars", "snow", "eyes", "sun", "rings", "test", "planet", "heart", "game", "smile", "palm", "waves"]
    if kind == "one":
        p = rng.choice(["stripes", "dots", "arcs", "plain"])
        if p == "stripes":
            for i in range(int(X / 0.09) + 1):
                k.put(k.poly(_rect(i * 0.09, 0, i * 0.09 + 0.045, Y)), wall2)
        elif p == "dots":
            for j in range(int(Y / 0.08) + 2):
                for i in range(int(X / 0.08) + 2):
                    k.put(k.ell((i + 0.5 * (j % 2)) * 0.08, j * 0.08, 0.014), wall2)
        elif p == "arcs":
            for j in range(int(Y / 0.1) + 3, -1, -1):
                for i in range(int(X / 0.2) + 2):
                    for r, c in ((0.1, wall2), (0.075, wall), (0.05, wall2), (0.025, wall)):
                        k.put(_clip(k.ell((i + 0.5 * (j % 2)) * 0.2, (int(Y / 0.1) + 2 - j) * 0.1, r), k.clip, AND), c)
        fl = Y * 0.8
        w = min(X * 0.62, (fl - 0.05) / 1.5 / 0.68)                          # with room for the whole antenna
        h = w * 0.68
        k.put(k.poly(_rect(0, fl, X, Y)), "#8A5230" if luminance(wall) > 0.2 else "#5A3524")
        k.put(k.poly(_rect(0, fl, X, fl + 0.012)), ink)
        for i in range(1, 5):
            k.put(k.poly(_rect(0, fl + (Y - fl) * i / 5, X, fl + (Y - fl) * i / 5 + 0.004)), "#5E3520" if luminance(wall) > 0.2 else "#3E2318")
        y1 = fl + 0.03 - 0.2 * h * 0.6
        x0 = X / 2 - w / 2 + (rng.choice([-1, 0, 1]) * 0.12 * (X - w) if X > Y else 0)
        rug = rng.choice([c for c in cs])
        k.put(k.ell(x0 + w / 2, (fl + Y) / 2 + 0.01, w * 0.78, (Y - fl) * 0.4), ink)
        for e, c in ((0.985, rug), (0.82, mix(rug, WHITE, 0.45)), (0.66, rug), (0.5, mix(rug, ink, 0.3))):
            k.put(k.ell(x0 + w / 2, (fl + Y) / 2 + 0.01, w * 0.78 * e, (Y - fl) * 0.4 * e), c)
        k.put(k.ell(x0 + w / 2, fl + 0.05, w * 0.45, 0.018), mix(rug, ink, 0.55))
        things = ["lamp", "plant", "speaker", "stack"]
        rng.shuffle(things)
        for z in (-1, 1):                                                     # furniture beside it, pictures on the wall above
            gap = (x0 if z < 0 else X - x0 - w)
            if gap < 0.13:
                continue
            u = x0 / 2 if z < 0 else (x0 + w + X) / 2
            q, e = things.pop(), min(gap * 0.42, 0.17)
            if q != "lamp" and gap > 0.2:
                e2 = min(e, 0.13)
                y_ = fl * 0.27
                put(k.poly(_rect(u - e2, y_ - e2 * 1.2, u + e2, y_ + e2 * 1.2)), "#7A4A2B")
                F = k.poly(_rect(u - e2 * 0.8, y_ - e2, u + e2 * 0.8, y_ + e2))
                k.put(F, "#F6EEDC")
                a_ = rng.choice(["sun", "arcs", "blobs"])
                c1, c2, c3 = rng.sample(cs, 3)
                if a_ == "sun":
                    k.put(k.ell(u, y_ - e2 * 0.25, e2 * 0.42), c1)
                    k.put(_clip(F, k.poly([(u - e2, y_ + e2 * 1.2)] + [(u - e2 + 2 * e2 * t / 20, y_ + e2 * (0.35 - 0.18 * math.sin(t * 0.4))) for t in range(21)] + [(u + e2, y_ + e2 * 1.2)]), AND), c2)
                elif a_ == "arcs":
                    for t, c in ((0.75, c1), (0.52, c2), (0.29, c3)):
                        k.put(_clip(k.ell(u, y_ + e2 * 0.6, e2 * t, e2 * t * 1.5), k.poly(_rect(u - e2, y_ - e2, u + e2, y_ + e2 * 0.6)), AND), c)
                else:
                    k.put(k.ell(u - e2 * 0.2, y_ - e2 * 0.35, e2 * 0.42), c1)
                    k.put(k.ell(u + e2 * 0.25, y_ + e2 * 0.1, e2 * 0.36, e2 * 0.5), c2)
                    k.put(k.ell(u - e2 * 0.1, y_ + e2 * 0.6, e2 * 0.5, e2 * 0.22), c3)
            f = fl + 0.045
            if q == "lamp":
                y_ = fl * 0.36
                put(k.poly(_rect(u - 0.006, y_, u + 0.006, f)), "#C9A24A")
                put(k.ell(u, f, e * 0.5, 0.014), "#C9A24A")
                c = rng.choice(cs)
                put(k.poly([(u - e * 0.5, y_ - e * 0.75), (u + e * 0.5, y_ - e * 0.75), (u + e * 0.95, y_ + e * 0.35), (u - e * 0.95, y_ + e * 0.35)]), c)
                k.put(k.poly([(u - e * 0.86, y_ + e * 0.12), (u + e * 0.86, y_ + e * 0.12), (u + e * 0.93, y_ + e * 0.3), (u - e * 0.93, y_ + e * 0.3)]), mix(c, WHITE, 0.45))
            elif q == "plant":
                for t in range(9):                                            # long leaves out of one pot
                    a = -math.pi / 2 + (t - 4) * 0.3
                    L_ = e * (2.1 - 0.13 * abs(t - 4))
                    b = (u + L_ * math.cos(a), f - e * 0.8 + L_ * math.sin(a))
                    g_ = (math.cos(a + math.pi / 2) * 0.17 * e, math.sin(a + math.pi / 2) * 0.17 * e)
                    mid = (u + 0.55 * L_ * math.cos(a), f - e * 0.8 + 0.55 * L_ * math.sin(a))
                    put(k.poly(smooth([(u, f - e * 0.8), (mid[0] + g_[0], mid[1] + g_[1]), b, (mid[0] - g_[0], mid[1] - g_[1])], True, 12)), ("#2E8B57", "#3FA66B")[t % 2])
                    k.put(pen(k, [(u, f - e * 0.8), (mid[0] * 0.3 + b[0] * 0.7, mid[1] * 0.3 + b[1] * 0.7)], 0.0035), "#1C5B45")
                put(k.poly([(u - e * 0.5, f - e * 0.85), (u + e * 0.5, f - e * 0.85), (u + e * 0.36, f), (u - e * 0.36, f)]), rng.choice(cs))
            elif q == "speaker":
                put(k.box(u - e * 0.62, f - e * 2.1, u + e * 0.62, f, 0.012), "#8A5230")
                put(k.box(u - e * 0.52, f - e * 1.98, u + e * 0.52, f - e * 0.12, 0.01), "#2B2326")
                for v, t in ((1.52, 0.27), (0.68, 0.42)):
                    put(k.ell(u, f - e * v, e * t), "#4B4247")
                    k.put(k.ell(u, f - e * v, e * t * 0.66), "#2B2326")
                    k.put(k.ell(u, f - e * v, e * t * 0.3), "#B9AFA4")
            else:                                                             # a pile of boxes and books
                y_ = f
                for t in range(5):
                    h_ = e * rng.uniform(0.22, 0.38)
                    d_ = rng.uniform(-0.12, 0.12) * e
                    c = cs[t % len(cs)]
                    put(k.poly(_rect(u - e * 0.75 + d_, y_ - h_, u + e * 0.75 + d_, y_)), c)
                    k.put(k.poly(_rect(u - e * 0.55 + d_, y_ - h_ * 0.62, u - e * 0.05 + d_, y_ - h_ * 0.38)), mix(c, WHITE, 0.6))
                    y_ -= h_
        blank = rng.random() < 0.6
        tv(x0, y1 - h, x0 + w, y1, rng.choice(cs), "blank" if blank else rng.choice(shows), True, True)
    else:
        nx = rng.choice([3, 4, 5]) if X > Y else 2 if X < Y * 0.8 else 3
        w = X / nx
        ny = max(2, round(Y / (w * 0.76)))
        h = Y / ny
        k.put(k.clip, mix(wall, ink, 0.72))
        done, old = set(), []
        for j in range(ny):
            for i in range(nx):
                if (i, j) in done:
                    continue
                z = 2 if i + 1 < nx and j + 1 < ny and rng.random() < 0.3 and (i + 1, j) not in done and nx > 2 else 1
                done |= {(i + a, j + b) for a in range(z) for b in range(z)}
                q = rng.choice([v for v in shows if v not in old[-(nx + 3):]])
                old.append(q)
                tv(i * w + 0.006, j * h + 0.006, (i + z) * w - 0.006, (j + z) * h - 0.006, cs[(i + 2 * j) % len(cs)], q, False, False)
    title = "Retro Television Set With Blank Screen For Your Text, Vintage TV With Antenna And Wooden Legs, Seventies Living Room Mockup" if kind == "one" and blank else "Vintage Television With Funny Picture, Retro TV Set With Antenna, Seventies Living Room Pop Art" if kind == "one" else "Wall Of Vintage Televisions With Color Bars, Static, Sunset And Cartoon Eyes, Stacked Retro TV Sets, Analog Nostalgia Background"
    return doc, _out("tv_wall", "Retro Televisions" if kind == "wall" else "Retro Television", title, ["Vintage TV Set", "Retro Television Screen", "Analog Nostalgia"], "Old television sets with knobs and round glass; blank for your own text or full of odd pictures.", ["television", "tv", "retro", "vintage", "analog", "screen", "blank", "copy space", "seventies", "nostalgia", "media", "broadcast"], cs, wall)


# ---------------------------------------------------------------- drips
DRIP = [("#FFE14D", "#17121C", ["#FF4F8B", "#2FC4B2", "#FFFFFF", "#7A4FE0", "#FF7A2F"]), ("#7A4FE0", "#160B2E", ["#FFD93B", "#FF6FB5", "#5CE0C6", "#FFFFFF", "#FF7A5C"]), ("#FFFFFF", "#141414", ["#FF3B4E", "#1FA9E0", "#FFC914", "#19B870", "#FF7AB8"]), ("#FF8FC0", "#2A0B2E", ["#FFFFFF", "#FFE14D", "#3F6BFF", "#E8264F", "#37D0B4"]), ("#141420", "#000000", ["#C6F135", "#FF4FA3", "#35D6E8", "#FFB52E", "#FFFFFF"])]


def drip_set(rng, W, H, pal=None):
    bg, ink = _colors(rng, [("#FFFFFF", "#111111"), ("#FFFFFF", "#111111"), ("#FFE14D", "#111111"), ("#FFFFFF", "#D9204A"), ("#111111", "#FFFFFF"), ("#F7D6E6", "#2A0B2E")])
    pop = rng.random() < 0.6                                                  # in colours, with an outline and a light edge
    if pop:
        bg, ink, cs = _colors(rng, DRIP)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    n = rng.choice([3, 4]) if X >= Y * 1.2 else 3
    ny = max(3, round(Y / (X / n)))
    cw, ch = X / n, Y / ny
    things = ["circle", "heart", "star", "smile", "edge", "edge2", "cloud", "drop", "splat", "lips", "eye", "square", "moon", "bolt", "ring", "crown"]
    rng.shuffle(things)
    O = lambda P: [r if pc.Orientation(r) else r[::-1] for r in P]
    for j in range(ny):
        for i in range(n):
            t = things[(j * n + i) % len(things)]
            x, y, r = (i + 0.5) * cw, (j + 0.4) * ch, min(cw * 0.3, ch * 0.265)
            holes = []
            e = lambda u, v, a, b=None, rot=0.0: k.ell(x + u * r, y + v * r, a * r, (b or a) * r, rot=rot)
            G = lambda pts: k.poly([(x + u * r, y + v * r) for u, v in pts])
            if t == "circle":
                P = e(0, 0, 1)
            elif t == "heart":
                P = G([(0.066 * 16 * math.sin(a) ** 3, -0.1 - 0.066 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (TAU * z / 90 for z in range(90))])
            elif t == "star":
                P = _off(_off(k.poly(_star(x, y, 1.2 * r, 5, 0.5)), -0.05 * r * m), 0.09 * r * m, pc.JT_ROUND)
            elif t == "smile":
                P = e(0, 0, 1)
                holes = e(-0.34, -0.25, 0.14, 0.24) + e(0.34, -0.25, 0.14, 0.24) + pen(k, [(x + 0.58 * r * math.cos(a), y + 0.1 * r + 0.46 * r * math.sin(a)) for a in (0.15 + (math.pi - 0.3) * z / 30 for z in range(31))], 0.13 * r)
            elif t in ("edge", "edge2"):
                P = k.box(x - 1.45 * r, y - 0.75 * r, x + 1.45 * r, y - (0.35 if t == "edge" else -0.05) * r, 0.18 * r)
            elif t == "cloud":
                P = _merge(O(e(-0.62, 0.15, 0.5) + e(0, -0.2, 0.7) + e(0.66, 0.12, 0.52) + G([(-0.6, 0.0), (0.7, 0.0), (0.66, 0.64), (-0.62, 0.65)])))
            elif t == "drop":
                P = G([(0.85 * math.sin(a) * math.sin(a / 2) ** 1.3, -1.1 * math.cos(a) + 0.1) for a in (TAU * z / 90 for z in range(90))])
                holes = pen(k, [(x + 0.42 * r * math.cos(a), y + 0.42 * r + 0.42 * r * math.sin(a)) for a in (1.8 + 1.1 * z / 14 for z in range(15))], 0.1 * r)
            elif t == "splat":
                a0 = rng.uniform(0, 6)
                P = _merge(O(e(0, 0, 0.62) + [q for z in range(11) for a, L in ((a0 + TAU * z / 11, rng.uniform(0.75, 1.15)),) for q in pen(k, [(x, y), (x + L * r * math.cos(a), y + L * r * math.sin(a))], 0.15 * r) + e(L * math.cos(a), L * math.sin(a), rng.uniform(0.1, 0.17))]))
                P = _off(_off(P, 0.09 * r * m, pc.JT_ROUND), -0.09 * r * m, pc.JT_ROUND)
            elif t == "lips":
                P = G(smooth([(-1.15, 0.0), (-0.5, -0.48), (-0.2, -0.52), (0, -0.38), (0.2, -0.52), (0.5, -0.48), (1.15, 0.0), (0.55, 0.5), (0, 0.62), (-0.55, 0.5)], True, 14))
                holes = G([(-0.85 + 1.7 * z / 30, 0.02 - 0.08 * math.sin(math.pi * z / 30)) for z in range(31)] + [(0.85 - 1.7 * z / 30, 0.02 + 0.13 * math.sin(math.pi * z / 30)) for z in range(31)])
            elif t == "eye":
                P = G([(-1.2 + 2.4 * z / 40, -0.72 * math.sin(math.pi * z / 40)) for z in range(41)] + [(1.2 - 2.4 * z / 40, 0.62 * math.sin(math.pi * z / 40)) for z in range(41)])
                holes = _clip(e(0, -0.04, 0.5), e(0, -0.04, 0.3), SUB) + e(0.1, -0.16, 0.08)
            elif t == "square":
                P = k.box(x - 0.85 * r, y - 0.85 * r, x + 0.85 * r, y + 0.75 * r, 0.16 * r)
            elif t == "moon":
                P = _clip(e(0, 0, 1), e(0.45, -0.2, 0.82), SUB)
            elif t == "bolt":
                P = _off(_off(G([(0.25, -1.1), (-0.75, 0.15), (-0.1, 0.15), (-0.3, 1.1), (0.75, -0.25), (0.08, -0.25)]), -0.04 * r * m), 0.07 * r * m, pc.JT_ROUND)
            elif t == "ring":
                P = e(0, 0, 1)
                holes = e(0, -0.05, 0.6)
            else:
                P = G([(-0.95, 0.5), (-1.05, -0.6), (-0.5, -0.05), (0, -0.95), (0.5, -0.05), (1.05, -0.6), (0.95, 0.5)])
                P = _merge(O(P + e(-1.05, -0.68, 0.15) + e(0, -1.02, 0.15) + e(1.05, -0.68, 0.15)))
            P = _drips(k, rng, P, r * 2.6, True, False, 1.3, 1.9)
            P = [q for q in P if pc.Orientation(q)]                           # no gaps left between the runs
            if holes:
                P = _clip(P, _merge(O(holes)) if t != "eye" else holes, SUB)
            if pop:
                c = cs[(i + 2 * j) % len(cs)]
                k.put(_off(P, 0.085 * r * m, pc.JT_ROUND), ink if bg != "#141420" else WHITE)
                k.put(_off(P, 0.035 * r * m, pc.JT_ROUND), ink)
                k.put(P, mix(c, ink, 0.24))
                S_ = _clip(P, [[(int(u - 0.07 * r * m * SC), int(v - 0.05 * r * m * SC)) for u, v in q] for q in P], AND)
                if S_:                                                        # the lit part, a narrow shade stays at the lower right
                    k.put(S_, c)
                I_ = _off(P, -0.1 * r * m)
                T = _clip(_clip(I_, [[(int(u + 0.05 * r * m * SC), int(v + 0.06 * r * m * SC)) for u, v in q] for q in I_], SUB), k.poly(_rect(x - 2 * r, y - 2 * r, x + 0.1 * r, y + 0.1 * r)), AND) if I_ else None
                T = _off(_off(T, -0.012 * r * m), 0.02 * r * m, pc.JT_ROUND) if T else None
                if T:
                    k.put(_clip(T, P, AND), mix(c, WHITE, 0.75))
            else:
                k.put(P, ink)
            for _ in range(rng.choice([1, 2, 3])):                            # loose drops below
                u, v, q = x + rng.uniform(-0.8, 0.8) * r, y + rng.uniform(1.55, 1.85) * r, rng.uniform(0.04, 0.075) * r
                D = k.poly([(u + q * math.sin(a) * math.sin(a / 2) ** 1.1, v - 1.6 * q * math.cos(a)) for a in (TAU * z / 40 for z in range(40))])
                if not _clip(D, _off(P, 0.03 * r * m), AND):
                    k.put(D, ink if not pop else c)
    title = "Dripping Shapes Set, Melting Heart, Smiley, Star, Lips And Eye With Paint Drips, Bold Pop Shapes, Street Art And Sticker Elements"
    return doc, _out("drip_set", "Dripping Shapes Set", title, ["Dripping Shapes Set", "Melting Paint Icons", "Drip Silhouettes"], "A sheet of one colour shapes that all run down in drips.", ["drip", "melting", "paint", "set", "silhouette", "sticker", "street art", "heart", "smiley", "stencil", "elements"], cs if pop else [ink], bg)


STYLES = {"bent_letters": "Letters on bent bars", "holo_blobs": "Holographic see-through shapes", "vinyl_pile": "Pile of vinyl records", "tv_wall": "Retro televisions (blank or funny)", "drip_set": "Dripping shapes set"}
GENERATORS = {k: globals()[k] for k in STYLES}
