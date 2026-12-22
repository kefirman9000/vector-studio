"""Halls of patterned arches (own designs). One engine draws them all: arches stand one behind the other in real
perspective, the floor may be level or climb, and in water everything is mirrored.
  arch_hall   - a checkered floor and a path of light down to a glowing door
  arch_stairs - stairs that climb through the arches to the moon or the sun
  arch_canal  - a canal through the arches, with reflections and a boat
  arch_view   - a few big arches that open on the sea, mountains, dunes or clouds
  arch_facade - a wall of arches seen straight on, with something else in every one
  arch_dither - the hall in a few inks, shaded with square pixels"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _out, _page, _rot
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen
from .geoart16 import _colors
from .geoart17 import _pixels
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC, _union
from .retro3d import seal

#        far wall, colours (the third is always light), light, ink
HALL = [("#FF7A4C", ["#1F2A6B", "#FFC23A", "#F7E9D7", "#E8386A", "#2FA6A0", "#7A3FB0"], "#FFF3C4", "#14122E"), ("#2B1C66", ["#FF5C8A", "#FFB03A", "#F4EAFB", "#5C6CFF", "#23C4B0", "#A83CC8"], "#B8F5E6", "#120A30"), ("#F6B8B0", ["#C8323C", "#17406D", "#FFF4E6", "#F29A2E", "#1F8A7A", "#6E2A5C"], "#FFE9A8", "#1E1426"),
        ("#0E5A5A", ["#F2B33A", "#E8543C", "#F9EBD2", "#1E8FA0", "#B8325A", "#0F2F4C"], "#FFE27A", "#081E22"), ("#F2C14E", ["#2A3F8C", "#E4572E", "#FFFFFF", "#17A398", "#8E2F6A", "#1C2442"], "#C6F1FF", "#141B34"), ("#D9C7F2", ["#4B2A8C", "#FF7BAC", "#FFF7FB", "#FFC857", "#3FA7D6", "#59CD90"], "#FFF6D6", "#1B1036"),
        ("#143642", ["#EC9A29", "#A8201A", "#F6EFDC", "#0F8B8D", "#DAD2A0", "#5C2A4D"], "#FFE8B0", "#0B1D24"), ("#FFD3E0", ["#FF477E", "#0A9396", "#FFFFFF", "#FF9F1C", "#5A189A", "#94D2BD"], "#FFF1C9", "#240B3A"), ("#0B132B", ["#3A86FF", "#FF006E", "#F1F5FF", "#FFBE0B", "#8338EC", "#06D6A0"], "#D6F6FF", "#050816"),
        ("#E9D8A6", ["#005F73", "#CA6702", "#FFF9EA", "#94A84B", "#9B2226", "#0A9396"], "#FFE5A0", "#0B1B22")]
KINDS = ["round", "pointed", "keyhole", "step", "scallop", "ogee", "hex", "circle"]
SHAPE = {"round": "Round", "pointed": "Pointed", "keyhole": "Horseshoe", "step": "Stepped", "scallop": "Scalloped", "ogee": "Curved Pointed", "hex": "Angled", "circle": "Moon Gate"}


def _opening(kind, w, h):
    """Half-width w, height h, standing on 0: points (x, height) from the left foot over the top to the right foot."""
    r = min(w * {"round": 1.0, "pointed": 1.35, "keyhole": 0.88, "step": 0.9, "scallop": 1.0, "ogee": 1.4, "hex": 0.75, "circle": 1.0}[kind], h * 0.62)
    y = h - r
    if kind == "pointed":
        L = [(-w * math.cos(math.pi / 2 * i / 24), y + r * (1 - (1 - i / 24) ** 1.8)) for i in range(25)]
    elif kind == "ogee":
        a, b, c, d = (-w, y), (-w, y + r * 0.78), (-w * 0.2, y + r * 0.56), (0, y + r)
        L = [tuple((1 - t) ** 3 * a[q] + 3 * t * (1 - t) ** 2 * b[q] + 3 * t * t * (1 - t) * c[q] + t ** 3 * d[q] for q in (0, 1)) for t in (i / 24 for i in range(25))]
    elif kind == "keyhole":
        L = [(-w * 0.74, y - r * 0.6)] + [(w * math.cos(t), y + r * math.sin(t)) for t in (math.pi + 0.72 - (math.pi / 2 + 0.72) * i / 30 for i in range(31))]
        return [(-w * 0.74, 0)] + L + [(-x, v) for x, v in L[::-1]] + [(w * 0.74, 0)]
    elif kind == "step":
        L = [(-w, y)]
        for i in range(4):
            a, b = i / 4, (i + 1) / 4
            L += [(-w * (1 - a * 0.7), y + r * b * 0.98), (-w * (1 - b * 0.7), y + r * b * 0.98)]
    elif kind == "scallop":
        L = []
        for i in range(49):
            t = math.pi / 2 * i / 48
            q = r * (0.87 + 0.13 * abs(math.sin(4.5 * t)))
            L.append((-w * q / r * math.cos(t), y + q * math.sin(t)))
        L[0] = (-w * 0.87, y)
        return [(-w * 0.87, 0)] + L + [(-x, v) for x, v in L[::-1]] + [(w * 0.87, 0)]
    elif kind == "hex":
        L = [(-w, y), (-w * 0.45, h)]
    elif kind == "circle":                                                    # a round gate that nearly touches the floor
        R = min(w * 1.12, h * 0.56)
        c = h - R
        t0 = math.asin(max(-1, min(1, -(c - h * 0.02) / R)))
        return [(R * math.cos(t), max(0, c + R * math.sin(t))) for t in (math.pi - t0 - (math.pi - 2 * t0) * i / 80 for i in range(81))]
    else:
        L = [(-w * math.cos(math.pi / 2 * i / 24), y + r * math.sin(math.pi / 2 * i / 24)) for i in range(25)]
    return [(-w, 0)] + L + [(-x, v) for x, v in L[::-1]] + [(w, 0)]


def _pattern(k, F, p, st, col, cy=0.0, reach=3.0):
    """Stripes, dots, checks and so on over the region F."""
    L = []
    if p == "rays":
        for z in range(24):
            a = z * TAU / 24
            L += k.poly([(0, cy), (3 * math.cos(a), cy + 3 * math.sin(a)), (3 * math.cos(a + TAU / 48), cy + 3 * math.sin(a + TAU / 48))])
    elif p in ("bars", "rows"):
        n = min(60, int(reach / st) + 1)
        for z in range(-n, n):
            L += k.poly(_rect(z * st, -reach, z * st + st / 2, reach) if p == "bars" else _rect(-reach, z * st, reach, z * st + st / 2))
    elif p == "zig":
        n = min(60, int(reach / st) + 1)
        for z in range(-n, n):
            up = [(v * st * 0.6, z * st + (st * 0.32 if v % 2 else 0)) for v in range(-int(n * 1.7), int(n * 1.7) + 1)]
            L += k.poly(up + [(x, y + st * 0.42) for x, y in up[::-1]])
    elif p in ("check", "dots", "tri", "scale"):
        q = st * 0.85
        n = min(40, int(reach / q) + 1)
        for z in range(-n, n):
            for v in range(-n, n):
                x, y = z * q, v * q
                if p == "check" and (z + v) % 2:
                    L += k.poly(_rect(x, y, x + q, y + q))
                elif p == "dots":
                    L += k.ell(x + q / 2 * (v % 2), y, q * 0.25)
                elif p == "tri":
                    L += k.poly([(x, y + q), (x + q, y + q), (x + q / 2, y + q * 0.1)])
                elif p == "scale" and v % 2 == 0:
                    L += k.poly([(x + q / 2 + q / 2 * math.cos(t), y + q * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))])
    if L:
        P = _clip(_union(L), F, AND)
        if P:
            k.put(P, col)


PATS = ["rays", "bars", "dots", "plain", "check", "rows", "zig", "tri", "scale", "plain"]


def _person(k, x, y, h, ink, coat, who="walk", way=1):
    """Someone small, seen from behind; y is the ground, h the height."""
    P = lambda pts: k.poly([(x + way * u * h, y - v * h) for u, v in pts])
    legs = P(_rect(-0.1, 0, -0.015, 0.42)) + P(_rect(0.015, 0, 0.1, 0.42)) if who != "walk" else P([(-0.09, 0.42), (0.0, 0.42), (-0.09, 0.0), (-0.17, 0.0)]) + P([(0.0, 0.42), (0.09, 0.42), (0.15, 0.02), (0.07, 0.0)])
    k.put(_union(legs), ink)
    k.put(P([(-0.1, 0.8), (0.1, 0.8), (0.17, 0.68), (0.2, 0.3), (-0.2, 0.3), (-0.17, 0.68)]), coat)
    k.put(k.ell(x, y - 0.9 * h, 0.082 * h, 0.1 * h), ink)
    if who == "hat":
        k.put(k.ell(x, y - 0.95 * h, 0.2 * h, 0.035 * h), ink)
        k.put(P([(-0.09, 0.95), (0.09, 0.95), (0.075, 1.07), (-0.075, 1.07)]), ink)
    if who == "umbrella":
        k.put(pen(k, [(x + way * 0.16 * h, y - 0.55 * h), (x + way * 0.16 * h, y - 1.2 * h)], 0.025 * h), ink)
        k.put(P([(0.16 + 0.42 * math.cos(math.pi * i / 20), 1.08 + 0.3 * math.sin(math.pi * i / 20)) for i in range(21)]), coat)
    if who == "dog":
        k.put(_union(P(_rect(0.36, 0.14, 0.62, 0.27)) + k.ell(x + way * 0.66 * h, y - 0.31 * h, 0.075 * h, 0.065 * h) + P(_rect(0.37, 0, 0.42, 0.16)) + P(_rect(0.56, 0, 0.61, 0.16)) + P([(0.36, 0.26), (0.28, 0.4), (0.31, 0.41), (0.42, 0.26)])), ink)
        k.put(pen(k, [(x + way * 0.18 * h, y - 0.42 * h), (x + way * 0.4 * h, y - 0.32 * h), (x + way * 0.6 * h, y - 0.27 * h)], 0.014 * h), ink)
    if who == "child":
        u = x + way * 0.36 * h
        k.put(k.poly([(u - 0.1 * h, y), (u + 0.1 * h, y), (u + 0.08 * h, y - 0.42 * h), (u - 0.08 * h, y - 0.42 * h)]), ink)
        k.put(k.ell(u, y - 0.5 * h, 0.07 * h, 0.08 * h), ink)
        k.put(pen(k, [(x + way * 0.15 * h, y - 0.6 * h), (x + way * 0.24 * h, y - 0.36 * h), (u, y - 0.34 * h)], 0.05 * h), ink)


WHO = {"walk": "Tiny Traveler", "hat": "Wanderer In A Hat", "umbrella": "Figure With Umbrella", "dog": "Person Walking A Dog", "child": "Parent And Child"}


def _scenery(k, D, kind, C, rng, hy, size, floor):
    """What lies behind the last arch. D: region, hy: horizon, size: half-width of the opening, floor: where the view ends."""
    glow, a, b, c, ink = C
    ys = [y for r in D for _, y in r]
    top_y = (min(ys) / SC - k.cy) / k.U
    warm = lambda z: int(z[1:3], 16) - int(z[5:7], 16) + 90 * luminance(z)
    b = max((a, b, c, "#FFB545"), key=warm)
    put = lambda P, col: (lambda Q: k.put(Q, col) if Q else None)(_clip(P, D, AND))
    box = lambda x0, y0, x1, y1: k.poly(_rect(x0, y0, x1, y1))
    big = size * 6
    night = kind in ("moon", "night")
    top, low = (mix(ink, b, 0.25), mix(ink, a, 0.55)) if night else (mix(c, WHITE, 0.25), glow)
    n = 40
    y0 = hy - size * 3.2
    k.put(D, top)
    for q in range(n):
        y = y0 + (hy - y0) * q / n
        put(box(-big, y, big, floor + 1), mix(top, low, ((q + 1) / n) ** 1.1))
    if kind == "glow":
        k.put(D, glow)
        for q in range(12):
            put(k.ell(0, hy - size * 0.25, size * (1.35 - q * 0.05)), mix(glow, WHITE, 0.06 * (q + 1)))
        return
    if night:
        for _ in range(60):
            x, y, r = rng.uniform(-1.3, 1.3) * size, hy - rng.uniform(0.1, 2.6) * size, size * rng.uniform(0.008, 0.02)
            put(k.ell(x, y, r), mix(glow, WHITE, 0.6))
        R = size * 0.52
        room = hy - top_y
        R = min(R, room * 0.36)
        x, y = size * rng.uniform(-0.15, 0.15), hy - room * 0.52
        for q in range(8):
            put(k.ell(x, y, R * (1.5 - q * 0.06)), mix(mix(top, low, 0.6), glow, 0.05 * (q + 1)))
        O = k.ell(x, y, R)
        put(O, glow)
        for u, v, r in ((-0.35, -0.2, 0.2), (0.25, 0.3, 0.26), (0.35, -0.4, 0.12), (-0.2, 0.45, 0.11), (0.0, -0.1, 0.09)):
            put(k.ell(x + u * R, y + v * R, r * R), mix(glow, a, 0.22))
    elif kind != "clouds":
        O = k.ell(size * rng.uniform(-0.25, 0.25), hy - size * (0.18 if kind == "sea" else 0.75), size * 0.42)
        put(O, mix(b, WHITE, 0.15))
    if kind == "sea":
        put(box(-big, hy, big, floor + 1), mix(c, ink, 0.12))
        for q in range(14):
            y = hy + (floor - hy) * ((q + 0.4) / 14) ** 1.4
            w = size * (0.42 - 0.18 * math.sin(q * 1.9)) * (0.8 + q / 20)
            put(box(-w, y, w, y + size * 0.012 * (1 + q * 0.25)), mix(b, WHITE, 0.3))
        s = size * 0.16
        x = size * rng.choice([-0.55, 0.55])
        put(k.poly([(x - s * 0.7, hy + s * 0.05), (x + s * 0.7, hy + s * 0.05), (x + s * 0.45, hy + s * 0.3), (x - s * 0.45, hy + s * 0.3)]), ink)
        put(k.poly([(x, hy), (x, hy - s * 1.4), (x + s * 0.7, hy)]), WHITE)
        put(k.poly([(x - s * 0.08, hy), (x - s * 0.08, hy - s * 1.1), (x - s * 0.55, hy)]), mix(WHITE, a, 0.3))
    elif kind in ("hills", "moon", "night", "dunes"):
        cols = [mix(low, a, 0.45), mix(a, c, 0.35), a] if not night else [mix(low, a, 0.4), mix(ink, a, 0.45), mix(ink, a, 0.2)]
        for q, col in enumerate(cols):
            ph, f = rng.uniform(0, TAU), 2.2 + q * 0.7
            base = hy + size * (q * 0.17 - 0.08)
            if kind == "hills" and q < 2:                                     # peaks with snow
                for z in range(-3, 4):
                    x, h, w = (z + rng.uniform(-0.2, 0.2)) * size * 0.62, size * rng.uniform(0.35, 0.8) * (1 - q * 0.35), size * 0.62
                    put(k.poly([(x - w, base + size), (x, base - h), (x + w, base + size)]), mix(col, ink, 0.05 * (z % 2)))
                    t = 0.3
                    put(k.poly([(x, base - h), (x + w * t * 0.6, base - h + (h + size) * t * 0.6), (x + w * t * 0.25, base - h + (h + size) * t * 0.42), (x, base - h + (h + size) * t * 0.62), (x - w * t * 0.3, base - h + (h + size) * t * 0.4), (x - w * t * 0.6, base - h + (h + size) * t * 0.6)]), mix(glow, WHITE, 0.6))
            else:
                e = lambda x: base - size * 0.13 * math.sin(f * x / size + ph) - size * 0.05 * math.sin(2.3 * f * x / size)
                put(k.poly([(x * size / 20, e(x * size / 20)) for x in range(-44, 45)] + [(big, floor + 1), (-big, floor + 1)]), col)
                if kind == "dunes":
                    put(k.poly([(x * size / 20, e(x * size / 20)) for x in range(-44, 45)] + [(x * size / 20, e(x * size / 20) + size * (0.1 + 0.09 * math.sin(f * x / 20 + ph + 1))) for x in range(44, -45, -1)]), mix(col, WHITE, 0.22))
        if kind == "dunes":
            for x, h in ((-0.62, 0.42), (0.66, 0.3)):
                x, h, y = x * size, h * size, hy + size * 0.34
                put(_union(pen(k, [(x, y), (x, y - h)], h * 0.2) + pen(k, [(x, y - h * 0.4), (x + h * 0.3, y - h * 0.42), (x + h * 0.3, y - h * 0.75)], h * 0.13) + pen(k, [(x, y - h * 0.3), (x - h * 0.28, y - h * 0.32), (x - h * 0.28, y - h * 0.58)], h * 0.13)), mix(ink, c, 0.35))
    if kind == "clouds":
        for q in range(9):
            x, y, s = size * rng.uniform(-1.1, 1.1), hy - size * (1.9 - q * 0.27), size * (0.16 + q * 0.022)
            col = mix(mix(glow, a, 0.18), WHITE, 0.4 + 0.06 * q)
            put(_union(k.ell(x, y, s) + k.ell(x + s * 1.1, y + s * 0.25, s * 0.75) + k.ell(x - s * 1.15, y + s * 0.3, s * 0.7) + k.box(x - s * 1.8, y + s * 0.2, x + s * 1.8, y + s, s * 0.39)), col)


VIEWS = {"glow": "Glowing Door", "sea": "Sunset Sea", "hills": "Snowy Mountains", "dunes": "Desert Dunes", "moon": "Full Moon Night", "night": "Starry Sky", "clouds": "Sky Full Of Clouds"}


def _hall(rng, W, H, sets, floor, kinds, views, name, counts=(7, 8, 9), depth=(0.74, 0.78), climb=0.0, dither=None):
    sky, cols, glow, ink = _colors(rng, sets)
    doc = Doc(W, H, sky)
    doc.layer("Hall")
    page = _page(W, H)
    m = min(W, H)
    X, Y = W / m, H / m
    k = Kit(doc, "Hall", ink)
    vy = Y * (rng.uniform(0.54, 0.6) if not climb else rng.uniform(0.6, 0.64))    # eye height
    k.frame(W / 2, vy * m, m, page)
    q, n = rng.choice(depth), rng.choice(counts)
    kind = rng.choice(kinds)
    second = rng.choice([z for z in kinds if z != kind]) if len(kinds) > 1 and rng.random() < 0.22 else None    # two shapes taking turns
    w0, f0 = max(X * 0.62, 0.5), (Y - vy) * 1.12                              # the first arch reaches just past the page
    if X / Y > 1.4:
        w0 = X * 0.56
    top0 = f0 + vy * 1.1
    K = climb * vy
    at = lambda x, h, s: (x * s, (f0 - h) * s - K * (1 - s))
    who, view = rng.choice(list(WHO)), rng.choice(views)
    c = cols[:]
    rng.shuffle(c)
    pats = PATS[:]
    rng.shuffle(pats)
    deep = rng.random() < 0.5                                                 # dark or bright inner walls
    band = rng.choice([0.45, 0.6])
    pix = None
    if dither:
        k0 = Kit(doc, "Hall", ink)
        k0.frame(0, 0, m, page)
        p = 1 / rng.choice([150, 190])
        cx, cy = X / 2, vy

        def pix(P, two, f):
            P = _clip(P, page, AND)
            if P:
                _pixels(k0, P, lambda x, y: f(x - cx, y - cy), two, p)

    def shape(i, s, sign=1):
        z = second if second and i % 2 else kind
        return k.poly([at(x, sign * h, s) for x, h in _opening(z, w0, top0)])

    def walls(sign, tone, clip):
        """All arches from the first to the last; sign -1 is the mirror image in the water."""
        A = _clip(k.poly(_rect(-X, -Y * 1.3, X, Y * 1.3)), clip, AND)
        for i in range(n):
            s, s2 = q ** i, q ** (i + band)
            F = _clip(A, shape(i, s, sign), AND) if i else A
            B = _clip(shape(i, s2, sign), F, AND)
            if not F:
                return
            col, col2, col3, col4 = (tone(c[(i + z) % 6]) for z in (0, 2, 3, 4))
            if pix:
                a, b = cols[i % len(cols)], cols[(i + 1) % len(cols)]
                pix(F, [a, b], lambda x, y: 1.15 - 0.95 * math.hypot(x / w0, y / top0) / s)
            else:
                k.put(F, col)
                _pattern(k, F, pats[i % 10], 0.115 * s, col2, -(top0 - f0) * s2 * 0.3 - K * (1 - s2), 1.6 * s + 0.05)
            if B:
                O = _clip(_clip(_off(B, 0.026 * s * m, pc.JT_MITER), shape(i, s2, sign), SUB), F, AND)
                if O:
                    k.put(O, col3 if not pix else ink)
                if pix:
                    pix(B, [ink, b], lambda x, y: 0.12 + 0.75 * abs(x) / (w0 * s2) - 0.2 * y)
                else:
                    k.put(B, mix(col, ink, 0.55) if deep else mix(col4, ink, 0.14))
    same = lambda z: z
    walls(1, same, page)
    s = q ** (n - 1 + band + 0.45)                                            # the door at the end
    D = shape(0, s)
    fy = at(0, 0, s)[1]
    k.put(_clip(_off(D, 0.05 * s * m + 0.004 * m, pc.JT_MITER), page, AND), c[(n + 1) % 6] if not pix else ink)
    C5 = (glow, c[3], c[1] if luminance(c[1]) > 0.2 else c[4], c[4], ink)
    _scenery(k, D, view, C5, rng, -K * (1 - s) if not climb else fy - (top0 * s) * 0.3, w0 * s, fy)
    # ------------------------------------------------------------ the floor
    S1 = 3.0
    lane = lambda e0, a, b: k.poly([at(-w0 * e0, 0, a), at(w0 * e0, 0, a), at(w0 * e0, 0, b), at(-w0 * e0, 0, b)])
    rows = lambda cnt: [s * (S1 / s) ** (j / cnt) for j in range(cnt + 1)]
    G = lane(1.0, s, S1)
    look = floor
    lights = [z for z in cols if luminance(z) > 0.6] or [cols[2]]
    darks = [z for z in cols + [ink] if luminance(z) < 0.35] or [ink]
    fa, fb = rng.choice(darks), rng.choice(lights)
    if look == "tiles":
        look = rng.choice(["check", "check", "long", "diamond", "planks"])
    if look in ("check", "long", "diamond", "planks"):
        k.put(G, fa)
        R = rows(26)
        N = 8
        for j in range(26):
            a, b = R[j], R[j + 1]
            if look == "planks":
                for i in range(-N, N):
                    if i % 2:
                        k.put(k.poly([at(i / N * w0, 0, a), at((i + 1) / N * w0, 0, a), at((i + 1) / N * w0, 0, b), at(i / N * w0, 0, b)]), mix(fa, fb, 0.22))
                break
            for i in range(-N, N):
                if look == "diamond":
                    z = math.sqrt(a * b)
                    k.put(k.poly([at((i + 0.5) / N * w0, 0, a), at((i + 1) / N * w0, 0, z), at((i + 0.5) / N * w0, 0, b), at(i / N * w0, 0, z)]), fb)
                elif (i + (j // 2 if look == "long" else j)) % 2:
                    k.put(k.poly([at(i / N * w0, 0, a), at((i + 1) / N * w0, 0, a), at((i + 1) / N * w0, 0, b), at(i / N * w0, 0, b)]), fb)
        wide = 0.3                                                            # a path of light, or a carpet
        lit = glow if view == "glow" or rng.random() < 0.5 else c[1]
        k.put(k.poly([at(-w0 * (wide + 0.03), 0, s), at(w0 * (wide + 0.03), 0, s), at(w0 * (wide + 0.03), 0, S1), at(-w0 * (wide + 0.03), 0, S1)]), c[3])
        if pix:
            pix(k.poly([at(-w0 * wide, 0, s), at(w0 * wide, 0, s), at(w0 * wide, 0, S1), at(-w0 * wide, 0, S1)]), [glow, c[1]], lambda x, y: (y - fy) / (Y - vy) * 0.85)
        else:
            k.put(k.poly([at(-w0 * wide, 0, s), at(w0 * wide, 0, s), at(w0 * wide, 0, S1), at(-w0 * wide, 0, S1)]), lit)
            for j in range(1, 26, 2):
                k.put(k.poly([at(-w0 * wide, 0, R[j]), at(w0 * wide, 0, R[j]), at(w0 * wide, 0, R[j + 1]), at(-w0 * wide, 0, R[j + 1])]), mix(lit, WHITE if lit == glow else ink, 0.4 if lit == glow else 0.16))
    elif look == "stairs":
        k.put(G, mix(fa, ink, 0.4))
        N = rng.choice([16, 20, 24])
        d1 = 1 / s
        rise = K / N * (d1 - 1) if K else 0
        ca, cb = fb, rng.choice([z for z in cols if z not in (fb, fa)])
        rail = 0.72
        for j in range(N, -4, -1):                                            # from the top down; each step: the front, then the tread
            z0, z1 = 1 + (d1 - 1) * j / N, 1 + (d1 - 1) * (j + 1) / N
            if z0 <= 0.3:
                continue
            h0_, h1_ = K * (z0 - 1) + 0.0, K * (z1 - 1)
            flat = lambda x, h, z: (x / z, (f0 - h) / z)
            for z in (-1, 1):
                k.put(k.poly([flat(z * w0 * rail, h0_, z0), flat(z * w0, h0_, z0), flat(z * w0, h1_, z0), flat(z * w0 * rail, h1_, z0)]), mix(fa, ink, 0.25 if j % 2 else 0.1))
            k.put(k.poly([flat(-w0 * rail, h0_, z0), flat(w0 * rail, h0_, z0), flat(w0 * rail, h1_, z0), flat(-w0 * rail, h1_, z0)]), mix(ca if j % 2 else cb, ink, 0.12))
            for u in range(-3, 4):                                            # small tiles on the front of a step
                x, e = u * w0 * rail / 3.6, w0 * rail / 11
                hm = (h0_ + h1_) / 2
                k.put(k.poly([flat(x - e, hm, z0), flat(x, h0_ + (h1_ - h0_) * 0.14, z0), flat(x + e, hm, z0), flat(x, h0_ + (h1_ - h0_) * 0.86, z0)]), cb if j % 2 else ca)
            if h1_ < f0:
                k.put(k.poly([flat(-w0, h1_, z0), flat(w0, h1_, z0), flat(w0, h1_, z1), flat(-w0, h1_, z1)]), mix(glow, WHITE, 0.25))
            else:
                e = 0.012
                k.put(k.poly([flat(-w0 * rail, h1_ - e, z0), flat(w0 * rail, h1_ - e, z0), flat(w0 * rail, h1_, z0), flat(-w0 * rail, h1_, z0)]), mix(glow, WHITE, 0.25))
        del rise
    elif look == "water":
        wc = mix(c[4], ink, 0.35)
        k.put(G, wc)
        walls(-1, lambda z: mix(mix(z, wc, 0.42), ink, 0.12), G)
        M = _clip(shape(0, s, -1), G, AND)
        if M:
            k.put(M, mix(mix(glow, c[1], 0.3), wc, 0.2))
        for j in range(46):                                                   # light on the water: thin lenses that grow towards us
            z = s * (S1 / s) ** rng.uniform(0.02, 0.8)
            x = rng.uniform(-0.9, 0.9)
            w, h = rng.uniform(0.05, 0.2) * w0, 0.012 * z
            if abs(x) < 0.32:
                col = mix(glow, WHITE, 0.3)
            else:
                col = mix(mix(c[j % 6], WHITE, 0.25), wc, 0.25)
            u, v = at(x * w0, 0, z)
            w *= z
            P = _clip(k.poly([(u - w, v)] + [(u - w * math.cos(math.pi * t / 12), v - h * math.sin(math.pi * t / 12)) for t in range(13)] + [(u + w * math.cos(math.pi * t / 12), v + h * math.sin(math.pi * t / 12)) for t in range(13)]), G, AND)
            if P:
                k.put(P, col)
        for z in (-1, 1):                                                     # a quay on either side
            k.put(k.poly([at(z * w0 * 0.86, 0, s), at(z * w0 * 1.02, 0, s), at(z * w0 * 1.02, 0, S1), at(z * w0 * 0.86, 0, S1)]), fb)
            k.put(k.poly([at(z * w0 * 0.86, 0, s), at(z * w0 * 0.86, 0, S1), at(z * w0 * 0.86, -0.05, S1), at(z * w0 * 0.86, -0.05, s)]), mix(fb, ink, 0.4))
            R = rows(24)
            for j in range(0, 24, 2):
                k.put(k.poly([at(z * w0 * 0.86, 0, R[j]), at(z * w0 * 1.02, 0, R[j]), at(z * w0 * 1.02, 0, R[j + 1]), at(z * w0 * 0.86, 0, R[j + 1])]), mix(fb, fa, 0.5))

    # ------------------------------------------------------------ things along the way
    def thing(what, side, e, zc):
        x, y = at(side * w0 * (0.72 if look != "water" else 0.94), 0, e)
        if look == "stairs":
            y = (f0 - K * (1 / e - 1)) * e - 0.004
            x = side * w0 * 0.86 * e
        r = 0.078 * e * (0.8 if look in ("water", "stairs") else 1)
        a, b = c[zc % 6], c[(zc + 1) % 6]
        light = lambda O, d=0.42: (lambda Q: k.put(Q, mix(a, ink, d)) if Q else None)(_clip(O, k.ell(x - side * r * 0.5, y - r * 1.15, r * 1.3), SUB))
        if look != "stairs":
            k.put(k.ell(x, y, r * 1.25, r * 0.28), mix(fa, ink, 0.55))
        if what == "ball":
            O = k.ell(x, y - r * 0.95, r)
            k.put(O, a)
            for v in (-3, -1, 1, 3):
                Q = _clip(O, k.poly(_rect(x - r, y - r * 0.95 + v * r * 0.28 - r * 0.14, x + r, y - r * 0.95 + v * r * 0.28 + r * 0.14)), AND)
                if Q:
                    k.put(Q, b)
            k.put(_clip(_clip(O, k.ell(x - side * r * 0.5, y - r * 1.15, r * 1.3), SUB), O, AND), mix(a, ink, 0.6))
        elif what in ("plant", "palm"):
            leaf = [z for z in cols if z in ("#2FA6A0", "#23C4B0", "#1F8A7A", "#1E8FA0", "#17A398", "#59CD90", "#0F8B8D", "#0A9396", "#06D6A0", "#94A84B")] or [c[4]]
            leaf = leaf[0]
            up = 1.0 if what == "plant" else 2.6
            if what == "palm":
                k.put(pen(k, [(x, y - r), (x + side * r * 0.12, y - r * 2), (x, y - r * 2.9)], r * 0.22), mix(c[1], ink, 0.45))
            for v in range(-3, 4):
                t0 = v * (0.36 if what == "plant" else 0.55)
                L = r * (2.5 if what == "plant" else 1.9)
                bend = 0.0 if what == "plant" else 0.5 * v / 3
                P = []
                for z in (1, -1):
                    for i in (range(13) if z > 0 else range(12, -1, -1)):
                        t = i / 12
                        ang = t0 + bend * t
                        P.append((x + L * t * math.sin(ang) + z * 0.24 * r * math.sin(math.pi * t) * math.cos(ang), y - r * up - (0.0 if what == "plant" else r * 0.2) - L * t * math.cos(ang) + z * 0.24 * r * math.sin(math.pi * t) * math.sin(ang)))
                k.put(k.poly(P), leaf if v % 2 else mix(leaf, ink, 0.35))
            k.put(k.poly([(x - r * 0.75, y - r * 1.1), (x + r * 0.75, y - r * 1.1), (x + r * 0.55, y + r * 0.1), (x - r * 0.55, y + r * 0.1)]), a)
            k.put(k.poly([(x, y - r * 1.1), (x + side * r * 0.75, y - r * 1.1), (x + side * r * 0.55, y + r * 0.1), (x, y + r * 0.1)]), mix(a, ink, 0.3))
        elif what == "cone":
            k.put(k.poly([(x - r, y), (x + r, y), (x, y - r * 2.8)]), a)
            k.put(k.poly([(x, y), (x + side * r, y), (x, y - r * 2.8)]), mix(a, ink, 0.38))
        elif what == "vase":
            V = [(0.42, 0), (0.8, 0.5), (0.95, 1.1), (0.7, 1.7), (0.34, 2.0), (0.32, 2.35), (0.55, 2.55)]
            from .geoart14 import smooth
            V = smooth(V, False, 6)
            O = k.poly([(x - u * r, y - v * r) for u, v in V] + [(x + u * r, y - v * r) for u, v in V[::-1]])
            k.put(O, a)
            for v in (0.75, 1.25):
                k.put(_clip(O, k.poly(_rect(x - r, y - (v + 0.26) * r, x + r, y - v * r)), AND), b)
            k.put(_clip(O, k.poly(_rect(x + (r * 0.25 if side > 0 else -r), y - 3 * r, x + (r if side > 0 else -r * 0.25), y)), AND), mix(a, ink, 0.45))
        elif what == "lamp":
            k.put(pen(k, [(x, y), (x, y - r * 4.2)], r * 0.12), ink)
            k.put(k.ell(x, y, r * 0.5, r * 0.12), ink)
            for z in range(6):
                k.put(k.ell(x, y - r * 4.6, r * (0.95 - z * 0.05)), mix(mix(glow, a, 0.5), glow, z / 5)) if z == 5 else None
            k.put(k.ell(x, y - r * 4.6, r * 0.55), mix(glow, WHITE, 0.5))
        elif what == "cubes":
            for j, (z, u) in enumerate(((1.0, 0), (0.66, 1.3))):
                w, y1 = r * z * 0.8, y - u * r
                k.put(k.poly([(x - w, y1), (x, y1 + w * 0.35), (x, y1 + w * 0.35 - w * 1.5), (x - w, y1 - w * 1.5)]), (a, b)[j])
                k.put(k.poly([(x + w, y1), (x, y1 + w * 0.35), (x, y1 + w * 0.35 - w * 1.5), (x + w, y1 - w * 1.5)]), mix((a, b)[j], ink, 0.4))
                k.put(k.poly([(x - w, y1 - w * 1.5), (x, y1 - w * 1.15), (x + w, y1 - w * 1.5), (x, y1 - w * 1.85)]), mix((a, b)[j], WHITE, 0.45))
        elif what == "column":
            h = r * 4.4
            for z in (0, 1):
                k.put(k.poly(_rect(x - r * 0.75, y - z * h - r * 0.26, x + r * 0.75, y - z * h)), a)
            k.put(k.poly(_rect(x - r * 0.5, y - h, x + r * 0.5, y - r * 0.26)), b)
            for z in range(3):
                k.put(k.poly(_rect(x - r * 0.4 + z * r * 0.32, y - h, x - r * 0.28 + z * r * 0.32, y - r * 0.26)), mix(b, ink, 0.4))
            O = k.ell(x, y - h - r * 0.26 - r * 0.55, r * 0.55)
            k.put(O, a)
            light(O) if False else None
    if look == "stairs":
        what = rng.sample(["ball", "plant", "vase", "lamp", "cone"], 2)
        spots = (0.46, 0.62, 0.86)
    elif look == "water":
        what = rng.sample(["plant", "lamp", "ball", "vase", "palm"], 2)
        spots = (0.4, 0.58, 0.88)
    else:
        what = rng.sample(["ball", "plant", "cone", "vase", "lamp", "cubes", "column", "palm"], 3)
        spots = (0.42, 0.6, 0.86) if n > 6 else (0.5, 0.86)
    for j, e in enumerate(spots):
        if e < s * 1.25:
            continue
        for side in (-1, 1):
            thing(what[j % len(what)], side, e, j)
    coat = rng.choice([ink, c[3] if luminance(c[3]) < 0.4 else ink, "#C8202F" if view != "glow" else ink])
    fs = top0 * s * 0.38
    if look == "water":
        x, y = 0, at(0, 0, s * rng.uniform(1.9, 2.3))[1]
        b = fs * 1.5
        k.put(k.ell(x, y + b * 0.16, b * 0.85, b * 0.06), mix(ink, c[4], 0.3))
        _person(k, x - b * 0.12, y + b * 0.02, fs * 1.0, ink, coat, "hat")
        k.put(k.poly([(x - b, y - b * 0.2), (x - b * 0.72, y), (x + b * 0.72, y), (x + b, y - b * 0.2), (x + b * 0.66, y + b * 0.16), (x - b * 0.66, y + b * 0.16)]), ink)
        k.put(k.poly([(x - b * 0.8, y + b * 0.03), (x + b * 0.8, y + b * 0.03), (x + b * 0.77, y + b * 0.07), (x - b * 0.77, y + b * 0.07)]), c[1])
        k.put(pen(k, [(x + b * 0.0, y - fs * 0.95), (x + b * 0.5, y + b * 0.3)], fs * 0.03), ink)
    elif look == "stairs":
        z = 1 + (1 / s - 1) * rng.choice([0.45, 0.6])
        y = (f0 - K * (z - 1)) / z
        _person(k, 0, y, max(fs, 0.1), ink, coat, rng.choice(["walk", "hat", "umbrella"]))
    else:
        e = s * 1.35
        y = at(0, 0, e)[1]
        shade = mix(glow, ink, 0.35)
        if not pix:
            k.put(k.poly([(-fs * 0.1, y), (fs * 0.1, y), (fs * 0.42, y + fs * 0.8), (fs * 0.14, y + fs * 0.8)]), shade)
        _person(k, 0, y, fs, ink, coat, who)
    seal(doc, W, H)
    return doc, dict(kind=SHAPE[kind], who=WHO[who], view=VIEWS[view], v=view, cols=cols + [glow], sky=sky)


TAGS = ["arches", "corridor", "perspective", "surreal", "architecture", "symmetry", "dream", "portal", "tunnel", "journey"]


def arch_hall(rng, W, H, pal=None):
    d, o = _hall(rng, W, H, HALL, "tiles", KINDS, ["glow", "glow", "glow", "moon", "clouds", "sea"], "hall")
    title = f"Hall Of {o['kind']} Arches Leading To A {o['view']}, Patterned Walls, Tiled Floor And {o['who']}, Surreal Symmetrical Perspective, Bold Colorful Geometric Illustration"
    return d, _out("arch_hall", "Hall Of Arches", title, ["Hall Of Patterned Arches", "Surreal Arch Corridor", f"Arches And {o['view']}"], "Patterned arches stand one behind the other and lead over a tiled floor to the light at the end.",
                   TAGS + ["checkered floor", "door", "light"], o["cols"], o["sky"])


def arch_stairs(rng, W, H, pal=None):
    d, o = _hall(rng, W, H, HALL, "stairs", KINDS[:-1], ["moon", "night", "glow", "clouds"], "stairs", (6, 7, 8), (0.76, 0.8), 0.5)
    title = f"Stairs Climbing Through {o['kind']} Arches To A {o['view']}, Tiled Steps And Small Figure, Surreal Dream Architecture, Bold Colorful Geometric Illustration"
    return d, _out("arch_stairs", "Stairs Through Arches", title, ["Stairway Through Arches", "Surreal Stairs To The Sky", f"Steps To A {o['view']}"], "Tiled stairs climb through a row of patterned arches towards the sky.",
                   TAGS + ["stairs", "steps", "staircase", "climb", "success", "goal", "moon" if o["v"] in ("moon", "night") else "sky"], o["cols"], o["sky"])


def arch_canal(rng, W, H, pal=None):
    d, o = _hall(rng, W, H, HALL, "water", [z for z in KINDS if z not in ("circle",)], ["sea", "moon", "glow", "hills"], "canal", (5, 6, 7), (0.74, 0.78))
    title = f"Canal Under {o['kind']} Arches With Reflections In The Water, Boat Floating Towards A {o['view']}, Surreal Dream Architecture, Bold Colorful Geometric Illustration"
    return d, _out("arch_canal", "Canal Under Arches", title, ["Canal Under Patterned Arches", "Boat And Reflections", "Surreal Water Tunnel"], "A boat floats down a canal under patterned arches that are mirrored in the water.",
                   TAGS + ["canal", "water", "boat", "reflection", "gondola", "calm", "travel"], o["cols"], o["sky"])


def arch_view(rng, W, H, pal=None):
    d, o = _hall(rng, W, H, HALL, "tiles", KINDS, ["sea", "hills", "dunes", "moon", "clouds"], "view", (3, 4), (0.74, 0.78))
    title = f"{o['kind']} Arches Opening On A {o['view']}, Patterned Terrace With Tiled Floor And {o['who']}, Surreal Travel Poster, Bold Colorful Geometric Landscape Illustration"
    return d, _out("arch_view", "Arches With A View", title, [f"Arches Opening On {o['view']}", "Surreal Terrace View", "Archway Landscape"], "A few big patterned arches frame a wide landscape at the end of a tiled terrace.",
                   TAGS + ["landscape", "view", "travel", "terrace", "poster", "vacation"] + o["view"].lower().split()[-1:], o["cols"], o["sky"])


#        paper, inks, light, dark
RISO = [("#F4ECD8", ["#FF5A36", "#F4ECD8", "#2A45C8", "#FFB52E", "#F4ECD8", "#FF5A36"], "#FFF6DC", "#1A1B4B"), ("#FCEFF3", ["#FF3D8B", "#FCEFF3", "#5B2BFF", "#FFC400", "#FCEFF3", "#00B8D9"], "#FFFFFF", "#1C0B45"), ("#EFF3E4", ["#0F9D6A", "#EFF3E4", "#FF7A45", "#F2E34C", "#EFF3E4", "#0B6E8C"], "#FBFFE8", "#072B25"),
        ("#0D0D14", ["#FF3D6E", "#0D0D14", "#FFD23F", "#7A3CFF", "#0D0D14", "#2DE2E6"], "#FFF4D6", "#0D0D14"), ("#F6EBDD", ["#E0432B", "#F6EBDD", "#17171C", "#E0432B", "#F6EBDD", "#E0A12B"], "#FFFBF0", "#17171C"), ("#DCE9FF", ["#2A3CFF", "#DCE9FF", "#FF6AD5", "#2A3CFF", "#DCE9FF", "#38E0A6"], "#FFFFFF", "#0A0F4A")]


def arch_dither(rng, W, H, pal=None):
    d, o = _hall(rng, W, H, RISO, "tiles", KINDS, ["glow", "glow", "moon", "sea"], "dither", (5, 6, 7, 8), (0.72, 0.77), 0.0, True)
    title = f"{o['kind']} Arch Tunnel In Pixel Dither Shading, {o['who']} Walking To A {o['view']}, Limited Color Riso Print Style, Retro Computer Graphic Perspective Illustration"
    return d, _out("arch_dither", "Dithered Arch Tunnel", title, ["Dithered Arch Tunnel", "Pixel Shaded Corridor", "Riso Style Archway"], "A tunnel of arches in a few flat inks, shaded with square pixels.",
                   TAGS + ["dither", "pixel", "riso", "retro computer", "bitmap"], o["cols"], o["sky"])


# ---------------------------------------------------------------- a wall of arches
def arch_facade(rng, W, H, pal=None):
    sky, cols, glow, ink = _colors(rng, HALL)
    doc = Doc(W, H, sky)
    doc.layer("Wall")
    page = _page(W, H)
    m = min(W, H)
    X, Y = W / m, H / m
    k = Kit(doc, "Wall", ink)
    n = rng.choice([3, 4, 5])
    u = 1 / n / 1.0
    nx, ny = max(2, round(X / u)), max(2, round(Y / (u * 1.25)))
    cw, ch = X / nx, Y / ny
    used = {}
    cells = []
    for j in range(ny):
        for i in range(nx):
            if (i, j) in used:
                continue
            big = i + 1 < nx and j + 1 < ny and (i + 1, j) not in used and rng.random() < 0.2
            tall = not big and j + 1 < ny and rng.random() < 0.16
            a, b = (2, 2) if big else (1, 2) if tall else (1, 1)
            for x in range(a):
                for y in range(b):
                    used[i + x, j + y] = 1
            cells.append((i, j, a, b))
    todo, scenes, kinds, last = [], [], [], None
    pats = [z for z in PATS if z != "rays"]
    for z, (i, j, a, b) in enumerate(cells):
        col = rng.choice([q for q in cols if q != last])
        last = col
        lum = luminance(col)
        x0, y0, w, h = i * cw, j * ch, a * cw, b * ch
        k.frame((x0 + w / 2) * m, (y0 + h) * m, m, page)
        R = k.poly(_rect(-w / 2 - 0.001, -h - 0.001, w / 2 + 0.001, 0.001))
        k.put(R, col)
        other = max([q for q in cols if q != col], key=lambda q: abs(luminance(q) - lum) * rng.uniform(0.5, 1))
        if rng.random() < 0.55:
            _pattern(k, R, rng.choice(pats), min(w, h) * rng.choice([0.12, 0.17]), mix(col, other, rng.choice([0.35, 1.0])), 0, max(w, h) * 1.1)
        if not kinds:
            kinds = rng.sample(KINDS, len(KINDS))
        kind = kinds.pop()
        ow, oh = w * 0.36, h * 0.8
        O = k.poly([(x, -h * 0.06 - v) for x, v in _opening(kind, ow, oh)])
        k.put(_off(O, 0.03 * min(w, h) * m, pc.JT_ROUND if kind in ("scallop", "circle") else pc.JT_MITER), other)
        side = 1 if i < nx / 2 else -1
        k.put(O, mix(col, ink, 0.62))                                         # thickness of the wall
        In = _clip(O, [[(int(x + side * 0.1 * w * m * SC * 0.7), int(y - 0.035 * h * m * SC)) for x, y in r] for r in O], AND)
        if not In:
            continue
        if not scenes:
            scenes = rng.sample(["sea", "hills", "dunes", "moon", "clouds", "night", "stairs", "plant", "ball", "cat", "person", "tunnel", "lamp"], 13)
        sc = scenes.pop()
        fl = -h * 0.06 - 0.035 * h
        c = [q for q in cols if q != col]
        rng.shuffle(c)
        cx = side * 0.035 * w
        put = lambda P, q: (lambda Q: k.put(Q, q) if Q else None)(_clip(P, In, AND))
        S = min(ow, oh * 0.6)
        if sc in VIEWS:
            _scenery(k, In, sc, (glow, c[0], c[1] if luminance(c[1]) > 0.2 else glow, c[2], ink), rng, fl - oh * 0.3, S, fl)
        else:
            bgc = c[0] if sc != "lamp" else mix(ink, c[0], 0.35)
            k.put(In, bgc)
            fc = c[1] if abs(luminance(c[1]) - luminance(bgc)) > 0.12 else mix(bgc, ink, 0.4)
            put(k.poly(_rect(-w, fl - oh * 0.14, w, 0)), fc)
            y = fl - oh * 0.06
            if sc == "stairs":
                N = 7
                for q in range(N):
                    a0, a1 = q / N, (q + 1) / N
                    put(k.poly(_rect(-S * 1.2 + 2.2 * S * a0, y - oh * 0.72 * a1, S * 2, y + oh * 0.2)), c[2] if q % 2 else mix(c[2], ink, 0.22))
                    put(k.poly(_rect(-S * 1.2 + 2.2 * S * a0, y - oh * 0.72 * a1, -S * 1.2 + 2.2 * S * a1 + 0.002, y - oh * 0.72 * a1 + oh * 0.018)), mix(glow, WHITE, 0.3))
                O2 = -S * 1.2 + 2.2 * S * 2.5 / N
                _person(k, O2, y - oh * 0.72 * 3 / N, oh * 0.24, ink, c[3], "walk")
            elif sc == "plant":
                r = S * 0.34
                for v in range(-3, 4):
                    t0 = v * 0.34
                    L = r * 3.6 * (1 - abs(v) * 0.05)
                    P = [(cx + L * t * math.sin(t0) + z_ * 0.3 * r * math.sin(math.pi * t) * math.cos(t0), y - r * 1.0 - L * t * math.cos(t0) + z_ * 0.3 * r * math.sin(math.pi * t) * math.sin(t0)) for z_ in (1, -1) for t in ([q / 12 for q in range(13)] if z_ > 0 else [1 - q / 12 for q in range(13)])]
                    put(k.poly(P), ("#1F9E78", "#14735C")[v % 2])
                put(k.poly([(cx - r, y - r * 1.2), (cx + r, y - r * 1.2), (cx + r * 0.7, y + r * 0.1), (cx - r * 0.7, y + r * 0.1)]), c[3])
                put(k.poly([(cx, y - r * 1.2), (cx + r, y - r * 1.2), (cx + r * 0.7, y + r * 0.1), (cx, y + r * 0.1)]), mix(c[3], ink, 0.28))
            elif sc == "ball":
                r = S * 0.56
                put(k.ell(cx, y, r * 1.05, r * 0.16), mix(fc, ink, 0.45))
                B = k.ell(cx, y - r, r)
                put(B, c[2])
                for q in range(-2, 3):
                    put(_clip(B, k.poly(_rot(_rect(cx - 2 * r, y - r + q * r * 0.44 - r * 0.1, cx + 2 * r, y - r + q * r * 0.44 + r * 0.12), 0.5, cx, y - r)), AND), c[3])
                put(_clip(B, k.ell(cx - side * r * 0.35, y - r * 1.25, r * 1.12), SUB), mix(c[2], ink, 0.55))
            elif sc == "cat":
                r = S * 0.5
                body = k.poly([(cx - r * 0.62, y), (cx - r * 0.6, y - r * 0.7), (cx - r * 0.3, y - r * 1.35), (cx + r * 0.3, y - r * 1.35), (cx + r * 0.6, y - r * 0.7), (cx + r * 0.62, y)])
                put(_union(_off(body, r * 0.09 * m, pc.JT_ROUND) + k.ell(cx, y - r * 1.62, r * 0.44, r * 0.38) + k.poly([(cx - r * 0.42, y - r * 1.7), (cx - r * 0.38, y - r * 2.2), (cx - r * 0.08, y - r * 1.92)]) + k.poly([(cx + r * 0.42, y - r * 1.7), (cx + r * 0.38, y - r * 2.2), (cx + r * 0.08, y - r * 1.92)]) + pen(k, [(cx + r * 0.5, y - r * 0.05), (cx + r * 1.05, y - r * 0.1), (cx + r * 1.1, y - r * 0.6)], r * 0.2)), ink)
                for z_ in (-1, 1):
                    put(k.ell(cx + z_ * r * 0.17, y - r * 1.64, r * 0.075, r * 0.09), glow)
            elif sc == "person":
                put(k.ell(cx, fl - oh * 0.5, S * 0.62), glow)
                put(k.poly([(cx - 0.02, y), (cx + 0.02, y), (cx + S * 0.7, y + oh * 0.12), (cx + S * 0.3, y + oh * 0.12)]), mix(fc, ink, 0.4))
                _person(k, cx, y, oh * 0.44, ink, c[2] if luminance(c[2]) < 0.5 else ink, rng.choice(list(WHO)[:3]))
            elif sc == "tunnel":
                q = 1.0
                for z_ in range(6):
                    put(k.poly([(cx + x * q, fl - v * q) for x, v in _opening(kind, ow * 0.86, oh * 0.92)]), c[z_ % 5] if z_ < 5 else glow)
                    q *= 0.77
            else:
                r = S * 0.36
                put(pen(k, [(cx, -h), (cx, fl - oh * 0.6)], r * 0.07), mix(glow, WHITE, 0.3))
                for z_ in range(8):
                    put(k.ell(cx, fl - oh * 0.5, r * (2.2 - z_ * 0.16)), mix(bgc, glow, 0.05 * (z_ + 1)))
                put(k.ell(cx, fl - oh * 0.5, r), glow)
                put(k.poly([(cx - r * 1.0, fl - oh * 0.5), (cx - r * 0.45, fl - oh * 0.5 - r * 1.25), (cx + r * 0.45, fl - oh * 0.5 - r * 1.25), (cx + r * 1.0, fl - oh * 0.5)]), c[2])
        todo.append(sc)
    title = "Wall Of Colorful Arches With A Tiny Scene In Each One, Patterned Tiles, Stairs, Landscapes, Plants And Moon, Surreal Mosaic Architecture, Bold Geometric Illustration"
    seal(doc, W, H)
    return doc, _out("arch_facade", "Wall Of Arches", title, ["Arches With Tiny Scenes", "Patterned Archway Mosaic", "Surreal Facade Windows"], "Patterned blocks with arches of every shape; each one frames a small scene of its own.",
                     ["arches", "facade", "mosaic", "windows", "tiles", "surreal", "architecture", "moroccan", "patchwork", "pattern", "landscape", "dream"], cols + [glow], sky)


STYLES = {"arch_hall": "Hall of patterned arches", "arch_stairs": "Stairs through arches", "arch_canal": "Canal under arches", "arch_view": "Arches with a view", "arch_facade": "Wall of arches with scenes", "arch_dither": "Dithered arch tunnel"}
GENERATORS = {k: globals()[k] for k in STYLES}
