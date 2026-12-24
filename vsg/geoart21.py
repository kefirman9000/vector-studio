"""Posters and patterns from the later references (own designs, general techniques):
  clear_bands, block_burst, ring_quarters, long_shadows, groovy_rays, slat_spectrum, 
  hourglass_waves, groovy_drops, toon_jumble, bold_stack, sunny_facade, dust_letters"""
import math

import pyclipper as pc

from . import anim
from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _grad, _out, _page, _rot
from .geoart11 import _steps
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart17 import ALL, NAME
from .geoart18 import _person
from .geoart19 import _union
from .geoart20 import _star
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC
from .overprint import _union as _merge
from .retro3d import seal


def _start(W, H, bg, ink="#111111", layer="Art"):
    doc = Doc(W, H, bg)
    doc.layer(layer)
    m = min(W, H)
    k = Kit(doc, layer, ink)
    k.frame(0, 0, m, _page(W, H))
    return doc, k, W / m, H / m, m


def _mult(*cs):
    v = [1, 1, 1]
    for c in cs:
        v = [a * int(c[1 + 2 * i:3 + 2 * i], 16) / 255 for i, a in enumerate(v)]
    return "#%02X%02X%02X" % tuple(round(255 * a) for a in v)


# ---------------------------------------------------------------- see-through bands
BANDS = [("#F6F0E1", ["#F0303C", "#1688B0", "#B04AB0", "#F9B233"]), ("#FBF5E9", ["#FF8A3D", "#2E8F6E", "#F2609A", "#3F6FE0"]), ("#F2EFE8", ["#F7C31F", "#E2453B", "#2F7FC1", "#7DBB6A"]), ("#F7EFEA", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6C5CE7"]), ("#EFEBDD", ["#D8432F", "#E8A628", "#3E8E9E", "#5C4B8A"])]


def clear_bands(rng, W, H, pal=None):
    bg, cs = _colors(rng, BANDS)
    doc, k, X, Y, m = _start(W, H, bg)
    n = rng.choice([3, 4, 4, 5])
    cx, cy = X * rng.uniform(0.38, 0.62), Y * rng.uniform(0.38, 0.62)
    P = []
    a0 = rng.uniform(0, math.pi)
    for i in range(n):
        a = a0 + math.pi * (i + rng.uniform(-0.18, 0.18)) / n
        w0, w1 = rng.uniform(0.04, 0.12), rng.uniform(0.09, 0.24)
        ux, uy = math.cos(a), math.sin(a)
        ox, oy = cx + rng.uniform(-0.2, 0.2), cy + rng.uniform(-0.2, 0.2)
        L = 2.4
        P.append((_clip(k.poly([(ox - L * ux - w0 * uy, oy - L * uy + w0 * ux), (ox + L * ux - w1 * uy, oy + L * uy + w1 * ux), (ox + L * ux + w1 * uy, oy + L * uy - w1 * ux), (ox - L * ux + w0 * uy, oy - L * uy - w0 * ux)]), k.clip, AND), cs[i % len(cs)]))
    import itertools
    for r in range(1, n + 1):
        for S in itertools.combinations(range(n), r):
            Q = P[S[0]][0]
            for z in S[1:]:
                Q = _clip(Q, P[z][0], AND) if Q else Q
            if Q:
                k.put(Q, _mult(*[P[z][1] for z in S]) if r < 4 else mix(_mult(*[P[z][1] for z in S]), "#101020", 0.3))
    if rng.random() < 0.5:                                                    # a calm strip for a headline
        h = rng.uniform(0.12, 0.2)
        k.put(k.poly(_rect(0, Y - h, X, Y)), bg)
    title = "Transparent Color Bands Crossing, Overprint Swiss Style Poster, Mid Century Modern Geometric Composition, Minimal Abstract Background"
    return doc, _out("clear_bands", "Transparent Bands", title, ["Transparent Crossing Bands", "Swiss Style Overprint", "Mid Century Geometry"], "A few wide see-through bands cross and make new colours where they overlap.", ["swiss", "mid century", "overprint", "transparent", "bands", "minimal", "poster", "geometric"], cs, bg)


# ---------------------------------------------------------------- blocks that fly out of a point
BURST = [("#24262B", "#F4F2EC", ["#D3A021", "#E0348C", "#E4502B", "#3F83E0"]), ("#0B1D3A", "#FFF7E6", ["#FF6B4A", "#FFC145", "#2EC4B6", "#7A5CFF"]), ("#F3EAD9", "#1C1B22", ["#E63946", "#F4A261", "#2A9D8F", "#3D5A98"]), ("#4B1D6B", "#FFFFFF", ["#FF5CA8", "#FFD23F", "#29D3E8", "#FF7A3D"]), ("#0E3B36", "#F7F3E3", ["#F2B705", "#F2622E", "#9BD770", "#3FB8AF"])]


def block_burst(rng, W, H, pal=None):
    bg, face, (top, left, bottom, right) = _colors(rng, BURST)
    doc, k, X, Y, m = _start(W, H, bg)
    cx, cy = X * rng.uniform(0.42, 0.58), Y * rng.uniform(0.4, 0.58)
    L = []
    kind = rng.choice(["blocks", "blocks", "tall", "tiny"])
    for _ in range(900):
        a, r = rng.uniform(0, TAU), rng.uniform(0.1, 0.62 * math.hypot(X, Y))
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        s = (0.035 + 0.13 * r) * (0.62 if kind == "tiny" else 1)
        w, h = s * rng.uniform(0.6, 1.5), s * rng.uniform(0.6, 1.5) * (1.6 if kind == "tall" else 1)
        if kind == "blocks" and rng.random() < 0.2:
            h *= 0.35
        if abs(x - cx) < w * 0.7 and abs(y - cy) < h * 0.7 or not (0.03 < x < X - 0.03 and 0.03 < y < Y - 0.03):
            continue
        if all(abs(x - p) > (w + q) / 2 + 0.012 or abs(y - o) > (h + u) / 2 + 0.012 for p, o, q, u, _d in L):
            L.append((x, y, w, h, rng.uniform(0.05, 0.3)))
        if len(L) > (70 if kind == "tiny" else 44):
            break
    L.sort(key=lambda q: math.hypot(q[0] - cx, q[1] - cy))
    for x, y, w, h, d in L:                                                   # every block narrows towards the point
        c = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
        e = [(cx + (u - cx) * d, cy + (v - cy) * d) for u, v in c]
        if y - h / 2 > cy:
            k.put(k.poly([c[0], c[1], e[1], e[0]]), bottom)
        if y + h / 2 < cy:
            k.put(k.poly([c[3], c[2], e[2], e[3]]), top)
        if x - w / 2 > cx:
            k.put(k.poly([c[0], c[3], e[3], e[0]]), right)
        if x + w / 2 < cx:
            k.put(k.poly([c[1], c[2], e[2], e[1]]), left)
        k.put(k.poly(c), face)
    title = "3D Blocks Bursting From One Point, Bold Perspective City Explosion, Flat Color Geometric Poster, Retro Modernist Abstract Background"
    return doc, _out("block_burst", "Block Burst", title, ["3D Blocks Burst", "Perspective Bars Explosion", "Modernist Geometric Poster"], "White faced blocks shoot out of one point in strict perspective, each side in its own flat colour.", ["perspective", "3d", "blocks", "explosion", "burst", "city", "modernist", "poster", "geometric"], [top, left, bottom, right], bg)


# ---------------------------------------------------------------- rings and quarters
RAIN = [("#101010", ["#E93A94", "#1D62B5", "#1C8BD0", "#18A04A", "#F8B80E", "#EA3B1C"]), ("#141A3C", ["#FFD166", "#EF476F", "#06D6A0", "#118AB2", "#F78C6B", "#FFF3D6"]), ("#2B0F2E", ["#FF9F1C", "#FF4D6D", "#C9184A", "#7209B7", "#4CC9F0", "#FFE66D"]), ("#0C2B2B", ["#F2E94E", "#DA3E52", "#96E6B3", "#3D5A6C", "#F2A65A", "#FFF8E7"])]


def ring_quarters(rng, W, H, pal=None):
    ink, cs = _colors(rng, RAIN)
    doc, k, X, Y, m = _start(W, H, ink, ink)
    cx, cy = X / 2, Y / 2
    R = rng.uniform(0.3, 0.42)
    n = len(cs)
    st = rng.choice([0.022, 0.028, 0.036])
    lw = 0.0035
    far = math.hypot(X, Y) / 2 + st
    kind = rng.choice(["circle", "circle", "square", "flower"])

    def ring(r):
        if kind == "circle":
            return k.ell(cx, cy, r)
        if kind == "square":
            return k.box(cx - r, cy - r, cx + r, cy + r, r * 0.55)
        return k.poly([(cx + (r + 0.045 * min(1, R / r) * math.cos(8 * t)) * math.cos(t), cy + (r + 0.045 * min(1, R / r) * math.cos(8 * t)) * math.sin(t)) for t in (TAU * i / 240 for i in range(240))])
    q = int((far * (1.3 if kind == "square" else 1) - R) / st) + 1
    for i in range(q, 0, -1):
        k.put(ring(R + i * st), ink)
        k.put(ring(R + i * st - lw), cs[(i - 1) % n])
    k.put(ring(R + lw / 2), ink)
    D = ring(R - lw / 2)
    a = [cs[i] for i in rng.sample(range(n), 4)]
    Q = [_clip(D, k.poly(r), AND) for r in (_rect(cx - 2, cy - 2, cx, cy), _rect(cx, cy - 2, cx + 2, cy), _rect(cx, cy, cx + 2, cy + 2), _rect(cx - 2, cy, cx, cy + 2))]
    what = rng.choice(["eye", "eye", "sun", "leaf"])
    r0 = R * (0.2 if what != "sun" else 0.36)
    for i, P in enumerate(Q):
        k.put(P, a[i])
        dark = i % 2 == 0
        N = 9
        for z in range(N):                                                    # a glow in flat steps
            C = _clip(P, k.ell(cx, cy, r0 * (1.75 - 0.75 * z / (N - 1))), AND)
            k.put(C, mix(a[i], ink if dark else WHITE, (z + 1) / N))
    if what != "sun":
        for z in (-1, 1):
            e = [(cx - R + 2 * R * t, cy - z * R * (0.5 if what == "eye" else 0.75) * math.sin(math.pi * t)) for t in (i / 50 for i in range(51))]
            k.put(_clip(pen(k, e, lw), D, AND), ink)
    title = f"Rainbow Rings Around A Quartered {'Eye' if what == 'eye' else 'Circle'} With Glowing Center, Concentric Color Stripes, Bold Graphic Poster, Retro Print Design Abstract Background"
    return doc, _out("ring_quarters", "Rainbow Rings", title, ["Concentric Rainbow Rings", "Quartered Circle Poster", "Graphic Eye Symbol"], "Outlined rainbow rings run round a circle in four colours with a light and dark glow in the middle.", ["concentric", "rings", "rainbow", "circle", "eye", "vision", "print", "poster", "symmetry"], cs, ink)


# ---------------------------------------------------------------- long shadows at dusk
DUSK = [("#5B3FA8", "#F0323C", "#FFF04A", "#2A2FA8", "#8A5CFF", "#0B0B4A", "#FF4D3A"), ("#0E2A5C", "#FF8A5C", "#FFF3C4", "#143B6E", "#F2A07A", "#1A1440", "#E8386A"), ("#0B4F6C", "#F7C59F", "#FFFFFF", "#0A3A4A", "#6FC2B4", "#06243A", "#FF6B4A"), ("#3A0F4F", "#FF6FA8", "#FFE39A", "#4A1A6B", "#FF9F6B", "#23083A", "#2EC4B6"), ("#1B1B3A", "#6B4EE0", "#F4F4FF", "#26265C", "#4FA8E8", "#0B0B26", "#FFB02E")]


def long_shadows(rng, W, H, pal=None):
    sky, glow, moon, hill, floor, dark, body = _colors(rng, DUSK)
    doc, k, X, Y, m = _start(W, H, sky, dark, "Dusk")
    hy = Y * rng.uniform(0.34, 0.44)
    _grad(doc, "Dusk", k.poly(_rect(0, 0, X, hy)), (0, 0), (0, hy * m), _steps([sky, mix(sky, glow, 0.6), glow], 60))
    _grad(doc, "Dusk", k.poly(_rect(0, hy - 0.001, X, Y)), (0, hy * m), (0, Y * m), _steps([mix(floor, glow, 0.55), floor, mix(floor, sky, 0.35)], 60))
    for _ in range(int(34 * X)):
        x, y, r = rng.uniform(0, X), rng.uniform(0, hy * 0.8), rng.uniform(0.0014, 0.0042)
        for q in range(3):
            k.put(k.ell(x, y, r * (2.6 - q * 0.8)), mix(mix(sky, glow, 0.6 * y / hy), moon, (0.18, 0.4, 1.0)[q]))
    sx = X * rng.uniform(0.3, 0.7)
    R = rng.uniform(0.1, 0.17)
    k.put(k.ell(sx, hy - R * 0.25, R), moon)
    pts = [(0, hy)]
    x = 0
    while x < X:                                                              # a low line of trees and hills
        w = rng.uniform(0.05, 0.14)
        pts += [(x + w * t, hy - 0.035 - 0.035 * math.sin(math.pi * t) * rng.uniform(0.6, 1.4)) for t in (0.15, 0.5, 0.85)]
        x += w
    k.put(_clip(k.poly(smooth(pts[1:] + [(X + 0.1, hy - 0.03)], False, 8) + [(X + 0.1, hy), (0, hy)]), k.poly(_rect(0, 0, X, hy)), AND), hill)
    lx, ly = sx, hy - 0.02                                                    # shadows run away from the light

    def shadow(x0, x1, y0, L=1.4):
        a, b = (x0 - lx, max(0.05, y0 - ly + 0.12)), (x1 - lx, max(0.05, y0 - ly + 0.12))
        f = lambda x, d: (x + d[0] / d[1] * L, y0 + L)
        k.put(k.poly([(x0, y0), (x1, y0), f(x1, b), f(x0, a)]), dark)
    what = rng.choice(["pillars", "pillars", "doors", "trees"])
    n = max(3, round(X * rng.choice([2.6, 3.4])))
    F = [(X * (i + 0.5 + rng.uniform(-0.12, 0.12)) / n, hy + (0.004 if what == "pillars" else rng.uniform(0.02, 0.22))) for i in range(n)]
    F.sort(key=lambda q: q[1])
    for x, y in F:
        z = 0.022 + 0.05 * (y - hy) * 3
        if what == "pillars":
            shadow(x - 0.026, x + 0.026, y)
            _grad(doc, "Dusk", k.poly(_rect(x - 0.026, -0.01, x + 0.026, y)), (0, 0), (0, y * m), _steps([body, mix(body, floor, 0.6)], 40))
        elif what == "doors":
            h = 0.2 + z * 2
            w = h * 0.24
            shadow(x - w, x + w, y)
            k.put(k.poly(_rect(x - w, y - h, x + w, y)), body)
            k.put(k.poly(_rect(x - w * 0.74, y - h * 0.92, x + w * 0.74, y)), [moon, glow, sky][F.index((x, y)) % 3])
        elif what == "frames":
            h = 0.17 + z * 2
            w = h * 0.5
            shadow(x - w, x + w, y)
            k.put(_clip(k.poly(_rect(x - w, y - 2 * w, x + w, y)), k.poly(_rect(x - w * 0.8, y - 1.8 * w, x + w * 0.8, y - 0.2 * w)), SUB), body)
        else:
            h = 0.2 + z * 2
            shadow(x - 0.012, x + 0.012, y)
            k.put(k.poly(_rect(x - 0.006, y - h * 0.7, x + 0.006, y)), dark)
            k.put(k.ell(x, y - h * 0.8, h * 0.24, h * 0.34), body)
            k.put(_clip(k.ell(x, y - h * 0.8, h * 0.24, h * 0.34), k.ell(x + (0.08 if x < sx else -0.08) * h, y - h * 0.8, h * 0.26, h * 0.36), SUB), mix(body, dark, 0.45))
    for i in range(rng.choice([1, 1, 2, 3])):                                 # someone out for a walk
        x, y = X * rng.uniform(0.16, 0.84), Y * rng.uniform(0.66, 0.84)
        h = 0.11 + 0.1 * (y - hy)
        shadow(x - h * 0.17, x + h * 0.17, y)
        _person(k, x, y, h, mix(moon, WHITE, 0.3), body, rng.choice(["stand", "hat", "umbrella", "dog", "child"]), 1 if x > sx else -1)
    seal(doc, W, H)
    title = {"pillars": "Tall Pillars", "doors": "Open Doors", "trees": "Round Trees", "frames": "Empty Frames"}[what] + " Casting Long Shadows At Dusk, Lonely Figure Under A Rising Moon And Stars, Surreal Dreamlike Landscape, Vivid Flat Color Illustration"
    return doc, _out("long_shadows", "Long Shadows At Dusk", title, ["Long Shadows At Dusk", "Surreal Moonlit Plain", "Lonely Figure And Moon"], "Things on a wide plain throw very long shadows while the moon comes up behind them.", ["surreal", "dusk", "moon", "shadows", "lonely", "dream", "landscape", "stars", "silhouette", "solitude"], [sky, glow, floor, body], sky)


# ---------------------------------------------------------------- groovy rays with a face
GROOVE = [("#F6E6CF", ["#EF4136", "#1BA39C", "#4EC5EC", "#EC108C", "#F79421"], "#3A0D12", "#F79421", "#FFFFFF"), ("#FFF1E2", ["#F28705", "#F0AE0E", "#EB5414"], "#5A1212", "#F28705", "#FFFFFF"), ("#2B1B4B", ["#FF6FB5", "#FFB23E", "#7A5CFF", "#2EC4B6"], "#1A0B2E", "#FFD84D", "#FFF6E9"), ("#FFE3EC", ["#FF7AA8", "#B07CF2", "#FFC857", "#7ED6C1"], "#4A1440", "#FFC857", "#FFFFFF"), ("#E8F1DC", ["#5C9E4A", "#F2A93B", "#E8653B", "#2F7F79"], "#23301A", "#F7C948", "#FFFDF4")]


def groovy_rays(rng, W, H, pal=None):
    bg, cs, ink, gold, white = _colors(rng, GROOVE)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    cx, cy = X * rng.choice([0.5, 0.5, 0.36, 0.64]), Y * rng.choice([0.5, 0.5, 0.62])
    n = rng.choice([10, 12, 14, 16, 18])
    tw, amp, f = rng.uniform(-0.8, 0.8), rng.uniform(0.0, 0.2), rng.uniform(5, 9)
    far = math.hypot(X, Y)
    n -= n % len(cs) if n % len(cs) and len(cs) < 5 else 0
    sp, ph = TAU * (anim.t() or 0.0), TAU * (anim.t() or 0.0) * anim.per_loop(4)        # the rays go round and ripple outwards
    g = lambda a, r: (cx + r * math.cos(a + sp + tw * r + amp * math.sin(f * r - ph)), cy + r * math.sin(a + sp + tw * r + amp * math.sin(f * r - ph)))
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + rng.uniform(0.44, 0.56)) / n
        k.put(k.poly([(cx, cy)] + [g(a0, far * j / 50) for j in range(1, 51)] + [g(a1, far * j / 50) for j in range(50, 0, -1)]), cs[i % len(cs)])
    who = rng.choice(["flower", "sun", "flower", "moon", "mushroom", "smile"])
    R = rng.uniform(0.15, 0.2)
    lw = 0.007
    out = lambda P, c: (k.put(_off(P, lw * m / 2, pc.JT_ROUND), ink), k.put(P, c))

    def bloom(x, y, r, c, mid, petals, kind):
        for i in range(petals):
            a = TAU * i / petals
            L, w = r, r * (0.42 if kind else 0.3) * 6 / petals * 1.15
            k.put(k.poly(_rot([(x + L * t, y + w * math.sin(math.pi * t ** 1.5) ** 0.7) for t in (j / 14 for j in range(15))] + [(x + L * t, y - w * math.sin(math.pi * t ** 1.5) ** 0.7) for t in (1 - j / 14 for j in range(15))], a, x, y)), c)
        k.put(k.ell(x, y, r * 0.27), mid)
    if rng.random() < 0.6:                                                    # flowers all over the rays
        L = []
        for _ in range(700):
            r = rng.uniform(0.028, 0.062)
            x, y = rng.uniform(0, X), rng.uniform(0, Y)
            if math.hypot(x - cx, y - cy) > R * 2.1 + r and all(math.hypot(x - a, y - b) > r + q + 0.03 for a, b, q in L):
                L.append((x, y, r))
            if len(L) > 34 * X:
                break
        for i, (x, y, r) in enumerate(L):
            c, mid = rng.sample(cs + [white], 2)
            bloom(x, y, r * 1.12, bg, bg, 6 + 2 * (i % 2), i % 3 == 0)
            bloom(x, y, r, c, ink if mid == c else mid, 6 + 2 * (i % 2), i % 3 == 0)
    if who == "flower":
        p = rng.choice([8, 9, 10])
        P = [k.poly(_rot([(cx + R * (0.95 + 0.98 * math.sin(math.pi * t) ** 0.6 * (1 if t else 0)) * 1.0, cy + R * 0.42 * math.cos(math.pi * t) * math.sin(math.pi * min(1, max(0, t))) ** 0.5) for t in (j / 30 for j in range(31))], TAU * i / p, cx, cy)) for i in range(p)]
        for q in P:
            out(q, white)
        out(k.ell(cx, cy, R * 1.04), gold)
    elif who == "sun":
        for i in range(16):
            out(k.poly(_rot([(cx + R * 0.95, cy - R * 0.17), (cx + R * (1.5 if i % 2 else 1.32), cy), (cx + R * 0.95, cy + R * 0.17)], TAU * i / 16, cx, cy)), cs[i % len(cs)])
        out(k.ell(cx, cy, R * 1.05), gold)
    elif who == "moon":
        out(k.ell(cx, cy, R * 1.15), mix(gold, WHITE, 0.6))
        for u, v, r in ((-0.6, 0.55, 0.16), (0.7, -0.5, 0.2), (0.62, 0.62, 0.1), (-0.3, -0.85, 0.1)):
            k.put(k.ell(cx + u * R, cy + v * R, r * R), mix(gold, ink, 0.12))
    elif who == "mushroom":
        out(k.poly(smooth([(cx - R * 0.55, cy + R * 0.1), (cx + R * 0.55, cy + R * 0.1), (cx + R * 0.62, cy + R * 1.2), (cx, cy + R * 1.38), (cx - R * 0.62, cy + R * 1.2)], True, 10)), white)
        C = k.poly([(cx + 1.4 * R * math.cos(math.pi + math.pi * j / 50), cy + 0.12 * R + 1.15 * R * math.sin(math.pi + math.pi * j / 50)) for j in range(51)] + smooth([(cx + 1.4 * R, cy + 0.12 * R), (cx + 0.7 * R, cy + 0.3 * R), (cx, cy + 0.24 * R), (cx - 0.7 * R, cy + 0.3 * R), (cx - 1.4 * R, cy + 0.12 * R)], False, 8))
        out(C, cs[0])
        for u, v, r in ((-0.75, -0.35, 0.2), (0.0, -0.72, 0.24), (0.78, -0.35, 0.2), (0.32, -0.08, 0.13), (-0.3, -0.1, 0.14)):
            k.put(_clip(k.ell(cx + u * R, cy + v * R, r * R), C, AND), white)
        cy += R * 0.68
        R *= 0.55
    else:
        out(k.ell(cx, cy, R * 1.2), gold)
    look = rng.choice(["smile", "sleep", "smile"])
    for z in (-1, 1):
        if look == "smile":
            k.put(k.ell(cx + z * R * 0.36, cy - R * 0.24, R * 0.13, R * 0.24), ink)
            k.put(k.ell(cx + z * R * 0.36 - R * 0.035, cy - R * 0.33, R * 0.04, R * 0.07), white)
        else:
            k.put(pen(k, [(cx + z * R * 0.4 + R * 0.2 * math.cos(t), cy - R * 0.2 + R * 0.13 * math.sin(t)) for t in (math.pi * j / 14 for j in range(15))], R * 0.055), ink)
        k.put(k.ell(cx + z * R * 0.62, cy + R * 0.14, R * 0.12, R * 0.08), mix(gold if who not in ("moon",) else bg, "#F0465A", 0.5))
    k.put(k.poly([(cx + R * 0.52 * math.cos(t), cy + R * 0.18 + R * 0.5 * math.sin(t)) for t in (math.pi * j / 30 for j in range(31))] + [(cx - R * 0.52 * math.cos(t), cy + R * 0.18 + R * 0.34 * math.sin(t)) for t in (math.pi * j / 30 for j in range(31))]), ink)
    nm = {"flower": "Smiling Daisy", "sun": "Smiling Sun", "moon": "Dreamy Moon", "mushroom": "Happy Mushroom", "smile": "Smiley Face"}[who]
    title = f"{nm} On Wavy Retro Sunburst Rays, Groovy Seventies Hippie Style, Cheerful Flower Power Poster Background"
    return doc, _out("groovy_rays", f"Groovy {nm}", title, [f"Groovy {nm}", "Wavy Retro Sunburst", "Flower Power Background"], "A cheerful face sits in the middle of wavy retro rays, often with flowers all around.", ["groovy", "70s", "hippie", "flower power", "sunburst", "retro", "smile", "daisy", "cheerful"], cs, bg)


# ---------------------------------------------------------------- slats
FULL = ["#4B1E6B", "#2B2F9E", "#1E6BE0", "#2AA6C8", "#5BC0A0", "#D9E8D8", "#F7E27A", "#FFB61E", "#FF7A1E", "#F0321E", "#B01034", "#5A0F4A"]
SPECS = [("#121212", "#F7F5EF", FULL), ("#10183A", "#FFF7E8", ["#7A2FF2", "#E0349C", "#FF6B4A", "#FFC23D", "#F7F0C8", "#5AD1B0", "#1E8FE0", "#3A2FB0"]), ("#2A0F1A", "#FFF3EC", ["#7A0F2E", "#E0263C", "#FF7A3D", "#FFD07A", "#FFEFD8", "#FF9FB8", "#C2408F", "#5A1A5E"]), ("#0A2424", "#F4FBF4", ["#0E4D64", "#1A936F", "#88D498", "#F3E9D2", "#F2C14E", "#F78154", "#B4436C", "#4D2C6B"])]


def _run(cs, t):
    t = min(0.9999, max(0, t)) * (len(cs) - 1)
    i = int(t)
    return mix(cs[i], cs[i + 1], t - i)


def slat_spectrum(rng, W, H, pal=None):
    ink, white, cs = _colors(rng, SPECS)
    doc, k, X, Y, m = _start(W, H, ink, ink)
    n = int(X * rng.choice([34, 42, 52])) | 1
    w = X / n
    rows = rng.choice([5, 6, 8])
    h = Y / rows
    sh = [rng.uniform(0, 1) if rng.random() < 0.6 else 0 for _ in range(rows + 1)]
    rev = [rng.random() < 0.5 for _ in range(rows + 1)]
    col = lambda i, r: _run(cs, (1 - i / n if rev[r] else i / n) if not sh[r] else ((i / n + sh[r]) % 1))
    for i in range(0, n, 2):                                                  # every second slat carries the spectrum, in long steps
        off = (i // 2) % 2
        for r in range(rows + 1):
            y0, y1 = (r - 0.5 * off) * h, (r + 1 - 0.5 * off) * h
            k.put(k.poly(_rect(i * w + w * 0.05, y0 + 0.002, (i + 1) * w - w * 0.05, y1 - 0.002)), col(i, r))
    dark = _union([r for i in range(1, n, 2) for r in k.poly(_rect(i * w + w * 0.05, 0, (i + 1) * w - w * 0.05, Y))])
    S = []                                                                    # big white shapes that show only between them
    for _ in range(int(2.4 * X * Y) + 1):
        x, y, r = rng.uniform(0.15, X - 0.15), rng.uniform(0.15, Y - 0.15), rng.uniform(0.15, 0.27)
        q = rng.choice(["disc", "disc", "half", "tri", "saw", "diamonds"])
        rep = 1
        for j in range(rep):
            u = x + j * r * 1.25
            if q == "disc":
                S += k.ell(u, y, r)
            elif q == "half":
                S += k.poly([(u + r * math.cos(t), y + r * math.sin(t)) for t in (math.pi / 2 + math.pi * z / 30 for z in range(31))])
            elif q == "tri":
                S += k.poly([(u, y - r), (u + r, y + r), (u, y + r)])
            elif q == "saw":
                S += k.poly([(u, y), (u + r * 1.2, y), (u, y + r)])
            elif q == "diamonds":
                S += k.poly([(u, y - r * 0.6), (u + r * 0.5, y), (u, y + r * 0.6), (u - r * 0.5, y)])
            elif q == "step":
                S += k.poly(_rect(u, y + j * r * 0.5, u + r * 1.2, y + (j + 1) * r * 0.5))
            else:
                S += k.poly(_rect(u, y - r * 0.9, u + r * 0.7, y - r * 0.4)) + k.poly(_rect(u, y + r * 0.1, u + r * 0.7, y + r * 0.6))
    k.put(_clip(_union(S), dark, AND), white)
    title = "Vertical Slats In Rainbow Spectrum With White Geometric Shapes Between Black Bars, Kinetic Op Art, Rhythmic Modern Abstract Composition"
    return doc, _out("slat_spectrum", "Spectrum Slats", title, ["Kinetic Spectrum Slats", "Rainbow Op Art Bars", "Rhythmic Color Stripes"], "Coloured and black slats alternate; white shapes show through between them and seem to move.", ["op art", "kinetic", "stripes", "spectrum", "rainbow", "rhythm", "optical", "vertical lines", "music"], cs, ink)


# ---------------------------------------------------------------- stripes like hourglasses
GLASS = [("#FBF3E4", ["#1F4E63", "#1E2F86", "#4B1E6B", "#8C1246", "#D01030", "#F0321E", "#FF6A1E"]), ("#1B1230", ["#FF6FB5", "#FF8A5C", "#FFC145", "#FFF0B0", "#8AE0C0", "#3FA7F5"]), ("#FFF6EA", ["#2D6A4F", "#74A84A", "#D8C03A", "#F29A2E", "#E4572E", "#A3274A"]), ("#F2E2C8", ["#3B2314", "#7A3E1D", "#C2601E", "#E8952E", "#F2C14E"]), ("#0C2340", ["#E9F5FF", "#8FD3FF", "#3FA0F0", "#2F5FD8", "#7A4FE0", "#E05CC0"])]


def hourglass_waves(rng, W, H, pal=None):
    bg, cs = _colors(rng, GLASS)
    doc, k, X, Y, m = _start(W, H, bg)
    cols = max(1, round(X / rng.choice([0.5, 0.75, 1.0])))
    P = X / cols
    n = rng.choice([7, 9, 11])                                                # stripes in half a column
    L = rng.choice([0.4, 0.5, 0.66, 1.0])
    A = rng.uniform(0.28, 0.42)
    sharp = rng.uniform(0.8, 1.6)
    ph = rng.uniform(0, 1)
    N = int(90 * Y)
    sw = lambda y: math.copysign(abs(math.sin(TAU * (y / L + ph))) ** (1 / sharp), math.sin(TAU * (y / L + ph)))
    # u runs over half a column; the stripes crowd to one side and then to the other
    f = lambda u, y: u + A * sw(y) * math.sin(math.pi * u) / math.pi * 2.2 * (0.5 + 0.5 * math.sin(math.pi * u))
    for c in range(cols):
        for s in (-1, 1):
            for i in range(n):
                a, b = (i + 0.0) / n, (i + 0.52) / n
                x = lambda u, y: (c + 0.5) * P + s * P / 2 * min(1, max(0, f(u, y)))
                pts = [(x(a, Y * j / N), Y * j / N) for j in range(N + 1)] + [(x(b, Y * j / N), Y * j / N) for j in range(N, -1, -1)]
                k.put(k.poly(pts), _run(cs[::-1], i / (n - 1)))
    title = "Curvy Hourglass Stripes Swelling And Shrinking, Mirrored Psychedelic Waves, Retro Sixties Textile Op Art Pattern Background"
    return doc, _out("hourglass_waves", "Hourglass Waves", title, ["Curvy Hourglass Stripes", "Sixties Op Art Textile", "Mirrored Wave Pattern"], "Mirrored stripes swell and shrink down the page like a row of hourglasses.", ["60s", "op art", "waves", "stripes", "curves", "textile", "psychedelic", "retro", "symmetry"], cs, bg)


# ---------------------------------------------------------------- paisley drops
DROPS = [("#F95F86", "#8C2A5A", ["#9A34B8", "#A8A92A", "#FF9628", "#FCDFD0", "#FF6A24"]), ("#1E6E78", "#0B2B33", ["#F2B33D", "#F26B4E", "#F7E9D0", "#3FB8AF", "#9C2F5A"]), ("#FFD15C", "#5A2A12", ["#E4572E", "#FFF1D6", "#2A9D8F", "#F28CA8", "#8A3FA0"]), ("#2A1A4A", "#12092B", ["#FF6FB5", "#7CE0D3", "#FFC145", "#8C6CFF", "#FFF0F6"]), ("#CFE3C8", "#24402F", ["#4F8A5B", "#F2A65A", "#F7F3E3", "#D9576B", "#2F5D73"])]


def groovy_drops(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, DROPS)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    lw = 0.0038
    out = lambda P, c: P and (k.put(_off(P, lw * m / 2, pc.JT_ROUND), ink), k.put(P, c))

    def drop(x, y, r, a, bend, s=1.0):
        """A paisley: round at one end, a curled tip at the other."""
        A, B = [], []
        for j in range(141):
            t = (j / 140) ** 1.8                                             # closer steps round the thick end
            w = r * s * (math.sqrt(max(0, 1 - (1 - t / 0.36) ** 2)) if t < 0.36 else (1 - ((t - 0.36) / 0.64) ** 1.25) ** 0.95)
            L = r * (2.35 + s * 0.35) * t - r * s * 0.95
            b = bend * t * t
            cx, cy = L * math.cos(b), L * math.sin(b)
            A.append((cx - w * math.sin(b), cy + w * math.cos(b)))
            B.append((cx + w * math.sin(b), cy - w * math.cos(b)))
        ca, sa = math.cos(a), math.sin(a)
        return k.poly([(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in A + B[::-1]])

    def scallop(P, r, dots, c):
        """A lace edge round a shape."""
        E = max(_off(P, r * m * 0.8, pc.JT_ROUND), key=lambda q: abs(pc.Area(q)))
        pts = [(u / SC / m, v / SC / m) for u, v in E]
        L = [0]
        for p, q in zip(pts, pts[1:] + pts[:1]):
            L.append(L[-1] + math.dist(p, q))
        n = max(6, round(L[-1] / (r * 1.7)))
        C, j = [], 0
        for i in range(n):
            g = L[-1] * i / n
            while L[j + 1] < g:
                j += 1
            p, q = pts[j], pts[(j + 1) % len(pts)]
            t = (g - L[j]) / max(1e-9, L[j + 1] - L[j])
            C.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        out(_union([z for u, v in C for z in k.ell(u, v, r)] + [E]), c)
        if dots:
            for u, v in C:
                out(k.ell(u, v, r * 0.42), dots)
    L = []
    for _ in range(9000):
        k_ = len(L)
        r = rng.uniform(0.12, 0.155) if k_ < 6 * X * Y else rng.uniform(0.06, 0.1) if k_ < 24 * X * Y else rng.uniform(0.02, 0.045)
        x, y = rng.uniform(-0.05, X + 0.05), rng.uniform(-0.05, Y + 0.05)
        a = rng.uniform(0, TAU)
        # the drop as three discs along its length keeps neighbours apart
        D = [(x + r * q * math.cos(a), y + r * q * math.sin(a), r * w) for q, w in ((-0.05, 1.12), (0.8, 0.78), (1.5, 0.34))]
        if all(math.hypot(u - p, v - o) > (e + g) * 0.9 for u, v, e in D for S in L for p, o, g in S[5]):
            L.append((x, y, r, a, rng.choice([-1, 1]) * rng.uniform(0.7, 1.25), D))
        if len(L) > 170 * X * Y:
            break
    L.sort(key=lambda q: -q[2])
    for x, y, r, a, b, _D in L:
        c = rng.sample(cs, len(cs))
        P = drop(x, y, r * 0.86, a, b)
        big = r > 0.052
        if big and rng.random() < 0.62:
            scallop(P, r * 0.17, c[1] if rng.random() < 0.6 else None, c[0])
        elif big:
            out(_off(P, r * 0.16 * m, pc.JT_ROUND), c[0])
        out(P, c[2])
        out(drop(x + r * 0.03 * math.cos(a), y + r * 0.03 * math.sin(a), r * 0.86, a, b, 0.62), c[3])
        if big:
            out(drop(x - r * 0.08 * math.cos(a), y - r * 0.08 * math.sin(a), r * 0.86, a, b, 0.3), c[4])
    title = "Groovy Paisley Drops With Scalloped Edges, Colorful Seventies Boho Pattern, Outlined Hippie Teardrops, Retro Textile Background"
    return doc, _out("groovy_drops", "Groovy Paisley", title, ["Groovy Paisley Drops", "Seventies Boho Pattern", "Colorful Teardrop Textile"], "Outlined paisley drops with lace edges fill the page in warm seventies colours.", ["paisley", "groovy", "70s", "boho", "hippie", "textile", "teardrop", "pattern", "psychedelic"], cs, bg)


# ---------------------------------------------------------------- cartoon faces, one over the other
TOON = [("#F7A8C8", "#111111", ["#F0233C", "#1546C8", "#FFD90F", "#6FC4F0", "#FF7AB0"]), ("#00A887", "#0E0E0E", ["#FF4444", "#F4A3A8", "#FFD25A", "#FFFFFF", "#2F6BFF"]), ("#FFC83D", "#1A1020", ["#7A3FF2", "#FF5CA8", "#22C7A9", "#FF7A3D", "#FFFFFF"]), ("#8FD8FF", "#141433", ["#FF5A36", "#FFE14D", "#4B3FE0", "#FF9FCB", "#35B56A"]), ("#F4EADB", "#161616", ["#E8402A", "#F2B33D", "#2A7DE1", "#1E9E8A", "#F28CB0"])]


def toon_jumble(rng, W, H, pal=None, clown=False, melt=False):
    bg, ink, cs = _colors(rng, TOON)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    line = clown or melt or rng.random() < 0.6                                                 # outlined, or flat with see-through overlaps
    lw = 0.0065
    white = "#FFFFFF"

    def put(P, c, w=lw):
        if P:
            if line:
                k.put(_off(P, w * m / 2, pc.JT_ROUND), ink)
            k.put(P, c)

    def body(x, y, r):
        q = rng.choice(["blob", "cloud", "cone", "drop", "worm", "star", "arch", "bean", "flower", "ghost"])
        if q == "blob":
            z = rng.uniform(0, 6)
            return k.poly(smooth([(x + r * (1 + 0.2 * math.sin(3 * t + z)) * math.cos(t), y + r * (1 + 0.16 * math.cos(2 * t + z)) * math.sin(t)) for t in (TAU * i / 12 for i in range(12))], True, 10)), q
        if q == "cloud":
            return _union([p for u, v, e in ((-0.6, 0.15, 0.5), (0, -0.25, 0.68), (0.62, 0.1, 0.52), (0, 0.3, 0.6)) for p in k.ell(x + u * r, y + v * r, e * r)]), q
        if q == "cone":
            P = k.poly([(x, y - 1.25 * r), (x + r, y + 0.95 * r), (x - r, y + 0.95 * r)])
            return _off(_off(P, -0.1 * r * m), 0.1 * r * m, pc.JT_ROUND), q
        if q == "drop":
            return k.poly([(x + r * 0.9 * math.sin(t) * (math.sin(t / 2) ** 1.3), y - 1.05 * r * math.cos(t) + 0.1 * r) for t in (TAU * i / 80 for i in range(80))]), q
        if q == "worm":
            L = smooth([(x - 1.0 * r, y + 1.5 * r), (x - 0.75 * r, y + 0.4 * r), (x, y - 0.35 * r), (x + 0.55 * r, y + 0.5 * r), (x + 1.5 * r, y + 0.7 * r)], False, 14)
            return _union(pen(k, L, r * 0.95)), q
        if q == "star":
            P = k.poly(_star(x, y, 1.25 * r, 5, 0.56, rng.uniform(-0.2, 0.2)))
            return _off(_off(P, -0.06 * r * m), 0.16 * r * m, pc.JT_ROUND), q
        if q == "arch":
            return k.poly([(x - 0.8 * r, y + 1.4 * r)] + [(x + 0.8 * r * math.cos(t), y - 0.25 * r + 0.8 * r * math.sin(t)) for t in (math.pi + math.pi * i / 40 for i in range(41))] + [(x + 0.8 * r, y + 1.4 * r)]), q
        if q == "bean":
            return k.poly(smooth([(x - 0.95 * r, y - 0.3 * r), (x - 0.3 * r, y - 0.95 * r), (x + 0.6 * r, y - 0.7 * r), (x + 0.95 * r, y + 0.1 * r), (x + 0.5 * r, y + 0.85 * r), (x + 0.1 * r, y + 0.45 * r), (x - 0.5 * r, y + 0.55 * r)], True, 12)), q
        if q == "flower":
            return _union([p for i in range(6) for p in k.ell(x + 0.72 * r * math.cos(TAU * i / 6), y + 0.72 * r * math.sin(TAU * i / 6), 0.48 * r)] + k.ell(x, y, 0.8 * r)), q
        return k.poly([(x + 0.85 * r * math.cos(t), y - 0.2 * r + 0.9 * r * math.sin(t)) for t in (math.pi + math.pi * i / 40 for i in range(41))] + [(x + 0.85 * r - 1.7 * r * i / 24, y + 0.95 * r + 0.13 * r * math.cos(i / 24 * TAU * 3)) for i in range(25)]), q

    def eye(x, y, r, look):
        E = k.ell(x, y, r * 0.62, r)
        put(E, white, lw * 0.8)
        a = look
        P = k.ell(x + 0.16 * r * math.cos(a), y + 0.24 * r * math.sin(a), r * 0.4, r * 0.66)
        cut = k.poly([(x + 0.16 * r * math.cos(a), y + 0.24 * r * math.sin(a))] + [(x + r * 1.3 * math.cos(t), y + r * 1.3 * math.sin(t)) for t in (a - 0.32 - 0.5, a - 0.5, a + 0.32 - 0.5)])      # the slice missing from old cartoon eyes
        k.put(_clip(_clip(P, cut, SUB), E, AND), ink)

    def face(x, y, r):
        look = rng.choice([0, math.pi, -0.6, 0.6, math.pi - 0.5])
        n = rng.choice([1, 2, 2, 2, 2, 3])
        s = r * (0.36 if n < 3 else 0.28)
        wink = n == 2 and rng.random() < 0.2
        paint = rng.choice(["none", "star", "diamond", "disc"]) if clown else "none"
        pc_ = rng.sample([z for z in cs if z != white], 2)
        for i in range(n):
            u = x + (i - (n - 1) / 2) * s * 1.38
            if paint == "star":
                k.put(_clip(k.poly(_star(u, y - s * 0.35, s * 1.62, 4, 0.42)), k.clip, AND), pc_[i % 2])
            elif paint == "diamond":
                k.put(_clip(k.poly([(u, y - s * 2.0), (u + s * 0.72, y - s * 0.35), (u, y + s * 1.3), (u - s * 0.72, y - s * 0.35)]), k.clip, AND), pc_[i % 2])
            elif paint == "disc":
                k.put(_clip(k.ell(u, y - s * 0.35, s * 0.86, s * 1.24), k.clip, AND), pc_[i % 2])
        for i in range(n):
            u = x + (i - (n - 1) / 2) * s * 1.38
            if wink and i:
                k.put(pen(k, [(u - s * 0.5, y - s * 0.1), (u, y - s * 0.35), (u + s * 0.5, y - s * 0.1)], r * 0.05), ink)
            else:
                eye(u, y - s * 0.35, s, look)
        my = y + s * 0.95
        if clown:                                                             # a red nose under the eyes
            my += s * 0.3
        q = rng.choice(["smile", "open", "tongue", "small", "teeth"] if not clown else ["open", "tongue", "teeth", "teeth"])
        w = r * rng.uniform(0.24, 0.42)
        if q == "smile":
            k.put(pen(k, [(x - w + 2 * w * t, my + w * 0.5 * math.sin(math.pi * t)) for t in (i / 16 for i in range(17))], r * 0.055), ink)
        elif q == "small":
            k.put(k.ell(x, my + r * 0.05, r * 0.08, r * 0.1), ink)
        else:
            M = k.poly([(x - w, my)] + [(x + w * math.cos(t), my + w * 0.95 * math.sin(t)) for t in (math.pi - math.pi * i / 30 for i in range(31))])
            k.put(M, ink)
            T = _clip(k.ell(x + w * 0.1, my + w * 0.85, w * 0.6, w * 0.48), M, AND)
            if T:
                k.put(T, "#FF6F8E")
            if q == "teeth":
                T = _clip(k.poly(_rect(x - w * 0.7, my - 1, x + w * 0.7, my + w * 0.24)), M, AND)
                if T:
                    k.put(T, white)
            if q == "tongue":
                T = k.poly(smooth([(x + w * 0.0, my + w * 0.5), (x + w * 0.5, my + w * 0.5), (x + w * 0.62, my + w * 1.3), (x + w * 0.25, my + w * 1.6), (x - w * 0.08, my + w * 1.25)], True, 8))
                put(T, "#FF5C7A", lw * 0.8)
                k.put(pen(k, [(x + w * 0.27, my + w * 0.65), (x + w * 0.27, my + w * 1.2)], r * 0.025), ink)
        if clown:
            put(k.ell(x, my - s * 0.42, s * 0.42), "#F0243C")
            k.put(k.ell(x - s * 0.14, my - s * 0.57, s * 0.1, s * 0.07), white)
        for z in (-1, 1):
            if rng.random() < 0.7 and q != "small":
                k.put(k.ell(x + z * r * 0.58, my - r * 0.02, r * 0.09, r * 0.07), "#FF5C7A")

    def from_top(P, r):
        from .geoart20 import _drips
        return _drips(k, rng, P, r * 1.9, True, False, 1.1, 1.5) if P else P

    def hat(x, y, r, c):
        t = rng.choice([-0.25, 0.0, 0.25])
        G = lambda pts: _clip(k.poly(_rot(pts, t, x, y)), k.clip, AND)
        o = rng.choice([z for z in cs if z != c])
        q = rng.choice(["cone", "cone", "bowler", "top"])
        if q == "cone":
            C_ = G([(x - 0.3 * r, y + 0.08 * r), (x, y - 0.72 * r), (x + 0.3 * r, y + 0.08 * r)])
            put(C_, c)
            for z in (0.25, 0.6):
                S = _clip(G(_rect(x - r, y - 0.72 * r + 0.8 * z * r, x + r, y - 0.72 * r + (0.8 * z + 0.12) * r)), C_, AND) if C_ else None
                if S:
                    k.put(S, o)
            put(G([(x + 0.13 * r * math.cos(b), y - 0.74 * r + 0.13 * r * math.sin(b)) for b in (TAU * i / 30 for i in range(30))]), "#FFFFFF")
        else:
            h = 0.36 if q == "bowler" else 0.5
            top = [(x + 0.27 * r * math.cos(b), y - (h - 0.27) * r + 0.27 * r * math.sin(b)) for b in (math.pi + math.pi * i / 24 for i in range(25))] if q == "bowler" else [(x - 0.29 * r, y - h * r), (x + 0.29 * r, y - h * r)]
            put(G([(x - 0.25 * r, y)] + top + [(x + 0.25 * r, y)]), c)
            put(G([(x + 0.46 * r * math.cos(b), y + 0.02 * r + 0.08 * r * math.sin(b)) for b in (TAU * i / 40 for i in range(40))]), c)
            k.put(G(_rect(x - 0.25 * r, y - 0.17 * r, x + 0.25 * r, y - 0.07 * r)), o)

    def deck(P, x, y, r, c):
        """Stripes, spots, sprinkles or squiggles on a body."""
        o = rng.choice([q for q in cs + [ink] if q != c])
        q = rng.choice(["plain", "plain", "spots", "stripes", "sprinkles", "squiggle", "cow"])
        S = []
        if q == "spots":
            for i in range(-6, 7):
                for j in range(-6, 7):
                    S += k.ell(x + (i + 0.5 * (j % 2)) * r * 0.36, y + j * r * 0.32, r * 0.07)
        elif q == "stripes":
            for i in range(-6, 7):
                S += k.poly(_rot(_rect(x - 2 * r, y + i * r * 0.44, x + 2 * r, y + i * r * 0.44 + r * 0.2), 0.7, x, y))
        elif q in ("sprinkles", "squiggle", "cow"):
            for _ in range(26):
                u, v, a = x + rng.uniform(-1.3, 1.3) * r, y + rng.uniform(-1.3, 1.5) * r, rng.uniform(0, TAU)
                if q == "sprinkles":
                    S += k.poly(_rot(_rect(u - r * 0.12, v - r * 0.03, u + r * 0.12, v + r * 0.03), a, u, v))
                elif q == "squiggle":
                    S += pen(k, _rot([(u + r * 0.16 * (t - 0.5), v + r * 0.05 * math.sin(t * TAU)) for t in (i / 10 for i in range(11))], a, u, v), r * 0.06)
                else:
                    S += k.poly(smooth([(u + r * 0.15 * rng.uniform(0.6, 1.3) * math.cos(t), v + r * 0.12 * rng.uniform(0.6, 1.3) * math.sin(t)) for t in (TAU * i / 7 for i in range(7))], True, 6))
        S = _clip(_union(S), P, AND) if S else None
        if S:
            k.put(S, o)
    L = []                                                                    # large ones first, then others wherever there is room
    for _ in range(1500):
        q = len(L)
        r = rng.uniform(0.2, 0.27) if q < 4 * X * Y else rng.uniform(0.11, 0.17) if q < 12 * X * Y else rng.uniform(0.06, 0.09)
        x, y = rng.uniform(-0.02, X + 0.02), rng.uniform(0.02, Y)
        if all(math.hypot(x - a, y - b) > (r + e) * (0.86 if min(r, e) > 0.1 else 0.95) for a, b, e in L):
            L.append((x, y, r))
        if q > 26 * X * Y:
            break
    L.sort(key=lambda q: q[1] + q[2] * 0.4)
    done, last = [], None
    faces = []
    for x, y, r in L:
        P, q = body(x, y, r)
        P = _clip(P, k.clip, AND)
        if not P:
            continue
        c = rng.choice([z for z in cs if z != last])
        last = c
        oc = rng.choice([z for z in cs if z != c])
        if line and q != "worm" and r > 0.095 and (clown or melt or rng.random() < 0.5) and rng.random() < 0.62:       # rubber arms with white gloves
            for z in (-1, 1):
                up = rng.random() < 0.6
                hx_, hy_ = x + z * 1.32 * r, y + (-0.5 if up else 0.75) * r
                A_ = smooth([(x + z * 0.6 * r, y + 0.42 * r), (x + z * 1.12 * r, y + (0.55 if up else 0.3) * r), (hx_, hy_)], False, 14)
                k.put(_clip(pen(k, A_, 0.12 * r), k.clip, AND), ink)
                a_ = -math.pi / 2 + z * 0.35 if up else math.pi / 2 - z * 0.3
                G_ = k.ell(hx_, hy_, 0.17 * r)
                for t, e, L_ in ((-0.55, 0.062, 0.27), (0.0, 0.066, 0.31), (0.55, 0.062, 0.27), (-1.5 * z * (1 if up else -1), 0.06, 0.22)):
                    G_ += pen(k, [(hx_, hy_), (hx_ + L_ * r * math.cos(a_ + t), hy_ + L_ * r * math.sin(a_ + t))], 2 * e * r)
                put(_clip(_union(G_), k.clip, AND), white)
                C_ = pen(k, [(hx_ - 0.19 * r * math.cos(a_) - 0.11 * r * math.sin(a_), hy_ - 0.19 * r * math.sin(a_) + 0.11 * r * math.cos(a_)), (hx_ - 0.19 * r * math.cos(a_) + 0.11 * r * math.sin(a_), hy_ - 0.19 * r * math.sin(a_) - 0.11 * r * math.cos(a_))], 0.1 * r)
                put(_clip(C_, k.clip, AND), white)
        if clown and q != "worm":                                             # wild hair at both sides, a hat, sometimes a ruff
            hy = y - 0.25 * r
            w = {"cone": 0.5, "drop": 0.62, "star": 0.72, "arch": 0.78, "ghost": 0.82}.get(q, 0.95) * r
            H_ = []
            style = rng.choice(["puffs", "puffs", "spikes", "balls", "curls"])
            for z in (-1, 1):
                if style == "puffs":
                    for u, v, e in ((0.05, 0.12, 0.3), (0.28, -0.12, 0.3), (0.22, 0.32, 0.24)):
                        H_ += k.ell(x + z * (w + u * r), hy + v * r, e * r)
                elif style == "balls":
                    H_ += k.ell(x + z * (w + 0.22 * r), hy + 0.05 * r, 0.36 * r)
                elif style == "curls":
                    for j in range(5):
                        H_ += k.ell(x + z * (w + (0.12 + 0.12 * math.sin(j * 1.5)) * r), hy + (-0.35 + 0.24 * j) * r, 0.19 * r)
                else:
                    for j in range(5):
                        t = -0.9 + 0.45 * j
                        T = k.poly([(x + z * (w - 0.25 * r) - z * 0.16 * r * math.sin(t), hy + 0.35 * r * math.sin(t) + 0.16 * r * math.cos(t)), (x + z * (w + 0.62 * r * math.cos(t)), hy + 0.75 * r * math.sin(t)), (x + z * (w - 0.25 * r) + z * 0.16 * r * math.sin(t), hy + 0.35 * r * math.sin(t) - 0.16 * r * math.cos(t))])
                        H_ += [p if pc.Orientation(p) else p[::-1] for p in T]
            H_ = _clip(_union(H_), k.clip, AND)
            put(from_top(H_, r) if melt else H_, oc)
        if melt:
            P = _clip(from_top(P, r), k.clip, AND)
        put(P, c)
        if line:
            deck(P, x, y, r, c)
            hl = _clip(pen(k, [(x + r * 0.74 * math.cos(t), y - (0.1 if q != "cone" else -0.2) * r + r * 0.74 * math.sin(t)) for t in (math.pi * (1.12 + 0.26 * i / 10) for i in range(11))], r * 0.07), P, AND)
            if hl and q in ("blob", "cloud", "ghost", "arch", "drop"):
                k.put(hl, white)
            face(x, y + (0.25 * r if q in ("cone", "drop") else 0), r)
            if clown:
                hat(x, y - {"cone": 1.12, "drop": 0.85, "cloud": 0.82, "flower": 1.0, "star": 1.05, "bean": 0.78, "worm": 0.72, "ghost": 1.0, "arch": 0.95}.get(q, 0.9) * r, r, oc)
        else:
            for O, oc in done:                                                # where two overlap a third colour shows
                I = _clip(P, O, AND)
                if I:
                    k.put(I, rng.choice([z for z in cs if z not in (c, oc)]))
            done.append((P, c))
            faces.append((x, y + (0.25 * r if q in ("cone", "drop") else 0), r))
    for f in faces:
        face(*f)
    if clown:
        title = "Crowd Of Funny Cartoon Clowns With Big Vintage Pie Cut Eyes, Red Noses, Party Hats And Wild Hair, Trippy Doodle Pop Art, Bold Colorful Background"
        return doc, _out("clown_toons", "Cartoon Clown Crowd", title, ["Funny Cartoon Clowns", "Retro Eyes Clown Crowd", "Trippy Clown Doodles"], "Blobs, clouds and cones dressed as clowns, with old cartoon eyes and red noses, crowd the page.", ["clown", "cartoon", "characters", "funny", "retro", "rubber hose", "doodle", "trippy", "pop art", "eyes", "circus", "sticker"], cs, bg)
    if melt:
        title = "Melting Cartoon Characters With Big Vintage Pie Cut Eyes, Dripping Blobs And Clouds, Trippy Doodle Pop Art, Bold Colorful Background"
        return doc, _out("toon_melt", "Melting Cartoon Crowd", title, ["Melting Cartoon Characters", "Dripping Retro Doodles", "Trippy Melting Blobs"], "Blobs, clouds and cones with old cartoon eyes melt and drip over each other.", ["melting", "drip", "cartoon", "characters", "funny", "retro", "rubber hose", "doodle", "trippy", "pop art", "eyes"], cs, bg)
    title = "Crowd Of Funny Cartoon Characters With Big Vintage Eyes, Blobs, Clouds, Cones And Flowers, Trippy Doodle Pop Art, Bold Colorful Background"
    return doc, _out("toon_jumble", "Cartoon Character Jumble", title, ["Funny Cartoon Crowd", "Trippy Retro Characters", "Vintage Eyes Doodles"], "Blobs, clouds, cones and flowers with old cartoon eyes crowd the page.", ["cartoon", "characters", "funny", "retro", "rubber hose", "doodle", "trippy", "pop art", "eyes", "sticker"], cs, bg)


# ---------------------------------------------------------------- one bold composition
STACK = [("#AC8ADB", "#0B0B0B", ["#05CBBB", "#F2B33D", "#F59BD0", "#8A66D0", "#FFFFFF"]), ("#FFD166", "#111827", ["#EF476F", "#06D6A0", "#118AB2", "#FFFFFF", "#F78C6B"]), ("#F5F0E6", "#141414", ["#FF5A5F", "#2F6BFF", "#FFC145", "#18B08C", "#F7A8C9"]), ("#0FA3A3", "#0A1E24", ["#FF6FB5", "#FFE14D", "#FF8A3D", "#FFFFFF", "#6C5CE7"]), ("#FF8FA8", "#2A0B2E", ["#3FC1C9", "#FFF35C", "#7A3FF2", "#FFFFFF", "#FF5C39"])]


def clown_toons(rng, W, H, pal=None):
    return toon_jumble(rng, W, H, pal, True, rng.random() < 0.5)


def toon_melt(rng, W, H, pal=None):
    return toon_jumble(rng, W, H, pal, False, True)


def bold_stack(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, STACK)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    cx, cy = X / 2, Y / 2
    s = 0.6
    d = (rng.choice([-1, 1]) * 0.016, 0.02)
    lw = 0.005

    def tex(P, c):
        o = ink
        q = rng.choice(["plain", "crumbs", "stripes", "dots", "grid", "plain", "waves"])
        xs, ys = [u / SC / m for r in P for u, _ in r], [v / SC / m for r in P for _, v in r]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        S = []
        if q == "crumbs":
            for _ in range(int((x1 - x0) * (y1 - y0) * 2600)):
                x, y, a = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, TAU)
                S += pen(k, [(x, y), (x + 0.008 * math.cos(a), y + 0.008 * math.sin(a)), (x + 0.011 * math.cos(a + 0.9), y + 0.011 * math.sin(a + 0.9))], 0.0038) if rng.random() < 0.7 else k.ell(x, y, 0.0026)
        elif q == "stripes":
            for i in range(-60, 60):
                S += k.poly(_rot(_rect(cx - 1.5, cy + i * 0.026, cx + 1.5, cy + i * 0.026 + 0.012), 0.4, cx, cy))
        elif q == "dots":
            for i in range(int((x1 - x0) / 0.026) + 1):
                for j in range(int((y1 - y0) / 0.026) + 1):
                    S += k.ell(x0 + i * 0.026 + 0.013 * (j % 2), y0 + j * 0.026, 0.0055)
        elif q == "grid":
            for i in range(-50, 50):
                S += k.poly(_rect(cx + i * 0.03, y0, cx + i * 0.03 + 0.004, y1)) + k.poly(_rect(x0, cy + i * 0.03, x1, cy + i * 0.03 + 0.004))
        elif q == "waves":
            for i in range(-30, 30):
                S += pen(k, [(x0 + (x1 - x0) * t, cy + i * 0.034 + 0.008 * math.sin(t * (x1 - x0) * 160)) for t in (j / 80 for j in range(81))], 0.006)
        S = _clip(_union(S), P, AND) if S else None
        if S:
            k.put(S, o)

    def add(P, c, t=True, shadow=True):
        if shadow:
            k.put(_union([[(int(u + d[0] * m * SC * j / 6), int(v + d[1] * m * SC * j / 6)) for u, v in r] for j in range(7) for r in P]), ink)
        k.put(_off(P, lw * m / 2, pc.JT_MITER), ink)
        k.put(P, c)
        if t:
            tex(P, c)
    c = cs[:]
    rng.shuffle(c)
    if rng.random() < 0.6:                                                    # a striped disc behind everything
        D = k.ell(cx + rng.uniform(-0.16, 0.16), cy - rng.uniform(0.05, 0.16), 0.2)
        S = _clip(_union([r for i in range(-20, 20) for r in k.poly(_rot(_rect(cx - 1, cy + i * 0.034, cx + 1, cy + i * 0.034 + 0.015), 0.25, cx, cy))]), D, AND)
        k.put(S, ink)
    n = rng.choice([8, 9, 10, 11])
    for i in range(n):
        q = rng.choice(["tri", "tri", "disc", "bar", "half", "box", "zig", "ring", "stick", "arc"]) if i else rng.choice(["tri", "disc", "box"])
        r = s * (0.95 - 0.07 * i) * rng.uniform(0.7, 1.0)
        a = rng.uniform(0, TAU)
        e = 0.05 + 0.02 * i
        x, y = cx + rng.uniform(-1, 1) * e * 1.9 * X ** 0.8, cy + rng.uniform(-1, 1) * e * 1.9 * Y ** 0.8
        col = c[i % len(c)]
        if q == "tri":
            add(k.poly([(x + r * math.cos(a + z), y + r * math.sin(a + z)) for z in (0, 2.0, 3.7)]), col)
        elif q == "disc":
            add(k.ell(x, y, r * 0.5), col, shadow=rng.random() < 0.5)
        elif q == "half":
            add(k.poly([(x + r * 0.6 * math.cos(a + math.pi * z / 40), y + r * 0.6 * math.sin(a + math.pi * z / 40)) for z in range(41)]), col)
        elif q == "box":
            add(k.poly(_rot(_rect(x - r * 0.55, y - r * 0.4, x + r * 0.55, y + r * 0.4), a, x, y)), col)
        elif q == "ring":
            add(_clip(k.ell(x, y, r * 0.45), k.ell(x, y, r * 0.25), SUB), col, False)
        elif q == "zig":
            add(_union(pen(k, _rot([(x + (z - 3) * r * 0.22, y + (0.1 if z % 2 else -0.1) * r) for z in range(7)], a, x, y), r * 0.1, False, False)), col, False)
        elif q == "arc":
            add(_union(pen(k, [(x + r * 0.5 * math.cos(a + 2.6 * z / 30), y + r * 0.5 * math.sin(a + 2.6 * z / 30)) for z in range(31)], r * 0.12, False, False)), col, False)
        elif q == "bar":
            for z in (0, 1):
                add(k.poly(_rot(_rect(x - r * 0.9 + z * 0.03, y + z * 0.045, x + r * 0.9 + z * 0.03, y + 0.022 + z * 0.045), round(a) * 0.5, x, y)), col, False)
        else:                                                                 # a black and white stick
            A = _rect(x - 0.026, y - r * 0.85, x + 0.026, y + r * 0.85)
            add(k.poly(_rot(A, a, x, y)), "#FFFFFF", False)
            for z in range(0, 9, 2):
                k.put(k.poly(_rot(_rect(x - 0.026, y - r * 0.85 + z * r * 1.7 / 9, x + 0.026, y - r * 0.85 + (z + 1) * r * 1.7 / 9), a, x, y)), ink)
    title = "Bold Eighties Geometric Composition With Triangles, Terrazzo Texture, Stripes And Black Drop Shadows, Retro Postmodern Pop Design, Fun Nineties Background"
    return doc, _out("bold_stack", "Eighties Shape Stack", title, ["Eighties Shape Stack", "Postmodern Geometry", "Retro Nineties Graphic"], "Triangles, discs, bars and sticks with textures and hard black shadows are stacked in the middle of a plain page.", ["80s", "90s", "postmodern", "geometric", "retro", "terrazzo", "pop", "shadow", "fun"], cs, bg)


# ---------------------------------------------------------------- a sunny facade
TOWN = [("#48A9D8", ["#E86A00", "#2E8CCB", "#F0AE17", "#F0ECDC", "#DB1430"], "#2B1030", "#3E5F7C"), ("#F7B7A3", ["#2A9D8F", "#F4F1E8", "#E76F51", "#264653", "#E9C46A"], "#1B2B34", "#8A6A5C"), ("#BFE3F2", ["#F28CA8", "#FFFFFF", "#5C6CC8", "#FFC857", "#3FA796"], "#2A2350", "#7A86A8"), ("#FFD27A", ["#D8432F", "#FFF6E6", "#1F6E8C", "#F2994A", "#5A3A6B"], "#241A30", "#6B5A52"), ("#2F5DAA", ["#F4F1E8", "#F25C54", "#F7B267", "#7CC6C3", "#1D3461"], "#0E1A38", "#22335C")]


def sunny_facade(rng, W, H, pal=None):
    sky, cs, dark, street = _colors(rng, TOWN)
    doc, k, X, Y, m = _start(W, H, sky, dark, "House")
    g = Y * 0.93
    sun = rng.choice([1, -1])
    shade = lambda c: mix(c, dark, 0.42)
    glass = mix(dark, sky, 0.3)
    x = -0.05
    prev = None
    blocks = []
    while x < X + 0.02:
        w = rng.uniform(0.2, 0.46)
        h = rng.uniform(0.34, 0.8) * min(1.1, Y * 0.9)
        c = rng.choice([q for q in cs if q != prev])
        prev = c
        blocks.append((x, w, h, c))
        x += w
    for i, (x, w, h, c) in enumerate(blocks):
        y = g - h
        B = k.poly(_rect(x, y, x + w, g))
        keep, k.clip = k.clip, _clip(B, k.clip, AND)
        if not k.clip:
            k.clip = keep
            continue
        k.put(B, c)
        c2 = rng.choice([q for q in cs if q != c])
        look = rng.choice(["panels", "band", "plain", "cut"])
        if look == "panels":
            n = max(3, int(w / 0.07))
            for q in range(1, n):
                k.put(k.poly(_rect(x + w * q / n, y, x + w * q / n + 0.0016, g)), shade(c))
        elif look == "band":
            k.put(k.poly(_rect(x, y + h * 0.45, x + w, y + h * 0.62)), c2)
        elif look == "cut":
            k.put(k.poly(_rect(x, y + h * 0.5, x + w * 0.5, g)), c2)
        # windows, each with the shadow of its own frame
        rows = max(1, int(h / 0.2))
        kind = rng.choice(["port", "wide", "slots", "square"])
        for r in range(rows):
            wy = y + 0.07 + r * (h - 0.1) / rows
            if r == rows - 1 and rows > 1:
                break
            if kind == "port":
                R = min(0.052, w * 0.16)
                for q in range(max(1, int(w / 0.2))):
                    u = x + w * (q + 0.5) / max(1, int(w / 0.2))
                    k.put(k.ell(u, wy + R, R * 1.18), "#F4F7F7")
                    k.put(k.ell(u, wy + R, R), glass)
                    k.put(_clip(k.ell(u, wy + R, R), k.ell(u + sun * R * 0.25, wy + R * 1.3, R), SUB), dark)
                    k.put(k.poly(_rect(u - 0.001, wy, u + 0.001, wy + 2 * R)), "#F4F7F7")
            elif kind == "wide":
                k.put(k.poly(_rect(x + w * 0.14, wy, x + w * 0.86, wy + 0.075)), glass)
                k.put(k.poly(_rect(x + w * 0.14, wy, x + w * 0.86, wy + 0.022)), dark)
                for q in range(1, 4):
                    k.put(k.poly(_rect(x + w * (0.14 + 0.18 * q), wy, x + w * (0.14 + 0.18 * q) + 0.0025, wy + 0.075)), "#F4F7F7")
            elif kind == "slots":
                n = max(3, int(w / 0.06))
                for q in range(n):
                    u = x + w * (q + 0.32) / n
                    k.put(k.poly(_rect(u, wy, u + w / n * 0.38, wy + 0.11)), glass if (q + r) % 3 else mix(c2, WHITE, 0.4))
                    k.put(k.poly([(u, wy), (u + w / n * 0.38, wy), (u + w / n * 0.38 if sun < 0 else u, wy + 0.05)]), dark)
            else:
                n = max(1, int(w / 0.13))
                for q in range(n):
                    u = x + w * (q + 0.5) / n
                    k.put(k.poly(_rect(u - 0.034, wy - 0.004, u + 0.034, wy + 0.076)), "#F4F7F7")
                    k.put(k.poly(_rect(u - 0.029, wy, u + 0.029, wy + 0.071)), glass)
                    k.put(k.poly([(u - 0.029, wy), (u + 0.029, wy), (u - 0.029 * sun, wy + 0.05)]), dark)
                    if (q + r) % 2:
                        for z in range(5):
                            k.put(k.poly(_rect(u - 0.022 + z * 0.0095, wy + 0.02, u - 0.018 + z * 0.0095, wy + 0.071)), mix(glass, WHITE, 0.6))
        # the ground floor: a door, an awning or a stair
        q = rng.choice(["door", "awning", "stair", "door", "garage"])
        if q == "door":
            u = x + w * rng.uniform(0.25, 0.6)
            k.put(k.poly(_rect(u, g - 0.15, u + 0.075, g)), c2)
            k.put(k.poly([(u, g - 0.15), (u + 0.075, g - 0.15), (u + (0 if sun > 0 else 0.075), g - 0.02)]), shade(c2))
            k.put(k.ell(u + 0.062, g - 0.07, 0.004), "#F4F7F7")
        elif q == "awning":
            k.put(k.poly(_rect(x + w * 0.1, g - 0.14, x + w * 0.9, g)), glass)
            k.put(k.poly(_rect(x + w * 0.1, g - 0.14, x + w * 0.9, g - 0.075)), dark)
            for z in range(8):
                u0, u1 = x + w * (0.06 + 0.11 * z), x + w * (0.06 + 0.11 * (z + 1))
                k.put(k.poly([(u0 + w * 0.02, g - 0.175), (u1 + w * 0.0, g - 0.175), (u1, g - 0.115), (u0, g - 0.115)]) + k.poly([((u0 + u1) / 2 + (u1 - u0) / 2 * math.cos(t), g - 0.116 + 0.012 * math.sin(t)) for t in (math.pi * j / 10 for j in range(11))]), "#F4F7F7" if z % 2 else c2)
        elif q == "stair":
            a, b = (x, x + w) if rng.random() < 0.5 else (x + w, x)
            k.put(k.poly(_rect(x, g - 0.26, x + w, g)), dark)
            k.put(k.poly(_rect(x, g - 0.13, x + w, g)), mix(c2, dark, 0.1))
            k.put(k.poly([(a, g - 0.33), (b, g - 0.12), (b, g), (b + (a - b) * 0.24, g), (a, g - 0.17)]), c)
        else:
            k.put(k.poly(_rect(x + w * 0.16, g - 0.15, x + w * 0.84, g)), mix(c2, WHITE, 0.25))
            for z in range(6):
                k.put(k.poly(_rect(x + w * 0.16, g - 0.15 + z * 0.025, x + w * 0.84, g - 0.147 + z * 0.025)), shade(c2))
        k.clip = keep
        # the taller neighbour throws its shadow over this wall
        j = i - 1 if sun > 0 else i + 1
        if 0 <= j < len(blocks) and blocks[j][2] > h + 0.03:
            e = x if sun > 0 else x + w
            H2 = blocks[j][2]
            ln = min(w * 0.95, (H2 - h) * 0.8 + 0.08)
            S = _clip(k.poly([(e, y - 0.001), (e + sun * min(ln, (H2 - h) * 0.6), y - 0.001), (e + sun * ln, y + 0.12), (e + sun * ln * 0.55, g), (e, g)]), _clip(B, k.clip, AND), AND)
            if S:
                k.put(S, shade(c))
        k.put(k.poly(_rect(x - 0.004, y - 0.009, x + w + 0.004, y)), mix(c, WHITE, 0.55))
        if rng.random() < 0.5:                                                # something on the roof
            u = x + w * rng.uniform(0.25, 0.7)
            q = rng.choice(["tank", "pipe", "aerial", "box"])
            if q == "tank":
                k.put(k.poly(_rect(u, y - 0.075, u + 0.06, y - 0.02)) + k.poly([(u - 0.004, y - 0.075), (u + 0.03, y - 0.1), (u + 0.064, y - 0.075)]), c2)
                k.put(k.poly(_rect(u + 0.004, y - 0.02, u + 0.009, y - 0.009)) + k.poly(_rect(u + 0.05, y - 0.02, u + 0.055, y - 0.009)), dark)
            elif q == "pipe":
                k.put(pen(k, [(u, y - 0.009), (u, y - 0.06), (u + 0.03, y - 0.06)], 0.011), c2)
            elif q == "aerial":
                k.put(pen(k, [(u, y - 0.009), (u, y - 0.09)], 0.003) + pen(k, [(u - 0.022, y - 0.08), (u + 0.022, y - 0.08)], 0.003) + pen(k, [(u - 0.014, y - 0.065), (u + 0.014, y - 0.065)], 0.003), dark)
            else:
                k.put(k.poly(_rect(u, y - 0.05, u + 0.08, y - 0.009)), mix(c2, WHITE, 0.2))
                k.put(k.poly(_rect(u + (0.05 if sun < 0 else 0), y - 0.05, u + (0.08 if sun < 0 else 0.03), y - 0.009)), shade(c2))
    k.put(k.poly(_rect(0, g, X, Y)), street)
    k.put(k.poly(_rect(0, g, X, g + 0.008)), mix(street, WHITE, 0.4))
    for i in range(int(X / 0.16) + 1):
        k.put(k.poly(_rect(i * 0.16, (g + Y) / 2, i * 0.16 + 0.08, (g + Y) / 2 + 0.006)), mix(street, WHITE, 0.6))
    if rng.random() < 0.7:                                                    # a tree or two, a passer-by
        for _ in range(rng.choice([1, 2])):
            u = rng.uniform(0.1, X - 0.1)
            r = rng.uniform(0.045, 0.07)
            k.put(k.poly(_rect(u - 0.004, g - r * 2.2, u + 0.004, g + 0.004)), dark)
            O = k.ell(u, g - r * 2.6, r)
            k.put(O, "#3E9B6A")
            k.put(_clip(O, k.ell(u - sun * r * 0.4, g - r * 2.8, r), SUB), "#1F6B4A")
    _person(k, X * rng.uniform(0.15, 0.85), g + 0.012, 0.1, dark, rng.choice(cs), rng.choice(["walk", "dog", "hat", "child"]), rng.choice([1, -1]))
    seal(doc, W, H)
    title = "Colorful Modern Buildings In Bright Sunlight With Hard Shadows, Minimal Architecture Facade, Round Windows, Stairs And Awning, Flat Summer City Illustration"
    return doc, _out("sunny_facade", "Sunny Facades", title, ["Colorful Sunny Facades", "Minimal Architecture Shadows", "Flat Summer Street"], "Plain coloured buildings stand side by side in hard sunlight with sharp shadows.", ["architecture", "facade", "buildings", "shadow", "sunlight", "minimal", "street", "city", "summer", "windows"], cs, sky)


# ---------------------------------------------------------------- letters that turn to dust
DUST = [("#05060A", ["#FFFFFF", "#BFE3F5", "#5F93B8"]), ("#0B0616", ["#FFFFFF", "#FF9FD8", "#8C4BE0"]), ("#F5F2EA", ["#111111", "#3A3A3A", "#8A8478"]), ("#04110E", ["#EFFFF6", "#6FF0B8", "#1C8A66"]), ("#140604", ["#FFF6E0", "#FFB03A", "#E0401E"])]


def dust_letters(rng, W, H, pal=None):
    bg, cs = _colors(rng, DUST)
    doc, k, X, Y, m = _start(W, H, bg)
    ch = rng.choice([c for c in ALL if c not in "I1!"])
    g = ALL[ch]
    wd = max(x for s in g for x, _ in s)
    sh = min(0.6, (X - 0.4) / wd)
    x0, y0 = X / 2 - wd * sh / 2, Y / 2 - sh / 2
    S = _union([r for q in g for r in pen(k, [(x0 + x * sh, y0 + y * sh) for x, y in q], sh * 0.27, False, True)])
    cell = 0.0072
    a, b, ph = rng.uniform(0, TAU), rng.uniform(4, 7), rng.uniform(0, 6)
    hx, hy = X / 2 + 0.24 * math.cos(a), Y / 2 + 0.24 * math.sin(a)           # the letter dissolves on this side
    xs, ys = [u for r in S for u, _ in r], [v for r in S for _, v in r]
    inside = lambda x, y: sum(pc.PointInPolygon((int(x * m * SC), int(y * m * SC)), r) != 0 for r in S) % 2 == 1
    big, dots = [], {c: [] for c in cs}
    i0, i1, j0, j1 = int(min(xs) / SC / m / cell), int(max(xs) / SC / m / cell) + 1, int(min(ys) / SC / m / cell), int(max(ys) / SC / m / cell) + 1
    ring = lambda x, y, r: [(int((x + r * math.cos(t)) * m * SC), int((y + r * math.sin(t)) * m * SC)) for t in (TAU * z / 8 for z in range(8))]
    for j in range(j0, j1 + 1):
        for i in range(i0, i1 + 1):
            x, y = i * cell + (cell / 2 if j % 2 else 0), j * cell
            if not inside(x, y):
                continue
            t = max(0.0, 1 - math.hypot(x - hx, y - hy) / (0.34 + 0.06 * math.sin(b * y + ph)))
            if t <= 0:
                big.append(ring(x, y, cell * 0.66))
                continue
            q = t ** 1.5
            for z in range(1 if q > 0.12 else 2):                             # carried off along a swirling wind
                u, v = x, y
                n = int(27 * q * rng.random() ** 0.6)
                w = 0.0125 * (0.5 + q)
                for _ in range(n):
                    e = a + 1.5 * math.sin(b * v + ph) + 1.2 * math.cos(b * 0.8 * u - ph) + rng.uniform(-0.12, 0.12)
                    u, v = u + w * math.cos(e), v + w * math.sin(e)
                f = min(1, math.hypot(u - x, v - y) / 0.26)
                dots[cs[min(2, int(f * 3))]].append(ring(u, v, cell * (0.56 - 0.36 * f) * rng.uniform(0.7, 1.1)))
    for _ in range(int(500 * X * Y)):                                         # stray grains
        r = abs(rng.gauss(0, 0.24))
        t = rng.uniform(0, TAU)
        dots[cs[2]].append(ring(hx + r * math.cos(t), hy + r * math.sin(t), rng.uniform(0.0007, 0.0017)))
    for c in cs[::-1]:
        if dots[c]:
            k.put(_clip(_union(dots[c]), k.clip, AND), c)
    if big:
        k.put(_union(big), cs[0])
    nm = NAME.get(ch) or ("Number " if ch.isdigit() else "Letter ") + ch
    title = f"{nm} Dissolving Into Particles And Dust, Disintegration Effect Typography, Swirling Dots, Futuristic Digital Decay Background"
    return doc, _out("dust_letters", f"{nm} In Dust", title, [f"{nm} Turning To Dust", "Particle Typography", "Disintegration Effect"], "A heavy letter breaks up into a swirl of small dots on one side.", ["particles", "dust", "disintegration", "typography", "letter", "dispersion", "digital", "dots", "decay"], cs, bg)


STYLES = {"clear_bands": "Transparent crossing bands", "block_burst": "3D blocks bursting from a point", "ring_quarters": "Rainbow rings with quartered circle", "long_shadows": "Long shadows at dusk", "groovy_rays": "Groovy rays with a smiling face", "slat_spectrum": "Spectrum slats (kinetic op art)", 
          "hourglass_waves": "Sixties hourglass stripes", "groovy_drops": "Groovy paisley drops", "toon_jumble": "Cartoon characters jumble", "clown_toons": "Cartoon clowns with retro eyes", "toon_melt": "Melting cartoon crowd", "bold_stack": "Eighties shape stack", "sunny_facade": "Sunny building facades", "dust_letters": "Letters turning to dust"}
GENERATORS = {k: globals()[k] for k in STYLES}
