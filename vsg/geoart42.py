"""After the references (own designs):
  glow_hall - a hall of light with somebody at the far end
  road_town - a small town from above with roads, cars, houses and parks"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart32 import _limb
from .geoart5 import _off
from .retro3d import seal

# ---------------------------------------------------------------- light
#        dark, wall, light 1, light 2, far light, name
GLOWS = [("#140106", "#7A0A18", "#FF2A2E", "#FF7A4A", "#FFE6CC", "Red"), ("#070320", "#2A1080", "#FF3FB4", "#38C8FF", "#FFF0FF", "Pink And Blue"), ("#02121A", "#06506A", "#19E0D0", "#4A8CFF", "#EAFFFB", "Turquoise"), ("#160A02", "#8A3A08", "#FF9A1E", "#FF4F3A", "#FFF6D0", "Orange"), ("#0A0418", "#4A1690", "#A85CFF", "#FF5FA8", "#FFEFFF", "Violet"), ("#02140A", "#0A5A34", "#4CFF8A", "#E8FF5A", "#F8FFE8", "Green")]


def glow_hall(rng, W, H, pal=None):
    dark, wall, l1, l2, far, name = _colors(rng, GLOWS)
    doc, k, X, Y, m = _start(W, H, dark, dark)
    v = rng.uniform
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    tall = Y > 1.3
    cx, cy = X / 2 + (v(-0.05, 0.05) if X > 1.2 else 0), Y * (0.52 if not tall else 0.55)
    kind = rng.choice(["square", "arch", "round", "hexagon", "triangle", "arch", "octagon", "keyhole"])
    lo = 0.42                                                                 # the floor lies this far under the eye
    # the cross section, as pieces: (points, how much light it takes)
    if kind == "square":
        a, t = 0.62, -0.62
        S = [([(-a, lo), (a, lo)], "f"), ([(a, lo), (a, t)], 0.92), ([(a, t), (-a, t)], 0.6), ([(-a, t), (-a, lo)], 0.78)]
    elif kind == "arch":
        a, t = 0.55, -0.2
        S = [([(-a, lo), (a, lo)], "f"), ([(a, lo), (a, t)], 0.92), ([(a * math.cos(math.pi * i / 40), t - 0.62 * math.sin(math.pi * i / 40)) for i in range(41)], 0.7), ([(-a, t), (-a, lo)], 0.78)]
    elif kind in ("round", "octagon", "hexagon"):
        r = 0.68
        n = {"round": 72, "octagon": 8, "hexagon": 6}[kind]
        a0 = {"round": 0, "octagon": math.pi / 8, "hexagon": 0}[kind]
        P = [(r * math.cos(a0 + TAU * i / n), -0.1 + r * math.sin(a0 + TAU * i / n)) for i in range(n)]
        half = math.sqrt(max(0.01, r * r - (lo + 0.1) ** 2)) if kind == "round" else None
        if half is None:                                                      # where the floor cuts the sides
            xs = []
            for p, q in zip(P, P[1:] + P[:1]):
                if (p[1] - lo) * (q[1] - lo) < 0:
                    xs.append(p[0] + (q[0] - p[0]) * (lo - p[1]) / (q[1] - p[1]))
            half = max(xs) if xs else r * 0.7
        up = [p for p in P if p[1] < lo - 1e-6]
        up.sort(key=lambda p: -math.atan2(p[0], -(p[1] + 0.1)))               # from the right foot over the top to the left
        ring = [(half, lo)] + up + [(-half, lo)]
        S = [([(-half, lo), (half, lo)], "f")]
        if kind == "round":
            q = len(ring) // 5
            for i in range(5):
                S.append((ring[i * q:(i + 1) * q + 1] if i < 4 else ring[i * q:], (0.92, 0.8, 0.64, 0.7, 0.78)[i]))
        else:
            for i in range(len(ring) - 1):
                S.append(([ring[i], ring[i + 1]], (0.92, 0.78, 0.62, 0.7, 0.84, 0.74, 0.8)[i % 7]))
    elif kind == "triangle":
        a, t = 0.78, -0.82
        S = [([(-a, lo), (a, lo)], "f"), ([(a, lo), (0, t)], 0.92), ([(0, t), (-a, lo)], 0.72)]
    else:
        r, w = 0.44, 0.3
        a1 = math.asin(w / r)
        arc = [(r * math.sin(math.pi - a1 - (TAU - 2 * a1) * i / 60), -0.3 - r * math.cos(math.pi - a1 - (TAU - 2 * a1) * i / 60)) for i in range(61)]
        S = [([(-0.5, lo), (0.5, lo)], "f"), ([(0.5, lo), arc[0]], 0.9), (arc[:21], 0.86), (arc[20:41], 0.64), (arc[40:], 0.74), ([arc[-1], (-0.5, lo)], 0.78)]
    sc = lambda d: 1.0 / d
    at = lambda pts, d: [(cx + a * sc(d), cy + b * sc(d)) for a, b in pts]
    # ------------------------------------------------ from the viewer to the far end; lights stand in rings
    d0, d1 = 0.27, 8.6 if not tall else 9.5
    step = rng.choice([0.62, 0.72, 0.85])
    lamps = [0.62 + step * i * (1 + 0.05 * i) for i in range(14)]
    lamps = [q for q in lamps if q < d1 - 0.5]
    two = rng.random() < 0.6
    lamp_c = lambda i: (l2 if i % 2 else l1) if two else mix(l1, l2, i / max(1, len(lamps) - 1))
    NC = 420
    cuts = [d0 * (d1 / d0) ** ((i / NC) ** 1.15) for i in range(NC + 1)]
    floor_s = rng.choice(["mirror", "tiles", "mirror", "strips"])
    for i in range(NC):
        a, b = cuts[i], min(d1, cuts[min(NC, i + 1)] * 1.006)
        mid = (cuts[i] + cuts[i + 1]) / 2
        j = min(range(len(lamps)), key=lambda q: abs(lamps[q] - mid))
        near = math.exp(-abs(lamps[j] - mid) / (0.13 + 0.035 * mid))
        deep = (mid / d1) ** 1.2                                              # the far end shines back into the hall
        base = mix(mix(dark, wall, 0.25 + 0.55 * deep), mix(l2, far, 0.4), 0.55 * deep ** 1.6)
        c = mix(base, lamp_c(j), 0.86 * near)
        for pts, w in S:
            if w == "f":
                cc = mix(mix(dark, base, 0.75), lamp_c(j), 0.62 * near) if floor_s != "tiles" else mix(mix(dark, base, 0.85), lamp_c(j), 0.5 * near)
                cc = mix(cc, far, 0.22 * deep)
            else:
                cc = mix(dark, c, 0.42 + 0.58 * w)
            k.put(k.poly(at(pts, a) + at(pts, b)[::-1]), cc)
    fp = S[0][0]
    if floor_s == "tiles":                                                    # joints that run to the far end
        for i in range(-6, 7):
            u = i * 0.13
            if abs(u) < fp[1][0]:
                k.put(k.poly([(cx + (u - 0.0035) / d0, cy + lo / d0), (cx + (u + 0.0035) / d0, cy + lo / d0), (cx + (u + 0.0035) / d1, cy + lo / d1), (cx + (u - 0.0035) / d1, cy + lo / d1)]), mix(dark, wall, 0.35))
        q = 0.32
        while q < d1:
            k.put(k.poly(at(fp, q) + at(fp, q * 1.012 + 0.004)[::-1]), mix(dark, wall, 0.35))
            q += 0.26
    elif floor_s == "strips":                                                 # two rails of light in the floor
        for z in (-1, 1):
            u = fp[1][0] * 0.62 * z
            for w, t in ((0.03, 0.35), (0.018, 0.6), (0.008, 1.0)):
                k.put(k.poly([(cx + (u - w) / d0, cy + lo / d0), (cx + (u + w) / d0, cy + lo / d0), (cx + (u + w) / d1, cy + lo / d1), (cx + (u - w) / d1, cy + lo / d1)]), mix(mix(dark, wall, 0.6), mix(l1, far, 0.55), t))
    # far end: an opening full of light
    full = [p for pts, _w in S[1:] for p in pts]
    k.put(k.poly(at(full, d1)), far)
    for i in range(10):
        k.put(_clip(k.poly(at(full, d1)), k.ell(cx, cy + 0.02, 0.1 * (1 - i / 10) + 0.004, 0.13 * (1 - i / 10) + 0.004), AND), mix(far, WHITE, i / 9))
    # the lamps: tubes that follow the walls, with their mirror image on the floor
    for j in range(len(lamps)):
        d = lamps[j]
        c = lamp_c(j)
        w = 0.021
        ring = full
        for q, t in ((2.5, 0.35), (1.6, 0.6), (1.0, None), (0.45, 0.0)):
            col = mix(mix(dark, wall, 0.5), c, t) if t and t < 1 else mix(c, WHITE, 0.45) if t is None else mix(c, WHITE, 0.92)
            k.put(pen(k, at(ring, d), w * q / d, False), col) if q in (1.0, 0.45) else None
        if floor_s == "mirror":
            rb = [(a, 2 * lo - b) for a, b in ring]
            Fl = k.poly(at(fp, d0) + at(fp, d)[::-1])
            M = _clip(pen(k, at(rb, d), w * 0.8 / d, False), Fl, AND)
            if M:
                k.put(M, mix(mix(dark, wall, 0.7), c, 0.45))
        k.put(pen(k, at(fp, d), w * 0.55 / d, False), mix(c, WHITE, 0.3))
    # ------------------------------------------------ somebody, and the long shadow
    who = rng.choice(["person", "coat", "dog", "child", "astronaut", "cat", "bike"])
    dp = v(3.0, 4.2)
    s = {"child": 0.3, "cat": 0.17}.get(who, 0.43) / dp
    px, py = cx + v(-0.1, 0.1) / dp, cy + lo / dp
    ink = mix(dark, "#000000", 0.5)
    L = [(-0.13, 0.0), (0.13, 0.0)]
    for i in range(160):                                                      # it fades towards us
        a, b = i / 160, (i + 1) / 160 + 0.0015
        q0, q1 = dp / (1 + 10 * a), dp / (1 + 10 * b)
        u = (px - cx) * dp
        W0 = W1 = L[1][0] * (0.43 if who != "cat" else 0.24)
        f0, f1 = 1 + 0.9 * a, 1 + 0.9 * b
        mid = (q0 + q1) / 2
        jn = min(range(len(lamps)), key=lambda q: abs(lamps[q] - mid))
        near = math.exp(-abs(lamps[jn] - mid) / (0.13 + 0.035 * mid))
        k.put(k.poly([(cx + (u - W0 * f0) / q0, cy + lo / q0), (cx + (u + W0 * f0) / q0, cy + lo / q0), (cx + (u + W1 * f1) / q1, cy + lo / q1), (cx + (u - W1 * f1) / q1, cy + lo / q1)]), mix(ink, mix(mix(dark, mix(mix(dark, wall, 0.25 + 0.55 * (mid / d1) ** 1.2), l2, 0.0), 0.75 if floor_s != "tiles" else 0.85), lamp_c(jn), (0.62 if floor_s != "tiles" else 0.5) * near), min(0.6, 0.1 + 1.5 * a ** 0.9)))
    G = lambda pts, ox=0.0, q=1.0: k.poly([(px + (ox + a * q) * s, py + b * q * s) for a, b in pts])
    M_ = lambda pts, ox=0.0, q=1.0: G(smooth(pts, True, 10), ox, q)
    limb = lambda pts, w0, w1, ox=0.0, q=1.0: [r for A in _limb(smooth(pts, False, 10), w0, w1) for r in G(A, ox, q)]

    def man(ox=0.0, q=1.0, coat=False, walk=True):
        A = M_([(-0.05, -0.99), (0.05, -0.99), (0.066, -0.9), (0.04, -0.83), (-0.04, -0.83), (-0.066, -0.9)], ox, q)
        A += G([(-0.03, -0.86), (0.03, -0.86), (0.035, -0.79), (-0.035, -0.79)], ox, q)
        if coat:
            A += M_([(-0.12, -0.79), (0.12, -0.79), (0.145, -0.55), (0.17, -0.24), (0.0, -0.22), (-0.17, -0.24), (-0.145, -0.55)], ox, q)
            A += G([(-0.15, -0.955), (0.15, -0.955), (0.15, -0.935), (-0.15, -0.935)], ox, q) + G([(-0.075, -0.95), (0.075, -0.95), (0.065, -1.06), (-0.065, -1.06)], ox, q)
        else:
            A += M_([(-0.125, -0.79), (0.125, -0.79), (0.11, -0.6), (0.095, -0.44), (-0.095, -0.44), (-0.11, -0.6)], ox, q)
        A += limb([(-0.13, -0.76), (-0.165, -0.58), (-0.15, -0.42)], 0.065, 0.04, ox, q) + limb([(0.13, -0.76), (0.165, -0.58), (0.15, -0.42)], 0.065, 0.04, ox, q)
        z = 0.03 if walk else 0.0
        A += limb([(-0.05, -0.47), (-0.055 - z, -0.24), (-0.06 - z * 0.6, 0.0)], 0.095, 0.055, ox, q) + limb([(0.05, -0.47), (0.06 + z, -0.24), (0.055 + z, -0.02)], 0.095, 0.055, ox, q)
        return A
    if who in ("person", "coat"):
        A = man(coat=who == "coat")
    elif who == "dog":
        A = man(-0.12)
        A += M_([(0.2, -0.24), (0.36, -0.25), (0.46, -0.22), (0.46, -0.13), (0.34, -0.12), (0.22, -0.13)]) + M_([(0.42, -0.33), (0.5, -0.33), (0.56, -0.28), (0.53, -0.24), (0.45, -0.21), (0.41, -0.26)]) + limb([(0.22, -0.22), (0.15, -0.28), (0.15, -0.34)], 0.025, 0.012)
        for a in (0.24, 0.28, 0.41, 0.45):
            A += limb([(a, -0.16), (a + 0.01, -0.08), (a, 0.0)], 0.034, 0.022)
        A += limb([(0.03, -0.42), (0.2, -0.32), (0.42, -0.25)], 0.008, 0.008)
    elif who == "child":
        A = man(0.0, 1.0, False, False) + limb([(0.13, -0.76), (0.2, -0.86), (0.24, -0.98)], 0.06, 0.035) + limb([(0.24, -0.98), (0.27, -1.3), (0.25, -1.6)], 0.008, 0.008)
    elif who == "astronaut":
        A = M_([(-0.12, -0.98), (0.0, -1.05), (0.12, -0.98), (0.135, -0.85), (0.07, -0.74), (-0.07, -0.74), (-0.135, -0.85)]) + M_([(-0.19, -0.74), (0.19, -0.74), (0.18, -0.55), (0.14, -0.4), (-0.14, -0.4), (-0.18, -0.55)]) + G([(-0.13, -0.8), (0.13, -0.8), (0.13, -0.48), (-0.13, -0.48)])
        A += limb([(-0.17, -0.7), (-0.25, -0.54), (-0.22, -0.38)], 0.11, 0.09) + limb([(0.17, -0.7), (0.25, -0.54), (0.22, -0.38)], 0.11, 0.09) + limb([(-0.08, -0.42), (-0.1, -0.2), (-0.1, 0.0)], 0.14, 0.12) + limb([(0.08, -0.42), (0.1, -0.2), (0.11, 0.0)], 0.14, 0.12)
    elif who == "cat":
        A = M_([(-0.2, 0.0), (-0.24, -0.25), (-0.13, -0.55), (0.0, -0.62), (0.13, -0.55), (0.24, -0.25), (0.2, 0.0)]) + M_([(-0.15, -0.66), (0.0, -0.58), (0.15, -0.66), (0.15, -0.8), (0.0, -0.87), (-0.15, -0.8)]) + G([(-0.15, -0.76), (-0.15, -0.98), (-0.04, -0.85)]) + G([(0.15, -0.76), (0.15, -0.98), (0.04, -0.85)]) + limb([(0.18, -0.06), (0.4, -0.06), (0.44, -0.24), (0.36, -0.34)], 0.07, 0.05)
    else:                                                                     # on a bicycle, coming or going
        A = man(0.0, 1.0, False, False)
        A = _clip(fix(A), G([(-1, -2), (1, -2), (1, -0.33), (-1, -0.33)]), AND) + M_([(-0.022, -0.36), (0.022, -0.36), (0.026, -0.15), (0.02, 0.0), (-0.02, 0.0), (-0.026, -0.15)]) + limb([(-0.2, -0.5), (0.0, -0.47), (0.2, -0.5)], 0.025, 0.025) + limb([(-0.07, -0.38), (-0.09, -0.22), (-0.06, -0.09)], 0.085, 0.05) + limb([(0.07, -0.38), (0.09, -0.26), (0.06, -0.17)], 0.085, 0.05)
    A = fix(A)
    k.put(_off(A, 0.0016 * k.U, pc.JT_ROUND), mix(l1, far, 0.75))                # light creeps round the edges
    k.put(A, ink)
    if who == "child":
        x, y = px + 0.25 * s, py - 1.78 * s
        k.put(k.ell(x, y, 0.15 * s + 0.0016, 0.19 * s + 0.0016), mix(l1, far, 0.75))
        k.put(k.ell(x, y, 0.15 * s, 0.19 * s), mix(l1, dark, 0.12))
        k.put(k.ell(x - 0.05 * s, y - 0.07 * s, 0.03 * s, 0.045 * s), mix(l1, WHITE, 0.7))
    for _ in range(int(40 * X * Y)):                                          # dust in the light
        x, y, r = cx + rng.gauss(0, 0.2) * X, cy + rng.gauss(0, 0.17) * Y, v(0.0008, 0.0024)
        if 0 < x < X and 0 < y < Y:
            k.put(k.ell(x, y, r), mix(rng.choice([l1, l2]), WHITE, 0.55))
    seal(doc, W, H)
    nm = {"person": "Lone Figure", "coat": "Man In A Coat And Hat", "dog": "Person Walking A Dog", "child": "Child With A Balloon", "astronaut": "Astronaut", "cat": "Cat", "bike": "Cyclist"}[who]
    shp = {"square": "Square", "arch": "Arched", "round": "Round", "hexagon": "Hexagonal", "triangle": "Triangular", "octagon": "Octagonal", "keyhole": "Keyhole Shaped"}[kind]
    title = "%s In A Glowing %s Tunnel Of %s Neon Light, Cinematic Futuristic Corridor With Long Shadow" % (nm, shp, name)
    return doc, _out("glow_hall", "%s Light Tunnel With %s" % (name, nm), title, ["Neon Light Tunnel", "Glowing Futuristic Corridor", "%s Silhouette In Light" % nm], "Rings of light lead down a %s hall to a bright opening where a %s stands." % (shp.lower(), nm.lower()),
                     ["neon", "tunnel", "corridor", "light", "silhouette", nm.split()[-1].lower(), "futuristic", "cinematic", "perspective", "glow", "sci fi", "lonely", "portal"], [l1, l2, wall, dark], dark)


# ---------------------------------------------------------------- the town from above
#        grass (2), road, kerb, water, roofs (5), tree, line, name
MAPS = [("#A8D86E", "#93C95C", "#5A6270", "#F2F0E6", "#6CC4E8", ["#F2545B", "#F9A03F", "#5B8DEF", "#FFD84A", "#B07AE0"], "#3F9A54", "#2B3440", "Sunny"), ("#CDEBC5", "#BADFB2", "#8D93A8", "#FFFFFF", "#A8DDF2", ["#FF9AA2", "#FFC48A", "#9AC0F8", "#FFE89A", "#C8AEF2"], "#7CC49A", "#5A5F78", "Pastel"), ("#1F3A4E", "#1A3142", "#0E1C2A", "#4A6A80", "#1F6A9A", ["#F2647A", "#F9B24A", "#4FC0D0", "#FFE07A", "#9A7AF0"], "#2F8A6A", "#07101A", "Night"), ("#F6D79A", "#EFC97F", "#A8685A", "#FFF3DA", "#5FBFC4", ["#D8483E", "#F28A3A", "#2F8F9A", "#FFF3DA", "#8A4F7A"], "#7AA04A", "#4A2420", "Desert"), ("#F7B8CE", "#F2A6C0", "#6A5AA8", "#FFF6FA", "#8AE0EC", ["#FF5F8F", "#FFC84A", "#5ACBB0", "#FFFFFF", "#8A6FF0"], "#4FB89A", "#3A2A5E", "Candy"),
        ("#E8F1F6", "#D8E6EE", "#6F8094", "#FFFFFF", "#9ACBE6", ["#D8414E", "#2F8F6A", "#3F6FB0", "#F2B53A", "#A85A8A"], "#2F7A5A", "#2A3A4A", "Winter")]


def road_town(rng, W, H, pal=None):
    g1, g2, road, kerb, water, roofs, green, ink, name = _colors(rng, MAPS)
    doc, k, X, Y, m = _start(W, H, g1, ink)
    v = rng.uniform
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    n = rng.choice([4, 5, 5])                                                 # blocks along the short side
    g = min(X, Y) / n
    nx, ny = int(math.ceil(X / g)) + 2, int(math.ceil(Y / g)) + 2
    ox, oy = X / 2 - (nx * g) / 2, Y / 2 - (ny * g) / 2
    N = lambda i, j: (ox + i * g, oy + j * g)
    E = {}                                                                    # every edge of the grid, then some taken out
    for i in range(nx + 1):
        for j in range(ny + 1):
            if i < nx:
                E[((i, j), (i + 1, j))] = 1
            if j < ny:
                E[((i, j), (i, j + 1))] = 1
    deg = {}
    for a, b in E:
        deg[a] = deg.get(a, 0) + 1
        deg[b] = deg.get(b, 0) + 1

    def linked():
        nb = {}
        for a, b in E:
            nb.setdefault(a, []).append(b)
            nb.setdefault(b, []).append(a)
        seen, st = set(), [next(iter(nb))]
        while st:
            q = st.pop()
            if q not in seen:
                seen.add(q)
                st += nb[q]
        return len(seen) == len(nb)
    L = list(E)
    rng.shuffle(L)
    want = int(len(L) * 0.36)
    for e in L:
        a, b = e
        if want <= 0:
            break
        if deg[a] > 2 and deg[b] > 2:
            del E[e]
            if linked():
                deg[a] -= 1
                deg[b] -= 1
                want -= 1
            else:
                E[e] = 1
    rw = g * 0.2                                                              # the road is this wide
    lot = lambda i, j: (ox + (i + 0.5) * g, oy + (j + 0.5) * g)
    # grass in two tones
    for i in range(nx):
        for j in range(ny):
            if (i + j) % 2:
                x, y = N(i, j)
                k.put(k.poly([(x, y), (x + g, y), (x + g, y + g), (x, y + g)]), g2)
    circ = [q for q in deg if deg[q] == 4 and 0.1 * X < N(*q)[0] < 0.9 * X and 0.1 * Y < N(*q)[1] < 0.9 * Y]
    rng.shuffle(circ)
    circ = circ[:rng.choice([1, 2])]
    A = []
    for a, b in E:
        A += pen(k, [N(*a), N(*b)], rw)
    for q in circ:
        A += k.ell(*N(*q), g * 0.27)
    A = fix(A)
    r = g * 0.075
    A = _off(_off(A, r * k.U, pc.JT_ROUND), -r * k.U, pc.JT_ROUND)              # soft inner corners
    k.put(_off(A, g * 0.062 * k.U, pc.JT_ROUND), mix(kerb, ink, 0.16))
    k.put(_off(A, g * 0.05 * k.U, pc.JT_ROUND), kerb)
    k.put(A, road)
    # dashes, stop lines and zebra crossings
    line = mix(road, WHITE, 0.85) if name != "Night" else "#FFE07A"
    for a, b in E:
        p, q = N(*a), N(*b)
        t = math.atan2(q[1] - p[1], q[0] - p[0])
        T = lambda pts: k.poly([(p[0] + c, p[1] + d) for c, d in _rot(pts, t)])
        c0 = g * (0.33 if a in circ else 0.15 if deg[a] > 2 else 0.1)
        c1 = g - g * (0.33 if b in circ else 0.15 if deg[b] > 2 else 0.1)
        zeb = [z for z, on in ((c0 + g * 0.03, deg[a] > 2 and rng.random() < 0.38), (c1 - g * 0.03, deg[b] > 2 and rng.random() < 0.38)) if on]
        u = c0 + g * (0.09 if any(z < g / 2 for z in zeb) else 0.02)
        e1 = c1 - g * (0.09 if any(z > g / 2 for z in zeb) else 0.02)
        n_ = max(1, int((e1 - u) / (g * 0.115)))
        s_ = (e1 - u) / n_
        for i in range(n_):
            k.put(T([(u + s_ * (i + 0.22), -g * 0.0065), (u + s_ * (i + 0.78), -g * 0.0065), (u + s_ * (i + 0.78), g * 0.0065), (u + s_ * (i + 0.22), g * 0.0065)]), line)
        for z in zeb:
            for i in range(6):
                w = rw / 6
                k.put(T([(z - g * 0.028, -rw / 2 + w * (i + 0.2)), (z + g * 0.028, -rw / 2 + w * (i + 0.2)), (z + g * 0.028, -rw / 2 + w * (i + 0.72)), (z - g * 0.028, -rw / 2 + w * (i + 0.72))]), line)
    shade = lambda c, t=0.2: mix(c, ink, t)

    def put(R, c, o=True):
        if R:
            if o:
                k.put(_off(R, g * 0.0045 * k.U, pc.JT_ROUND), ink)
            k.put(R, c)

    def tree(x, y, q, kind=None):
        kind = kind or rng.choice(["round", "round", "fir"] if name != "Desert" else ["cactus", "round", "cactus"])
        k.put(k.ell(x + 0.02 * g * q, y + 0.004 * g, 0.075 * g * q, 0.022 * g * q), shade(g2, 0.22))
        if kind == "round":
            put(k.poly([(x - 0.012 * g * q, y), (x + 0.012 * g * q, y), (x + 0.012 * g * q, y - 0.08 * g * q), (x - 0.012 * g * q, y - 0.08 * g * q)]), "#8A5A3A")
            C = k.ell(x, y - 0.125 * g * q, 0.07 * g * q)
            put(C, green)
            k.put(_clip(C, k.ell(x - 0.02 * g * q, y - 0.145 * g * q, 0.06 * g * q), AND), mix(green, WHITE, 0.24))
        elif kind == "fir":
            put(k.poly([(x - 0.012 * g * q, y), (x + 0.012 * g * q, y), (x + 0.012 * g * q, y - 0.05 * g * q), (x - 0.012 * g * q, y - 0.05 * g * q)]), "#8A5A3A")
            for i in range(3):
                w, b = (0.075 - 0.016 * i) * g * q, y - (0.04 + 0.052 * i) * g * q
                put(k.poly([(x - w, b), (x + w, b), (x, b - 0.09 * g * q)]), mix(green, WHITE, 0.1 * i) if name != "Winter" else mix(green, WHITE, 0.3 * i))
        else:
            R = pen(k, [(x, y), (x, y - 0.17 * g * q)], 0.042 * g * q) + pen(k, [(x, y - 0.07 * g * q), (x - 0.05 * g * q, y - 0.07 * g * q), (x - 0.05 * g * q, y - 0.12 * g * q)], 0.027 * g * q) + pen(k, [(x, y - 0.055 * g * q), (x + 0.05 * g * q, y - 0.055 * g * q), (x + 0.05 * g * q, y - 0.105 * g * q)], 0.027 * g * q)
            put(fix(R), green)

    glass = "#BFE8F5" if name != "Night" else "#FFE9A0"
    B = lambda x, y, w, h: k.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h)])

    def win(x, y, w, h):
        put(B(x, y, w, h), glass)

    def house(x, y, q, c, c2):
        w, h = 0.27 * g * q, 0.17 * g * q
        k.put(B(x + 0.03 * g, y + 0.012 * g, w * 1.1, 0.03 * g), shade(g2, 0.2))
        put(B(x + w * 0.28, y - h * 1.15, w * 0.13, h * 0.6), shade(c2, 0.3))
        put(B(x, y, w, h), c2)
        put(k.poly([(x - w * 0.6, y - h * 0.95), (x - w * 0.42, y - h * 1.7), (x + w * 0.42, y - h * 1.7), (x + w * 0.6, y - h * 0.95)]), c)
        for i in range(1, 4):
            k.put(pen(k, [(x - w * (0.6 - 0.045 * i), y - h * (0.95 + 0.19 * i)), (x + w * (0.6 - 0.045 * i), y - h * (0.95 + 0.19 * i))], 0.004 * g), shade(c, 0.2))
        put(B(x - w * 0.02, y, w * 0.22, h * 0.6), shade(c, 0.15))
        win(x - w * 0.32, y - h * 0.28, w * 0.2, h * 0.36)
        win(x + w * 0.3, y - h * 0.28, w * 0.2, h * 0.36)

    def block(x, y, q, c, floors, sign=None):
        w, h = 0.27 * g * q, 0.085 * g * q * floors + 0.05 * g
        k.put(B(x + 0.03 * g, y + 0.012 * g, w * 1.1, 0.03 * g), shade(g2, 0.2))
        put(B(x, y, w, h), c)
        k.put(k.poly([(x + w * 0.28, y), (x + w / 2, y), (x + w / 2, y - h), (x + w * 0.28, y - h)]), shade(c, 0.13))
        put(B(x, y - h, w * 1.08, 0.022 * g), mix(c, WHITE, 0.4))
        for f in range(floors):
            for i in range(4):
                if f == 0 and i in (1, 2):
                    continue
                win(x + w * (-0.36 + 0.24 * i), y - 0.045 * g * q - f * 0.085 * g * q, w * 0.13, 0.05 * g * q)
        put(B(x, y, w * 0.24, 0.075 * g * q), shade(c, 0.35))
        if sign == "cross":
            put(k.ell(x, y - h - 0.055 * g, 0.045 * g), WHITE)
            k.put(B(x, y - h - 0.03 * g, 0.018 * g, 0.052 * g) + B(x, y - h - 0.047 * g, 0.052 * g, 0.018 * g), "#E8304E")
        elif sign == "clock":
            put(B(x, y - h, w * 0.34, 0.09 * g), mix(c, WHITE, 0.25))
            put(k.poly([(x - w * 0.23, y - h - 0.088 * g), (x + w * 0.23, y - h - 0.088 * g), (x, y - h - 0.16 * g)]), roofs[0] if c != roofs[0] else roofs[2])
            put(k.ell(x, y - h - 0.047 * g, 0.028 * g), WHITE)
            k.put(pen(k, [(x, y - h - 0.066 * g), (x, y - h - 0.047 * g), (x + 0.013 * g, y - h - 0.04 * g)], 0.005 * g), ink)
        elif sign == "mast":
            put(pen(k, [(x + w * 0.2, y - h), (x + w * 0.2, y - h - 0.1 * g)], 0.007 * g), kerb, False)
            k.put(k.ell(x + w * 0.2, y - h - 0.1 * g, 0.011 * g), "#E8304E")

    def shop(x, y, q, c):
        w, h = 0.27 * g * q, 0.18 * g * q
        k.put(B(x + 0.03 * g, y + 0.012 * g, w * 1.1, 0.03 * g), shade(g2, 0.2))
        put(B(x, y, w, h), mix(c, WHITE, 0.6))
        win(x - w * 0.14, y - h * 0.12, w * 0.5, h * 0.42)
        put(B(x + w * 0.3, y, w * 0.2, h * 0.54), shade(c, 0.2))
        for i in range(8):
            a, b = x - w * 0.56 + w * 1.12 * i / 8, x - w * 0.56 + w * 1.12 * (i + 1) / 8
            put(k.poly([(a + w * 0.02 * (4 - i) * 0.4, y - h * 0.92), (b + w * 0.02 * (3 - i) * 0.4, y - h * 0.92), (b, y - h * 0.64), ((a + b) / 2, y - h * 0.56), (a, y - h * 0.64)]), c if i % 2 else WHITE)
        put(B(x, y - h * 0.94, w * 0.8, h * 0.3), c)
        k.put(k.poly(_star(x, y - h * 1.09, h * 0.11, 5, 0.5)), WHITE)

    def pond(x, y):
        r = 0.27 * g
        ph = v(0, 6)
        P = [(x + r * (1.0 + 0.1 * math.sin(3 * t + ph) + 0.06 * math.sin(5 * t)) * math.cos(t), y + r * 0.82 * (1.0 + 0.1 * math.sin(2 * t + ph)) * math.sin(t)) for t in (TAU * i / 80 for i in range(80))]
        k.put(_off(k.poly(P), 0.022 * g * k.U, pc.JT_ROUND), mix(kerb, "#E8C88A", 0.6))
        k.put(k.poly(P), water)
        k.put(k.poly([(x + (a - x) * 0.72, y + (b - y) * 0.72) for a, b in P]), mix(water, WHITE, 0.16))
        if rng.random() < 0.5:
            for a, b, f in ((-0.1, 0.03, 1), (0.05, 0.08, 1), (0.13, 0.0, -1)):      # ducks
                D = k.poly([(x + a * g + f * p * g, y + b * g + q * g) for p, q in smooth([(-0.045, -0.02), (-0.02, 0.005), (0.025, 0.004), (0.035, -0.02), (0.01, -0.024), (-0.02, -0.02)], True, 6)]) + k.ell(x + a * g + f * 0.027 * g, y + (b - 0.035) * g, 0.015 * g)
                put(fix(D), WHITE)
                k.put(k.poly([(x + a * g + f * 0.038 * g, y + (b - 0.04) * g), (x + a * g + f * 0.06 * g, y + (b - 0.033) * g), (x + a * g + f * 0.038 * g, y + (b - 0.027) * g)]), "#F2843A")
        else:                                                                 # a little boat
            put(k.poly([(x - 0.075 * g, y + 0.02 * g), (x + 0.075 * g, y + 0.02 * g), (x + 0.045 * g, y + 0.06 * g), (x - 0.045 * g, y + 0.06 * g)]), roofs[0])
            put(k.poly([(x + 0.005 * g, y + 0.012 * g), (x + 0.005 * g, y - 0.13 * g), (x + 0.075 * g, y + 0.012 * g)]), WHITE)
            put(k.poly([(x - 0.008 * g, y + 0.012 * g), (x - 0.008 * g, y - 0.095 * g), (x - 0.055 * g, y + 0.012 * g)]), roofs[3])

    def field(x, y):
        c = mix(green, roofs[3], 0.35)
        R = k.box(x - 0.29 * g, y - 0.29 * g, x + 0.29 * g, y + 0.29 * g, 0.03 * g)
        put(R, c)
        for i in range(9):
            a = x - 0.27 * g + 0.06 * g * i
            k.put(k.poly([(a + 0.008 * g, y - 0.265 * g), (a + 0.036 * g, y - 0.265 * g), (a + 0.036 * g, y + 0.265 * g), (a + 0.008 * g, y + 0.265 * g)]), mix(c, green, 0.6))
        put(B(x + 0.03 * g, y + 0.09 * g, 0.24 * g, 0.12 * g), "#D8483E")          # a barn
        put(k.poly([(x - 0.105 * g, y - 0.03 * g), (x - 0.06 * g, y - 0.105 * g), (x + 0.03 * g, y - 0.14 * g), (x + 0.12 * g, y - 0.105 * g), (x + 0.165 * g, y - 0.03 * g)]), mix("#D8483E", ink, 0.25))
        put(B(x + 0.03 * g, y + 0.09 * g, 0.085 * g, 0.085 * g), WHITE)
        k.put(pen(k, [(x - 0.011 * g, y + 0.088 * g), (x + 0.071 * g, y + 0.006 * g)], 0.007 * g) + pen(k, [(x + 0.071 * g, y + 0.088 * g), (x - 0.011 * g, y + 0.006 * g)], 0.007 * g), "#D8483E")

    def pitch(x, y):
        put(k.box(x - 0.29 * g, y - 0.21 * g, x + 0.29 * g, y + 0.21 * g, 0.015 * g), mix(green, WHITE, 0.16))
        for i in range(0, 6, 2):
            k.put(k.poly([(x - 0.29 * g + 0.0967 * g * i, y - 0.21 * g), (x - 0.29 * g + 0.0967 * g * (i + 1), y - 0.21 * g), (x - 0.29 * g + 0.0967 * g * (i + 1), y + 0.21 * g), (x - 0.29 * g + 0.0967 * g * i, y + 0.21 * g)]), mix(green, WHITE, 0.28))
        w = 0.008 * g
        for P in ([(x - 0.27 * g, y - 0.19 * g), (x + 0.27 * g, y - 0.19 * g), (x + 0.27 * g, y + 0.19 * g), (x - 0.27 * g, y + 0.19 * g)], [(x - 0.27 * g, y - 0.09 * g), (x - 0.19 * g, y - 0.09 * g), (x - 0.19 * g, y + 0.09 * g), (x - 0.27 * g, y + 0.09 * g)], [(x + 0.27 * g, y - 0.09 * g), (x + 0.19 * g, y - 0.09 * g), (x + 0.19 * g, y + 0.09 * g), (x + 0.27 * g, y + 0.09 * g)]):
            k.put(pen(k, P, w, True), WHITE)
        k.put(pen(k, [(x, y - 0.19 * g), (x, y + 0.19 * g)], w) + pen(k, [(x + 0.06 * g * math.cos(TAU * i / 40), y + 0.06 * g * math.sin(TAU * i / 40)) for i in range(40)], w, True), WHITE)
        put(k.ell(x + 0.1 * g, y + 0.05 * g, 0.017 * g), WHITE)

    def park(x, y):
        for z in (0, 1):
            P = [(-0.32, 0.0), (-0.1, 0.05), (0.1, -0.05), (0.32, 0.0)]
            k.put(pen(k, [(x + (a if not z else b) * g, y + (b if not z else a) * g) for a, b in smooth(P, False, 10)], 0.05 * g), mix(kerb, "#E8C88A", 0.5))
        for r, c in ((0.105, kerb), (0.088, water), (0.05, kerb), (0.034, mix(water, WHITE, 0.3))):
            put(k.ell(x, y, r * g), c, r > 0.1)
        for i in range(5):
            a = -math.pi * (0.2 + 0.15 * i)
            k.put(pen(k, [(x + 0.07 * g * q * math.cos(a), y - 0.02 * g - 0.11 * g * math.sin(math.pi * min(1, q * 0.8)) * abs(math.sin(a))) for q in (z / 8 for z in range(9))], 0.008 * g), WHITE)
        for a, b in ((-0.24, -0.13), (0.23, -0.15), (-0.2, 0.27), (0.24, 0.25), (-0.12, -0.2)):
            tree(x + a * g, y + b * g, v(0.7, 0.95), "round" if name != "Desert" else "cactus")

    def play(x, y):                                                           # slide and swings on sand
        k.put(k.ell(x, y, 0.29 * g, 0.24 * g), mix("#F4DA9A", g1, 0.12))
        c = roofs[0]
        put(pen(k, [(x - 0.13 * g, y + 0.1 * g), (x - 0.13 * g, y - 0.12 * g)], 0.014 * g) + pen(k, [(x - 0.08 * g, y + 0.1 * g), (x - 0.08 * g, y - 0.12 * g)], 0.014 * g), roofs[2])
        for i in range(4):
            k.put(pen(k, [(x - 0.13 * g, y + (0.07 - 0.05 * i) * g), (x - 0.08 * g, y + (0.07 - 0.05 * i) * g)], 0.009 * g), roofs[2])
        put(pen(k, [(x + a * g, y + b * g) for a, b in smooth([(-0.085, -0.1), (0.0, -0.04), (0.06, 0.08), (0.12, 0.1)], False, 10)], 0.04 * g), c)
        put(pen(k, [(x + 0.08 * g, y + 0.02 * g), (x + 0.12 * g, y - 0.15 * g), (x + 0.24 * g, y - 0.15 * g), (x + 0.27 * g, y + 0.03 * g)], 0.012 * g), roofs[4])
        for a in (0.15, 0.21):
            k.put(pen(k, [(x + a * g, y - 0.15 * g), (x + a * g, y - 0.03 * g)], 0.004 * g), ink)
            put(B(x + a * g, y - 0.02 * g, 0.036 * g, 0.013 * g), roofs[1])

    def lotp(x, y):                                                           # parked cars
        R = k.box(x - 0.28 * g, y - 0.24 * g, x + 0.28 * g, y + 0.24 * g, 0.03 * g)
        k.put(_off(R, 0.02 * g * k.U, pc.JT_ROUND), kerb)
        k.put(R, road)
        for i in range(6):
            a = x - 0.24 * g + 0.096 * g * i
            for z in (-1, 1):
                k.put(k.poly([(a - 0.004 * g, y + z * 0.08 * g), (a + 0.004 * g, y + z * 0.08 * g), (a + 0.004 * g, y + z * 0.225 * g), (a - 0.004 * g, y + z * 0.225 * g)]), line)
                if i < 5 and rng.random() < 0.7:
                    car(a + 0.048 * g, y + z * 0.155 * g, math.pi / 2 * z, rng.choice(roofs), 0.78)

    def car(x, y, t, c, q=1.0, kind="car"):
        """A car seen from above, its nose along the angle t."""
        T = lambda pts: k.poly([(x + a * g * q, y + b * g * q) for a, b in _rot(pts, t)])
        Bx = lambda a, b, c_, d: T(smooth([(a, b), (c_, b), (c_, d), (a, d)], True, 1)) if False else T([(a + 0.008, b), (c_ - 0.008, b), (c_, b + 0.008), (c_, d - 0.008), (c_ - 0.008, d), (a + 0.008, d), (a, d - 0.008), (a, b + 0.008)])
        if name == "Night" and q == 1.0:                                      # headlights
            for z in (-0.02, 0.02):
                k.put(T([(0.07, z - 0.01), (0.24, z - 0.05), (0.24, z + 0.05), (0.07, z + 0.01)]), mix(road, "#FFE9A0", 0.28))
        k.put(T([(-0.078, -0.03), (0.08, -0.03), (0.08, 0.048), (-0.078, 0.048)]), shade(road, 0.35)) if kind == "car" else None
        if kind in ("bus", "truck"):
            L_ = 0.13
            put(Bx(-L_, -0.036, L_, 0.036), c)
            if kind == "bus":
                for i in range(6):
                    k.put(T([(-0.115 + 0.037 * i, -0.033), (-0.09 + 0.037 * i, -0.033), (-0.09 + 0.037 * i, 0.033), (-0.115 + 0.037 * i, 0.033)]), mix(c, WHITE, 0.45))
                k.put(T([(0.108, -0.03), (0.122, -0.027), (0.122, 0.027), (0.108, 0.03)]), glass)
            else:
                put(Bx(-L_, -0.038, 0.065, 0.038), WHITE if c != WHITE else roofs[0])
                k.put(T([(0.095, -0.029), (0.112, -0.026), (0.112, 0.026), (0.095, 0.029)]), glass)
                k.put(k.poly([(x + (a - 0.03) * g, y + b * g) for a, b in _star(0, 0, 0.02, 5, 0.5)]) if False else T([(p - 0.03, r_) for p, r_ in _star(0, 0, 0.022, 5, 0.5)]), c if c != WHITE else roofs[1])
            return
        put(Bx(-0.075, -0.034, 0.075, 0.034), c)
        k.put(T([(0.012, -0.027), (0.034, -0.03), (0.034, 0.03), (0.012, 0.027)]), glass)
        k.put(T([(-0.052, -0.027), (-0.036, -0.024), (-0.036, 0.024), (-0.052, 0.027)]), glass)
        k.put(T([(-0.034, -0.024), (0.01, -0.024), (0.01, 0.024), (-0.034, 0.024)]), mix(c, WHITE, 0.34))
        for z in (-0.024, 0.024):
            k.put(T([(0.066 + 0.006 * math.cos(TAU * i / 10), z + 0.007 * math.sin(TAU * i / 10)) for i in range(10)]), "#FFF6C0")
        if kind == "taxi":
            k.put(T([(-0.018, -0.012), (-0.006, -0.012), (-0.006, 0.012), (-0.018, 0.012)]), ink)
        elif kind == "police":
            k.put(T([(-0.018, -0.02), (-0.004, -0.02), (-0.004, 0.0), (-0.018, 0.0)]), "#E8304E")
            k.put(T([(-0.018, 0.0), (-0.004, 0.0), (-0.004, 0.02), (-0.018, 0.02)]), "#3F6FE0")
    # ------------------------------------------------ traffic: everybody keeps to the right
    busy = []
    for a, b in E:
        if rng.random() < 0.62:
            t = 0.0 if a[1] == b[1] else math.pi / 2
            for way in ((1, -1) if rng.random() < 0.35 else (rng.choice([1, -1]),)):
                p, q = N(*a), N(*b)
                u = v(0.36, 0.64)
                x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u
                w = rw * 0.25 * way
                x, y = x - w * math.sin(t), y + w * math.cos(t)
                kd = rng.choice(["car", "car", "car", "car", "taxi", "police", "bus", "truck"])
                if kd in ("bus", "truck") and (a in circ or b in circ):
                    kd = "car"
                busy.append((x, y))
                car(x, y, t if way > 0 else t + math.pi, {"taxi": "#FFD23F", "police": WHITE}.get(kd, rng.choice(roofs + [WHITE])), 1.0, kd)
    for q in circ:                                                            # islands in the roundabouts
        x, y = N(*q)
        put(k.ell(x, y, 0.125 * g), kerb, False)
        k.put(k.ell(x, y, 0.11 * g), green)
        for i in range(8):
            k.put(k.ell(x + 0.075 * g * math.cos(TAU * i / 8), y + 0.075 * g * math.sin(TAU * i / 8), 0.016 * g), roofs[i % 2 * 3])
        tree(x, y + 0.045 * g, 0.85, "round")
    # ------------------------------------------------ what stands in the blocks, from back to front
    last = []
    for j in range(ny):
        for i in range(nx):
            x, y = lot(i, j)
            if not (-g * 0.5 < x < X + g * 0.5 and -g * 0.5 < y < Y + g * 0.5):
                continue
            pool = ["houses", "houses", "block", "blocks", "shop", "pond", "field", "pitch", "park", "play", "cars", "wood", "hospital", "school", "homes"]
            what = rng.choice([p for p in pool if p not in last[-6:]])
            last.append(what)
            c = rng.sample(roofs, 4)
            wl = lambda z: mix(z, WHITE, 0.62)
            if what == "houses":
                house(x - 0.02 * g, y - 0.02 * g, 0.85, c[0], wl(c[1]))
                house(x + 0.13 * g, y + 0.25 * g, 0.85, c[1], wl(c[2]))
                tree(x - 0.2 * g, y + 0.24 * g, 0.9)
                tree(x - 0.08 * g, y + 0.28 * g, 0.7)
            elif what == "homes":
                for a, b, q_ in ((-0.16, -0.04, 0), (0.16, -0.04, 1), (-0.16, 0.25, 2), (0.16, 0.25, 3)):
                    house(x + a * g, y + b * g, 0.72, c[q_], wl(c[(q_ + 1) % 4]))
            elif what == "block":
                block(x - 0.06 * g, y + 0.22 * g, 1.1, c[0], 4, "mast")
                tree(x + 0.2 * g, y + 0.24 * g, 1.1)
                tree(x + 0.22 * g, y - 0.04 * g, 0.8)
            elif what == "blocks":
                block(x + 0.13 * g, y + 0.02 * g, 0.85, c[1], 3)
                block(x - 0.13 * g, y + 0.25 * g, 0.85, c[2], 4)
                tree(x + 0.18 * g, y + 0.26 * g, 0.95)
            elif what == "hospital":
                block(x, y + 0.2 * g, 1.35, mix(WHITE, water, 0.1), 3, "cross")
                tree(x - 0.26 * g, y + 0.24 * g, 0.8)
                tree(x + 0.26 * g, y + 0.24 * g, 0.8)
            elif what == "school":
                block(x, y + 0.16 * g, 1.4, c[1], 2, "clock")
                tree(x - 0.24 * g, y + 0.27 * g, 0.75)
                tree(x + 0.24 * g, y + 0.27 * g, 0.75)
            elif what == "shop":
                shop(x - 0.12 * g, y - 0.02 * g, 0.85, c[0])
                shop(x + 0.1 * g, y + 0.25 * g, 0.95, c[1])
                tree(x + 0.2 * g, y - 0.02 * g, 0.9)
                tree(x - 0.2 * g, y + 0.25 * g, 0.85)
            elif what == "pond":
                pond(x, y)
                tree(x + 0.25 * g, y - 0.18 * g, 0.8)
                tree(x - 0.26 * g, y + 0.28 * g, 0.85)
            elif what == "field":
                field(x, y)
            elif what == "pitch":
                pitch(x, y)
                for a in (-0.2, 0.0, 0.2):
                    tree(x + a * g, y - 0.235 * g, 0.55)
            elif what == "park":
                park(x, y)
            elif what == "play":
                play(x, y + 0.02 * g)
                tree(x - 0.25 * g, y - 0.15 * g, 0.8)
                tree(x + 0.02 * g, y - 0.18 * g, 0.75)
            elif what == "cars":
                lotp(x, y)
            else:
                P = [(a, b) for b in (-0.12, 0.0, 0.12, 0.25) for a in (-0.24, -0.08, 0.08, 0.24)]
                for q_, (a, b) in enumerate(P):
                    tree(x + (a + v(-0.025, 0.025) + (0.05 if (q_ // 4) % 2 else -0.02)) * g, y + (b + v(-0.015, 0.015)) * g, v(0.8, 1.05), "fir" if name != "Desert" and (i + j) % 2 else None)
    seal(doc, W, H)
    title = "%s Cartoon Town Map From Above With Roads, Cars, Houses, School, Park And Pond, Kids City Play Mat Illustration" % name
    return doc, _out("road_town", "%s Town Road Map" % name, title, ["Cartoon City Road Map", "Kids Play Mat Town", "Top View Town With Cars"], "Roads with roundabouts and zebra crossings run between houses, shops, parks and ponds; cars, buses and trucks are on their way.",
                     ["road map", "town", "city", "cars", "top view", "kids", "play mat", "traffic", "houses", "cartoon", "street", "school", "neighborhood"], [road, *roofs[:3]], g1)


STYLES = {"glow_hall": "Tunnel of light with a lone figure", "road_town": "Town road map from above"}
GENERATORS = {k: globals()[k] for k in STYLES}
del luminance, SUB
