"""More melting clowns, and big old cartoon eyes with a slice cut out (own designs):
  melt_dither  - the melting clown shaded with square pixels
  melt_cmyk    - printed in see-through inks
  melt_bitmap, melt_wax_dither, melt_hatch, melt_repeat - two inks, bent, engraved, repeated
  melt_wax     - the whole face sags and stretches like warm wax
  melt_echo    - rainbow outlines run round the dripping shape until they fill the page
  melt_neon    - glowing lines on black
  melt_treats  - clown faces as ice lollies and scoops that melt in the sun
  clown_hose   - a 1930s cartoon clown with rubber arms and white gloves
  toon_eyes    - a wall of retro eyes that look in every direction
  toon_tiles   - one big face in every tile"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _out, _page, _rot
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import POP, TAGS, _clown, _drips, _ground, _merge, _palette, _places, _spec, _star, clown_cmyk, clown_dither, clown_hatch, clown_repeat
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC

RAIN = ["#FF2E63", "#FF8A1F", "#FFD400", "#3DDC84", "#19B8F2", "#6A3DF0", "#FF5CC8"]


def _waxer(rng, x, y, s, m):
    """Bends regions of a clown at (x, y) as if it were warm wax: the top holds, everything below sinks and sways."""
    w = [(rng.uniform(5, 9), rng.uniform(0, TAU), rng.uniform(0.5, 1)) for _ in range(3)]
    lean, sw, sp = rng.uniform(-0.22, 0.22), rng.uniform(0.03, 0.07), rng.uniform(0, TAU)

    def at(px, py):
        u, v = (px / SC / m - x) / s, (py / SC / m - y) / s
        t = max(0.0, v + 0.42)
        f = sum(a * math.sin(q * u + p) for q, p, a in w) / 2.2
        v2 = v + t ** 1.7 * (0.32 + 0.42 * f)
        u2 = u * (1 + 0.1 * t) + lean * t * t * 0.8 + sw * math.sin(7 * v2 + sp + 2 * u) * min(1, t * 1.4)
        return int((x + u2 * s) * m * SC), int((y + v2 * s) * m * SC)
    return lambda P: _merge([[at(*q) for q in r] for r in _fine(P, 0.02 * s * m * SC)])


def melt_dither(rng, W, H, pal=None):
    return clown_dither(rng, W, H, pal, True)


#        two inks only: ground, its second tone, light, mid, dark, accent
BIT1 = [("#F2EEE3", "#15131A", "#F2EEE3", "#15131A", "#15131A", "#15131A"), ("#101014", "#F4F1E8", "#F4F1E8", "#101014", "#101014", "#101014"), ("#FFD21F", "#1A1030", "#FFF3B8", "#1A1030", "#1A1030", "#E3123F"), ("#FF5CA8", "#2B0A3D", "#FFE9F3", "#2B0A3D", "#2B0A3D", "#2B0A3D"), ("#B9F227", "#10240C", "#F3FFD6", "#10240C", "#10240C", "#FF3D6E"), ("#1F3BFF", "#EFF3FF", "#EFF3FF", "#1F3BFF", "#0A1466", "#FF4F4F"), ("#F0432B", "#1B0B0B", "#FFEBDD", "#1B0B0B", "#1B0B0B", "#1B0B0B")]


def melt_bitmap(rng, W, H, pal=None):
    doc, i = clown_dither(rng, W, H, pal, True, BIT1, _waxer if rng.random() < 0.6 else None, (70, 84, 100))
    return doc, dict(i, subject="Bitmap Melting Clown", style="melt_bitmap")


def melt_wax_dither(rng, W, H, pal=None):
    doc, i = clown_dither(rng, W, H, pal, True, None, _waxer)
    return doc, dict(i, subject="Dithered Wax Clown", style="melt_wax_dither")


def melt_hatch(rng, W, H, pal=None):
    return clown_hatch(rng, W, H, pal, True)


def melt_repeat(rng, W, H, pal=None):
    return clown_repeat(rng, W, H, pal, True)


def melt_cmyk(rng, W, H, pal=None):
    return clown_cmyk(rng, W, H, pal, True)


def _start(rng, W, H, bg, ink):
    doc, m = Doc(W, H, bg), min(W, H)
    doc.layer("Clown")
    k = Kit(doc, "Clown", ink)
    k.frame(0, 0, m, _page(W, H))
    return doc, k, W / m, H / m, m


def _fine(P, d):
    """The same rings with points at most d apart."""
    out = []
    for r in P:
        q = []
        for a, b in zip(r, r[1:] + r[:1]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / d))
            q += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        out.append(q)
    return out


def melt_wax(rng, W, H, pal=None):
    C = _colors(rng, POP)
    doc, k, X, Y, m = _start(rng, W, H, C[0], C[2])
    _ground(rng, k, X, Y, C[0], C[1], X / 2, Y * 0.45)
    for x, y, s in _places(rng, X, Y):
        y -= 0.1 * s
        s *= 0.92
        lw = 0.019 * s * m
        bend = _waxer(rng, x, y, s, m)

        def put(P, c, line=True):
            if not P:
                return
            P = bend(P)
            if line:
                P = _drips(k, rng, P, s, line, False, 1.3)
                k.put(_off(P, lw / 2, pc.JT_ROUND), C[2])
                P = _off(P, -lw / 2)
            if P:
                k.put(P, c)
        spec = _spec(rng)
        spec["pie"] = rng.random() < 0.6
        _clown(k, spec, x, y, s, _palette(C), put)
    title = "Clown Face Melting Like Warm Wax, Surreal Stretched And Warped Portrait With Drips, Trippy Psychedelic Pop Art Poster"
    return doc, _out("melt_wax", "Wax Clown", title, ["Warped Melting Clown", "Surreal Wax Clown Face", "Psychedelic Clown Portrait"], "A clown face sags, stretches and runs down the page like warm wax.", TAGS + ["melting", "surreal", "warped", "psychedelic", "trippy", "drip"], C[4:8], C[0])


#        paper, ink, bands from the inside out
ECHO = [("#140A2E", RAIN), ("#0D1230", ["#FF6B35", "#F7C59F", "#EFEFD0", "#2EC4B6", "#1A659E"]), ("#2A0A2E", ["#FF4D9D", "#FF9E3D", "#FFE05C", "#5CE1A9", "#4B7BFF"]), ("#1B1330", ["#F94144", "#F3722C", "#F9C74F", "#90BE6D", "#43AA8B", "#577590"]), ("#10231F", ["#FFF3D6", "#F25C54", "#F7B267", "#247BA0", "#70C1B3"]), ("#22103A", ["#FFFFFF", "#FF5CA8", "#7A3FF2", "#22C7F2"])]


def melt_echo(rng, W, H, pal=None):
    ink, *bands = [c for q in _colors(rng, ECHO) for c in (q if isinstance(q, (list, tuple)) else [q])]
    C = [ink, ink, ink, "#FFFDF6"] + rng.sample([c for c in bands if luminance(c) < 0.75] * 5, 5)
    C[4] = "#F0243C"
    doc, k, X, Y, m = _start(rng, W, H, ink, ink)
    A = []
    for x, y, s in _places(rng, X, Y):
        L = []
        s *= 0.84
        spec = _spec(rng)
        spec["pie"] = rng.random() < 0.6
        _clown(k, spec, x, y - 0.06 * s, s, _palette(C), lambda P, c, line=True: L.append((_drips(k, rng, P, s, line, c in (C[7], C[8]), 1.2), c, line)) if P else None)
        A.append((L, 0.02 * s * m))
    whole = _merge([r for L, lw in A for P, _c, line in L if line for r in _off(P, lw / 2, pc.JT_ROUND)])
    whole = [r for r in whole if pc.Orientation(r)]
    st = rng.choice([0.026, 0.034, 0.044])
    gap = rng.choice([0.0, 0.005, 0.006])
    n = int(math.hypot(X, Y) * 0.75 / st)
    rings = []
    P = _off(whole, 0.012 * m, pc.JT_ROUND)
    for i in range(n):
        P = pc.CleanPolygons(_off(P, st * m, pc.JT_ROUND), 0.3 * SC)
        P = [r for r in P if len(r) > 2]
        rings.append(P)
    for i in range(n - 1, -1, -1):
        if gap:
            k.put(_off(rings[i], gap * m / 2, pc.JT_ROUND), ink)
        k.put(rings[i], bands[i % len(bands)])
    k.put(_off(whole, 0.012 * m, pc.JT_ROUND), ink)
    for L, lw in A:
        for P, c, line in L:
            if line:
                k.put(_off(P, lw / 2, pc.JT_ROUND), ink)
                P = _off(P, -lw / 2)
            if P:
                k.put(P, c)
    title = "Melting Clown With Rainbow Echo Outlines, Psychedelic Sixties Contour Lines, Dripping Paint, Trippy Blacklight Poster Style Background"
    return doc, _out("melt_echo", "Rainbow Echo Clown", title, ["Psychedelic Clown Poster", "Rainbow Outline Clown", "Trippy Dripping Clown"], "Rainbow bands follow the outline of a dripping clown until they fill the whole page.", TAGS + ["melting", "psychedelic", "rainbow", "echo", "contour", "sixties", "trippy", "poster"], bands[:5], ink)


#        night, line colours: face, red, hair, hat, two more
NEON = [("#07060F", "#F4F6FF", "#FF2E63", "#19E3FF", "#FFE03D", "#FF4FD8", "#6CFF6A"), ("#0B0418", "#FFD9F3", "#FF3B5C", "#B14CFF", "#36F1CD", "#FFB02E", "#FF5CC8"), ("#03110E", "#E9FFE8", "#FF5A3C", "#7DFF4F", "#29D3FF", "#FFF04D", "#FF5CA8"), ("#12040A", "#FFE9D6", "#FF2A2A", "#FF8A1F", "#FFD23F", "#FF4F7B", "#5CE1FF")]


def melt_neon(rng, W, H, pal=None):
    bg, *n = _colors(rng, NEON)
    doc, k, X, Y, m = _start(rng, W, H, bg, bg)
    col = dict(zip(("face", "red", "hair", "hat", "a1", "a2"), n), ink="#FEFEFE")
    A = []
    glow = []
    for x, y, s in _places(rng, X, Y):
        L = []
        s *= 0.92
        spec = _spec(rng)
        spec["pie"] = rng.random() < 0.6
        _clown(k, spec, x, y - 0.05 * s, s, col, lambda P, c, line=True: L.append((_drips(k, rng, P, s, line, c in (n[4], n[5], n[1]), 1.2), c, line)) if P else None)
        A.append((L, s))
        glow += [r for P, _c, line in L if line for r in P]
    whole = [r for r in _merge(glow) if pc.Orientation(r)]
    a = rng.choice([n[2], n[4], n[5]])
    G, P = [], whole
    for i in range(1, 25):                                                    # light round the sign
        P = [r for r in pc.CleanPolygons(_off(P, 0.0075 * m, pc.JT_ROUND), 0.4 * SC) if len(r) > 2]
        G.append((P, mix(bg, a, 0.34 * (1 - i / 25) ** 1.6)))
    for P, c in G[::-1]:
        k.put(P, c)
    for L, s in A:
        w = 0.0125 * s * m
        for P, c, line in L:
            if c == "#FEFEFE":
                if line or len(P) > 3:
                    k.put(P, bg)
                else:
                    k.put(P, n[0])
                continue
            if not line and c == WHITE:
                k.put(P, mix(c, bg, 0.05))
                continue
            k.put(_off(P, w * 1.7, pc.JT_ROUND), mix(c, bg, 0.72))
            k.put(_off(P, w * 0.7, pc.JT_ROUND), c)
            Q = _off(P, -w * 0.7)
            if Q:
                k.put(_off(P, w * 0.16, pc.JT_ROUND), mix(c, WHITE, 0.6))    # the bright core of the tube
                R = _off(P, -w * 0.2)
                if R:
                    k.put(R, c)
                k.put(Q, mix(c, bg, 0.88 if c != n[1] else 0.7))
    title = "Neon Melting Clown On Black, Glowing Outline Portrait With Dripping Light, Blacklight Party Poster, Trippy Night Carnival Sign"
    return doc, _out("melt_neon", "Neon Clown", title, ["Neon Melting Clown", "Glowing Carnival Clown", "Blacklight Clown Poster"], "A dripping clown drawn with glowing neon lines on a black ground.", TAGS + ["melting", "neon", "glow", "blacklight", "night", "sign", "trippy"], n[1:6], bg)


# ---------------------------------------------------------------- old cartoon faces
def _pie(k, put, x, y, r, look, ink, wide=0.62, lid=None):
    """A tall eye whose pupil has a slice cut out. look: the way it looks, as an angle; lid: colour of a sleepy eyelid."""
    E = k.ell(x, y, r * wide, r)
    put(E, "#FFFFFF")
    u, v = x + 0.15 * r * math.cos(look) * wide / 0.62, y + 0.22 * r * math.sin(look)
    P = k.ell(u, v, r * wide * 0.66, r * 0.68)
    g = -0.75 if math.cos(look) >= -0.1 else math.pi + 0.75
    cut = k.poly([(u + 0.05 * r * math.cos(g), v + 0.05 * r * math.sin(g)), (u + 2 * r * math.cos(g - 0.36), v + 2 * r * math.sin(g - 0.36)), (u + 2 * r * math.cos(g + 0.36), v + 2 * r * math.sin(g + 0.36))])
    P = _clip(_clip(P, cut, SUB), E, AND)
    if P:
        k.put(P, ink)
    if lid:
        L = _clip(E, k.poly(_rot(_rect(x - 2 * r, y - 2 * r, x + 2 * r, y - 0.18 * r), 0.0, x, y)), AND)
        if L:
            put(L, lid)


def _clown_face(k, put, rng, x, y, r, ink, red, a, b, look=None):
    """Eyes, make-up, nose and mouth about r in radius."""
    look = rng.choice([0.4, 0.9, 1.4, 2.2, 2.8]) if look is None else look
    q = rng.choice(["disc", "star", "diamond"])
    for z, c in ((-1, a), (1, b)):
        u, v = x + z * r * 0.33, y - r * 0.3
        if q == "disc":
            k.put(k.ell(u, v, r * 0.34, r * 0.46), c)
        elif q == "star":
            k.put(k.poly([(u + (0.62 if i % 2 == 0 else 0.24) * r * math.sin(i * math.pi / 4), v - (0.62 if i % 2 == 0 else 0.24) * r * math.cos(i * math.pi / 4)) for i in range(8)]), c)
        else:
            k.put(k.poly([(u, v - 0.66 * r), (u + 0.32 * r, v), (u, v + 0.66 * r), (u - 0.32 * r, v)]), c)
        _pie(k, put, u, v, r * 0.35, look, ink, 0.66)
    w = r * 0.62
    N = 30
    put(k.poly([(x - w + 2 * w * i / N, y + 0.3 * r + 0.1 * r * math.sin(math.pi * i / N)) for i in range(N + 1)] + [(x + w - 2 * w * i / N, y + 0.3 * r + 0.62 * r * math.sin(math.pi * i / N) ** 0.85) for i in range(N + 1)]), red)
    w *= 0.76
    M = k.poly([(x - w + 2 * w * i / N, y + 0.36 * r + 0.11 * r * math.sin(math.pi * i / N)) for i in range(N + 1)] + [(x + w - 2 * w * i / N, y + 0.36 * r + 0.43 * r * math.sin(math.pi * i / N) ** 0.85) for i in range(N + 1)])
    k.put(M, ink)
    for S, c in ((k.ell(x + 0.05 * r, y + 0.86 * r, 0.26 * r, 0.2 * r), "#FF7A95"), (k.poly(_rect(x - w * 0.62, y, x + w * 0.62, y + 0.56 * r)), "#FFFFFF")):
        S = _clip(S, M, AND)
        if S:
            k.put(S, c)
    put(k.ell(x, y + 0.13 * r, 0.23 * r), red)
    k.put(k.ell(x - 0.08 * r, y + 0.05 * r, 0.055 * r, 0.04 * r), "#FFFFFF")


def _odd_eye(k, put, rng, x, y, r, look, ink, kind, c, wide=0.66):
    """One large cartoon eye of a certain kind; c: a colour that goes with its ground."""
    E = k.ell(x, y, r * wide, r)
    if kind in ("closed", "happy"):
        q = 1 if kind == "closed" else -1
        k.put(pen(k, [(x + r * wide * 0.92 * u, y + q * 0.42 * r * (1 - u * u)) for u in (i / 14 - 1 for i in range(29))], 0.15 * r), ink)
        if kind == "closed":
            for u in (-0.75, -0.25, 0.25, 0.75):
                v = 0.42 * r * (1 - u * u)
                k.put(pen(k, [(x + r * wide * u, y + v), (x + r * wide * u * 1.35, y + v + 0.34 * r)], 0.1 * r), ink)
        return
    if kind == "cross":
        put(E, "#FFFFFF")
        a = r * wide * 0.5
        k.put(_merge([q for z in (-1, 1) for q in pen(k, [(x - a, y - z * a * 1.3), (x + a, y + z * a * 1.3)], 0.2 * r)]), ink)
        return
    if kind == "lash":
        for j in range(5):
            t = -math.pi / 2 + (j - 2) * 0.36
            k.put(pen(k, [(x + r * wide * math.cos(t), y + r * math.sin(t)), (x + r * (wide + 0.42) * math.cos(t), y + r * 1.4 * math.sin(t))], 0.11 * r), ink)
    if kind in ("pie", "lash", "sleepy", "angry", "cry", "wide"):
        _pie(k, put, x, y, r, look, ink, wide)
    if kind == "sleepy":
        L = _clip(E, k.poly(_rect(x - 2 * r, y - 2 * r, x + 2 * r, y - 0.05 * r)), AND)
        put(L, c)
    elif kind == "angry":
        z = 1 if math.cos(look) >= 0 else -1
        put(_clip(E, k.poly([(x - 2 * r, y - 3 * r), (x + 2 * r, y - 3 * r), (x + 2 * r, y - (0.35 - 0.9 * z) * r), (x - 2 * r, y - (0.35 + 0.9 * z) * r)]), AND), c)
    elif kind == "cry":
        w = r * wide * 0.6
        T = k.poly([(x - w, y + 0.7 * r)] + [(x - w * (1 + 0.1 * i / 6), y + (0.7 + 0.13 * i) * r) for i in range(7)] + [(x - w * 1.12 * math.cos(t), y + 1.5 * r + 0.55 * w * math.sin(t)) for t in (math.pi * i / 16 for i in range(17))] + [(x + w, y + 0.7 * r)])
        put(_clip(T, E, SUB), "#4FC3F7")
        k.put(pen(k, [(x - w * 0.45, y + 1.12 * r), (x - w * 0.45, y + 1.4 * r)], 0.1 * r), "#FFFFFF")
    elif kind == "spiral":
        put(E, "#FFFFFF")
        n = 90
        k.put(_clip(pen(k, [(x + wide * r * 0.86 * i / n * math.cos(i * 0.21), y + r * 0.86 * i / n * math.sin(i * 0.21)) for i in range(n + 1)], 0.13 * r), E, AND), ink)
    elif kind in ("heart", "star"):
        put(E, "#FFFFFF")
        e = 0.031 * r
        S = k.poly([(x + e * 16 * math.sin(t) ** 3, y - e * 1.15 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 70 for i in range(70))]) if kind == "heart" else k.poly(_star(x, y, 0.6 * r, 5, 0.45))
        put(S, "#FF2E56" if kind == "heart" else "#FFC21F")
    elif kind == "iris":
        put(E, "#FFFFFF")
        u, v = x + 0.12 * r * math.cos(look), y + 0.16 * r * math.sin(look)
        for q, col in ((0.56, c), (0.4, mix(c, ink, 0.35)), (0.27, ink)):
            I_ = _clip(k.ell(u, v, q * r * wide / 0.66, q * r * 1.15), E, AND)
            k.put(I_, col)
        k.put(k.ell(u - 0.14 * r, v - 0.2 * r, 0.1 * r, 0.13 * r), "#FFFFFF")
    elif kind == "veins":
        _pie(k, put, x, y, r, look, ink, wide)
        for t in (0.35, 0.9, 2.2, 2.8, 3.9, 5.4):
            k.put(pen(k, [(x + r * wide * q * math.cos(t + 0.12 * (-1) ** i), y + r * q * math.sin(t + 0.12 * (-1) ** i)) for i, q in enumerate((0.93, 0.84, 0.76))], 0.035 * r), "#F0243C")


def _liner(k, ink, lw):
    def put(P, c, line=True):
        if P:
            if line:
                k.put(_off(P, lw * k.U / 2, pc.JT_ROUND), ink)
                P = _off(P, -lw * k.U / 2)
            if P:
                k.put(P, c)
    return put


#        page, pattern, ink, waffle, colours
TREATS = [("#FFD9E6", "#FFC2D6", "#2A0F2E", "#E9A15B", ["#FFF6E9", "#FF6FA5", "#5CCBE8", "#FFD84D", "#8A5CF0", "#6ED6A0"]), ("#8FE3E8", "#77D5DC", "#0F2440", "#F0A54A", ["#FFF9EE", "#FF5C7A", "#FFC93C", "#7A4DE8", "#FF8A3D", "#3FC58A"]), ("#FFCF4D", "#FFC22B", "#2B1330", "#C9773A", ["#FFFFFF", "#FF4F7B", "#2EB6D9", "#6C4CE0", "#3CC99A", "#FF7A3D"]), ("#3B2A8C", "#46349C", "#120A33", "#F2B05E", ["#FFF4E3", "#FF5CA8", "#37D6C7", "#FFD23F", "#FF7F50", "#8FD14F"])]


def melt_treats(rng, W, H, pal=None):
    bg, bg2, ink, waffle, cs = _colors(rng, TREATS)
    doc, k, X, Y, m = _start(rng, W, H, bg, ink)
    rng.choice([lambda: [k.put(k.poly(_rect(i * 0.12, 0, i * 0.12 + 0.06, Y)), bg2) for i in range(int(X / 0.12) + 1)], lambda: [k.put(k.ell((i + 0.5 * (j % 2)) * 0.1, j * 0.09, 0.02), bg2) for i in range(int(X / 0.1) + 2) for j in range(int(Y / 0.09) + 2)], lambda: [k.put(k.poly([(X / 2, Y / 2), (X / 2 + 3 * math.cos(TAU * i / 18), Y / 2 + 3 * math.sin(TAU * i / 18)), (X / 2 + 3 * math.cos(TAU * (i + 0.5) / 18), Y / 2 + 3 * math.sin(TAU * (i + 0.5) / 18))]), bg2) for i in range(18)]])()
    white, skins = cs[0], cs[1:]
    n = max(1, round(X / 0.52)) if X >= Y else rng.choice([1, 2])
    ny = 1 if X >= Y else max(1, round(Y / (X / n * 1.75)))
    kinds = [rng.choice(["pop", "cone", "drop", "swirl"]) for _ in range(n * ny)]
    for i in range(1, len(kinds)):
        if kinds[i] == kinds[i - 1]:
            kinds[i] = {"pop": "cone", "cone": "drop", "drop": "swirl", "swirl": "pop"}[kinds[i]]
    cw, ch = X / n, Y / ny
    s = min(cw * 0.95, ch * 0.56)
    put = _liner(k, ink, 0.02 * s)
    run = lambda P, q=1.0: _drips(k, rng, P, s * 1.05, True, False, q)
    for j in range(ny):
        for i in range(n):
            kind = kinds[j * n + i]
            x, y = (i + 0.5) * cw, (j + 0.5) * ch
            t = rng.uniform(-0.09, 0.09)
            G = lambda pts: k.poly(_rot(pts, t, x, y))
            c, h, a, b, red = *rng.sample(skins, 4), "#F0243C"
            face = white if rng.random() < 0.6 else mix(c, WHITE, 0.72)
            blob = lambda L: _merge([r for u, v, e in L for r in G([(x + u * s + e * s * math.cos(q), y + v * s + e * s * math.sin(q)) for q in (TAU * z / 60 for z in range(60))])])
            if kind == "swirl":                                               # soft ice in a wafer cup, a curl on top
                V = G([(x - 0.33 * s, y + 0.38 * s), (x + 0.33 * s, y + 0.38 * s), (x + 0.24 * s, y + 0.84 * s), (x - 0.24 * s, y + 0.84 * s)])
                put(V, waffle)
                S = []
                for z in range(-6, 7):
                    for q in (0.35, -0.35):
                        S += pen(k, _rot([(x + z * 0.1 * s - s * q, y - 0.4 * s), (x + z * 0.1 * s + s * q, y + 1.6 * s)], t, x, y), 0.013 * s, False, False)
                S = _clip(_merge([p if pc.Orientation(p) else p[::-1] for p in S]), _off(V, -0.012 * s * m), AND)
                if S:
                    k.put(S, mix(waffle, ink, 0.35))
                for z in (-1, 1):
                    put(run(blob([(z * 0.42, -0.12, 0.13), (z * 0.5, 0.06, 0.12), (z * 0.42, 0.2, 0.1)])), h)
                put(run(_merge([p for u0, v0, e in ((0, 0.3, 0.13),) for a_ in range(-6, 7) for p in G([(x + (u0 + a_ * 0.055) * s + e * s * math.cos(q), y + v0 * s + e * s * math.sin(q)) for q in (TAU * z_ / 40 for z_ in range(40))])]), 1.3), face)
                put(blob([(0, 0.02, 0.37)]), face)
                for v0, w_, e, c_ in ((-0.31, 0.2, 0.1, c), (-0.45, 0.13, 0.085, face), (-0.57, 0.07, 0.07, c)):
                    B = _merge([p for a_ in range(-5, 6) for p in G([(x + a_ * w_ / 5 * s + e * s * math.cos(q), y + (v0 - 0.02 * a_ / 5) * s + e * s * math.sin(q)) for q in (TAU * z_ / 40 for z_ in range(40))])])
                    put(run(B, 0.45) if v0 > -0.4 else B, c_)
                put(G(smooth([(x - 0.07 * s, y - 0.6 * s), (x - 0.02 * s, y - 0.74 * s), (x + 0.1 * s, y - 0.8 * s), (x + 0.07 * s, y - 0.7 * s), (x + 0.08 * s, y - 0.6 * s), (x, y - 0.57 * s)], True, 8)), c)
                _clown_face(k, put, rng, x, y + 0.03 * s, 0.31 * s, ink, red, a, b)
                continue
            if kind == "pop":
                put(G([(x - 0.07 * s, y + 0.35 * s), (x + 0.07 * s, y + 0.35 * s)] + [(x + 0.07 * s * math.cos(q), y + 0.83 * s + 0.07 * s * math.sin(q)) for q in (math.pi * z / 20 for z in range(21))]), "#F0CE9A")
                for z in (-1, 1):
                    put(run(blob([(z * 0.4, -0.3, 0.13), (z * 0.44, -0.12, 0.13), (z * 0.4, 0.05, 0.11)])), h)
                B = G([(x - 0.36 * s, y + 0.44 * s)] + [(x + 0.36 * s * math.cos(q), y - 0.42 * s + 0.36 * s * math.sin(q)) for q in (math.pi + math.pi * z / 50 for z in range(51))] + [(x + 0.36 * s, y + 0.44 * s)])
                B = _off(_off(B, -0.05 * s * m), 0.05 * s * m, pc.JT_ROUND)
                put(run(B, 1.5), face)
                T = _clip(B, G([(x - s, y - s), (x + s, y - s), (x + s, y - 0.44 * s)] + [(x + s - 2 * s * z / 40, y - 0.44 * s + 0.035 * s * math.sin(z * 0.9)) for z in range(41)]), AND)
                put(run(T, 0.5), c)
                fy = y - 0.02 * s
                k.put(G([(x - 0.27 * s, y - 0.5 * s), (x - 0.23 * s, y - 0.62 * s), (x - 0.18 * s, y - 0.68 * s), (x - 0.19 * s, y - 0.6 * s), (x - 0.23 * s, y - 0.5 * s)]), "#FFFFFF")
                _clown_face(k, put, rng, x, fy, 0.33 * s, ink, red, a, b)
            else:
                cone = [(x - 0.29 * s, y + 0.2 * s), (x + 0.29 * s, y + 0.2 * s), (x, y + 0.92 * s)] if kind == "cone" else [(x - 0.27 * s, y - 0.24 * s), (x + 0.27 * s, y - 0.24 * s), (x, y - 0.95 * s)]
                V = G(cone)

                def wafer():
                    put(V, waffle)
                    S = []
                    for z in range(-14, 15):
                        for q in (0.5, -0.5):
                            S += pen(k, _rot([(x + z * 0.085 * s - s * q, y - s), (x + z * 0.085 * s + s * q, y + s)], t, x, y), 0.013 * s, False, False)
                    S = _clip(_merge([r if pc.Orientation(r) else r[::-1] for r in S]), _off(V, -0.012 * s * m), AND)
                    k.put(S, mix(waffle, ink, 0.35))
                if kind == "cone":
                    wafer()
                    fy = y - 0.18 * s
                else:                                                         # dropped on its head: the cone is the hat, the rest a puddle
                    fy = y + 0.1 * s
                    pud = _merge(G([(x + 0.62 * s * math.cos(q) * (1 + 0.1 * math.sin(5 * q)), y + 0.52 * s + 0.15 * s * math.sin(q) * (1 + 0.16 * math.sin(3 * q + 1))) for q in (TAU * z / 120 for z in range(120))]))
                    put(pud, face)
                    for u, v, e in ((-0.72, 0.5, 0.04), (0.72, 0.6, 0.05), (0.6, 0.4, 0.028)):
                        put(G([(x + u * s + e * 1.6 * s * math.cos(q), y + v * s + e * s * math.sin(q)) for q in (TAU * z / 40 for z in range(40))]), face)
                    k.put(G([(x - 0.4 * s + 0.12 * s * math.cos(q), y + 0.55 * s + 0.02 * s * math.sin(q)) for q in (TAU * z / 40 for z in range(40))]), WHITE)
                v0 = (fy - y) / s
                for z in (-1, 1):
                    put(run(blob([(z * 0.42, v0 - 0.16, 0.14), (z * 0.5, v0 + 0.02, 0.13), (z * 0.41, v0 + 0.14, 0.11)])), h)
                B = blob([(0, v0, 0.4)] + [(0.31 * math.cos(q), v0 + 0.27 + 0.03 * math.cos(3 * q), 0.1) for q in (math.pi * z / 5 for z in range(6))])
                put(run(B, 1.2 if kind == "cone" else 0.8), face)
                if kind == "cone":
                    T = _clip(B, G([(x - s, y - s), (x + s, y - s)] + [(x + s - 2 * s * z / 60, fy - 0.24 * s + 0.045 * s * math.sin(z * 0.75)) for z in range(61)]), AND)
                    put(run(T, 0.5), c)                                       # sauce with sprinkles and a cherry
                    for _ in range(9):
                        u, v, g = x + rng.uniform(-0.2, 0.2) * s, fy - rng.uniform(0.27, 0.36) * s, rng.uniform(0, 3)
                        k.put(pen(k, _rot([(u - 0.02 * s * math.cos(g), v - 0.02 * s * math.sin(g)), (u + 0.02 * s * math.cos(g), v + 0.02 * s * math.sin(g))], t, x, y), 0.014 * s), rng.choice([a, b, WHITE]))
                    k.put(pen(k, _rot(smooth([(x, fy - 0.45 * s), (x + 0.04 * s, fy - 0.58 * s), (x + 0.13 * s, fy - 0.64 * s)], False, 8), t, x, y), 0.02 * s), ink)
                    put(G([(x + 0.085 * s * math.cos(q), fy - 0.44 * s + 0.08 * s * math.sin(q)) for q in (TAU * z / 40 for z in range(40))]), red)
                    k.put(G([(x - 0.03 * s + 0.02 * s * math.cos(q), fy - 0.47 * s + 0.014 * s * math.sin(q)) for q in (TAU * z / 20 for z in range(20))]), WHITE)
                else:
                    wafer()
                    put(run(blob([(-0.2, v0 - 0.33, 0.06), (-0.07, v0 - 0.32, 0.07), (0.07, v0 - 0.32, 0.07), (0.2, v0 - 0.33, 0.06)]), 0.4), c)
                _clown_face(k, put, rng, x, fy + 0.06 * s, 0.32 * s, ink, red, a, b)
    title = "Melting Ice Cream Clowns, Popsicle And Cone With Funny Clown Faces And Retro Cartoon Eyes, Dripping Summer Treats, Colorful Pop Art Illustration"
    return doc, _out("melt_treats", "Ice Cream Clowns", title, ["Melting Ice Cream Clown", "Funny Popsicle Clowns", "Summer Treat Characters"], "Ice lollies and scoops with clown faces melt and drip.", TAGS + ["ice cream", "popsicle", "melting", "summer", "dessert", "cone", "retro eyes", "cartoon"], cs[1:5], bg)


# ---------------------------------------------------------------- rubber arms
#        paper, second tone, ink, white, red, colours
HOSE = [("#F1E2C4", "#E2CB9E", "#1B1512", "#FFFAEE", "#D8352A", ["#1F7A78", "#E9A62B", "#D8352A"]), ("#E8D9BE", "#F2A65A", "#20140F", "#FFF8EA", "#C92A2A", ["#2F4B7C", "#F2C14E", "#C92A2A"]), ("#CFE3D6", "#B2D1BD", "#13211B", "#FFFDF2", "#E0402F", ["#F0B63A", "#2B6E63", "#E27A3F"]), ("#F4C9B0", "#EFB08E", "#2A1410", "#FFF9EF", "#C8233A", ["#26547C", "#F3B61F", "#6A4C93"]), ("#262322", "#383331", "#0B0A0A", "#F5EFE0", "#E23B2E", ["#F0B63A", "#4FA095", "#E27A3F"])]


def clown_hose(rng, W, H, pal=None):
    bg, bg2, ink, white, red, cs = _colors(rng, HOSE)
    doc, k, X, Y, m = _start(rng, W, H, bg, ink)
    if rng.random() < 0.8:
        _ground(rng, k, X, Y, bg, bg2, X / 2, Y * 0.5)
    pl = [(X / 2, Y * 0.47, min(Y * 0.42, X * 0.4))]
    if X > Y * 1.25 and rng.random() < 0.5:
        pl = [(X * 0.27, Y * 0.49, min(Y * 0.36, X * 0.2)), (X * 0.73, Y * 0.49, min(Y * 0.36, X * 0.2))]
    melt = rng.random() < 0.35
    for x, y, s in pl:
        lw = 0.024 * s
        put = _liner(k, ink, lw)
        c = cs[:]
        rng.shuffle(c)
        spec = _spec(rng)
        spec.update(pie=True, wide=max(0.84, spec["wide"]), mouth=rng.choice(["grin", "laugh"]), collar=rng.choice(["ruff", "both", "zigzag"]), brow=rng.choice(["arc", "none"]), nose=max(0.21, spec["nose"]))
        T = lambda pts: k.poly([(x + u * s, y + v * s) for u, v in pts])
        # a round body with buttons under the collar, and the arms
        put(T(smooth([(-0.42, 0.72), (0.42, 0.72), (0.66, 1.25), (0.6, 1.8), (-0.6, 1.8), (-0.66, 1.25)], True, 12)), c[0])
        for j in range(3):
            put(T([(0.065 * math.cos(q), 0.98 + 0.2 * j + 0.065 * math.sin(q)) for q in (TAU * i / 30 for i in range(30))]), c[1])
        for z in (-1, 1):
            pose = rng.choice(["wave", "wave", "hip", "point"])
            hx, hy, ha = {"wave": (1.12, -0.2, -0.15), "hip": (1.0, 1.12, 2.6), "point": (1.16, 0.25, 0.5)}[pose]
            L = smooth([(0.46, 0.92), (0.88, 1.06 if pose != "hip" else 0.78), (1.14, 0.66 if pose != "hip" else 0.9), (hx, hy + (0.16 if pose != "hip" else 0.0))], False, 12)
            arm = pen(k, [(x + z * u * s, y + v * s) for u, v in L], 0.115 * s)
            put(arm, c[2] if c[2] != c[0] else ink)
            u_ = 1.32                                                         # large hands belong to these cartoons
            R = lambda pts: k.poly([(x + z * (hx + u_ * u * math.cos(ha) - u_ * v * math.sin(ha)) * s, y + (hy + u_ * u * math.sin(ha) + u_ * v * math.cos(ha)) * s) for u, v in pts])
            E = lambda u, v, a, b, r=0.0: R([(u + a * math.cos(q) * math.cos(r) - b * math.sin(q) * math.sin(r), v + a * math.cos(q) * math.sin(r) + b * math.sin(q) * math.cos(r)) for q in (TAU * i / 40 for i in range(40))])
            F = [(-0.125, -0.19, 0.056, 0.16, -0.36), (0.0, -0.24, 0.058, 0.17, 0.0), (0.125, -0.19, 0.056, 0.16, 0.36)] if pose != "point" else [(0.0, -0.25, 0.062, 0.2, 0.0)]
            F.append((-0.2, 0.02, 0.06, 0.12, -1.0))
            glove = _merge([q if pc.Orientation(q) else q[::-1] for f in F + [(0, 0, 0.17, 0.16, 0)] for q in E(*f)])
            glove = _off(_off(glove, 0.02 * s * m, pc.JT_ROUND), -0.02 * s * m, pc.JT_ROUND)
            put(_drips(k, rng, glove, s, True, False, 0.9) if melt else glove, white)
            for u in (-0.06, 0.0, 0.06):                                      # the three lines on the back
                k.put(pen(k, [(x + z * (hx + u * math.cos(ha) - v * math.sin(ha)) * s, y + (hy + u * math.sin(ha) + v * math.cos(ha)) * s) for v in (-0.06, 0.04)], 0.02 * s), ink)
            put(E(0, 0.17, 0.15, 0.055), white)
        col = {"ink": ink, "face": white, "red": red, "hair": c[1], "hat": c[2], "a1": c[0], "a2": c[1]}
        _clown(k, spec, x, y, s, col, lambda P, q, line=True: put(_drips(k, rng, P, s, line, False, 1.0) if melt else P, q, line) if P else None)
    kind = "Melting " if melt else ""
    title = f"{kind}Vintage Cartoon Clown With Pie Cut Eyes, Rubber Hose Arms And White Gloves, Nineteen Thirties Animation Style Character, Retro Circus Poster"
    return doc, _out("clown_hose", "Vintage Cartoon Clown", title, ["Rubber Hose Clown", "Vintage Cartoon Clown", "Retro Eyes Clown"], "A clown in the manner of 1930s cartoons, with sliced pupils, bendy arms and white gloves.", TAGS + ["rubber hose", "1930s", "vintage", "cartoon", "gloves", "retro eyes", "mascot"], [red] + cs, bg)


# ---------------------------------------------------------------- a wall of eyes
#        page, ink, lids and grounds
EYES = [("#F4EADB", "#161616", ["#E8402A", "#F2B33D", "#2A7DE1", "#1E9E8A", "#F28CB0"]), ("#FFC83D", "#1A1020", ["#7A3FF2", "#FF5CA8", "#22C7A9", "#FF7A3D", "#3FB6FF"]), ("#FF7AB0", "#1B0F24", ["#FFD90F", "#1546C8", "#F0233C", "#6FE0C0", "#8A4DF0"]), ("#12123A", "#0A0A20", ["#FF5A5F", "#FFD23F", "#3DDC97", "#4D7CFF", "#FF8AD8"]), ("#8FD8FF", "#141433", ["#FF5A36", "#FFE14D", "#4B3FE0", "#FF9FCB", "#35B56A"])]


def toon_eyes(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, EYES)
    doc, k, X, Y, m = _start(rng, W, H, bg, ink)
    kind = rng.choice(["grid", "crowd", "crowd", "waves"])
    point = (rng.uniform(0.2, 0.8) * X, rng.uniform(0.2, 0.8) * Y)
    same = rng.random() < 0.6                                                 # all look at one spot
    melt = rng.random() < 0.4
    look = lambda x, y: math.atan2(point[1] - y, point[0] - x) if same else rng.choice([0.0, 0.8, 1.6, 2.4, 3.1, -0.8, -2.4])

    def pair(x, y, r, c):
        """Two eyes on a coloured bump that is also their lids."""
        put = _liner(k, ink, 0.05 * r + 0.002)
        a = look(x, y)
        B = _merge(k.ell(x - 0.62 * r, y, 0.82 * r, 1.22 * r) + k.ell(x + 0.62 * r, y, 0.82 * r, 1.22 * r))
        put(_drips(k, rng, B, r * 2.6, True, False, 1.0) if melt else B, c)
        q = rng.random()
        for z in (-1, 1):
            if q < 0.08 and z > 0:
                k.put(pen(k, [(x + 0.62 * r + 0.5 * r * u, y + 0.05 * r - 0.22 * r * math.cos(u * math.pi / 2)) for u in (i / 10 - 1 for i in range(21))], 0.12 * r), ink)
                continue
            _pie(k, put, x + z * 0.62 * r, y, r, a, ink, 0.62, mix(c, ink, 0.12) if q > 0.72 else None)
        if rng.random() < 0.3:
            for z in (-1, 1):
                for j in (-1, 0, 1):
                    u = x + z * 0.62 * r + 0.34 * r * j
                    k.put(pen(k, [(u, y - (1.17 - 0.12 * abs(j)) * r), (u + 0.12 * r * j, y - (1.5 - 0.14 * abs(j)) * r)], 0.07 * r), ink)

    if kind == "crowd":
        L = []
        for t in range(6000):
            r = rng.uniform(0.1, 0.13) if len(L) < 3 * X * Y else rng.uniform(0.055, 0.08) if len(L) < 11 * X * Y else rng.uniform(0.028, 0.045)
            x, y = rng.uniform(-0.05, X + 0.05), rng.uniform(-0.02, Y + 0.05)
            if all(math.hypot((x - a) / 1.45, (y - b) / 1.25) > (r + e) * 0.98 for a, b, e in L):
                L.append((x, y, r))
        last = None
        for x, y, r in sorted(L, key=lambda q: q[1]):
            last = rng.choice([z for z in cs if z != last])
            pair(x, y, r, last)
    elif kind == "grid":
        n = rng.choice([3, 4, 4, 5])
        nx, ny = max(2, round(X * n)), max(2, round(Y * n))
        w, h = X / nx, Y / ny
        page = k.clip
        taken, tiles = set(), []
        for j in range(ny):
            for i in range(nx):
                if (i, j) in taken:
                    continue
                z = 2 if n > 3 and i + 1 < nx and j + 1 < ny and rng.random() < 0.16 and not {(i + 1, j), (i, j + 1), (i + 1, j + 1)} & taken else 1
                taken |= {(i + a_, j + b_) for a_ in range(z) for b_ in range(z)}
                tiles.append((i, j, z))
        pool = ["pie", "pie", "lash", "sleepy", "angry", "cry", "spiral", "heart", "star", "iris", "iris", "closed", "happy", "cross", "veins", "wide"]
        old = []
        for i, j, z in tiles:
            q = (i + 2 * j) % len(cs)
            g, c = cs[q], cs[(q + 2) % len(cs)]
            x0, y0, x1, y1 = i * w, j * h, (i + z) * w, (j + z) * h
            x, y, e = (x0 + x1) / 2, (y0 + y1) / 2, min(w, h) * z
            k.clip = page
            T = _clip(k.poly(_rect(x0, y0, x1 + 0.001, y1 + 0.001)), page, AND)
            k.put(T, g)
            k.clip = T
            g2 = mix(g, WHITE, 0.2)
            pat = rng.choice(["plain", "plain", "disc", "rays", "stripes", "dots", "arch"])
            if pat == "disc":
                k.put(k.ell(x, y, 0.45 * e), g2)
            elif pat == "rays":
                for t in range(10):
                    k.put(k.poly([(x, y), (x + 2 * e * math.cos(TAU * t / 10), y + 2 * e * math.sin(TAU * t / 10)), (x + 2 * e * math.cos(TAU * (t + 0.5) / 10), y + 2 * e * math.sin(TAU * (t + 0.5) / 10))]), g2)
            elif pat == "stripes":
                for t in range(-6, 7, 2):
                    k.put(k.poly(_rot(_rect(x + t * e * 0.11, y - 2 * e, x + (t + 1) * e * 0.11, y + 2 * e), 0.6, x, y)), g2)
            elif pat == "dots":
                for a_ in range(-3, 4):
                    for b_ in range(-3, 4):
                        k.put(k.ell(x + (a_ + 0.5 * (b_ % 2)) * e * 0.2, y + b_ * e * 0.17, 0.028 * e), g2)
            elif pat == "arch":
                k.put(k.poly([(x - 0.42 * e, y1 + 0.1)] + [(x + 0.42 * e * math.cos(t), y + 0.42 * e * math.sin(t)) for t in (math.pi + math.pi * a_ / 40 for a_ in range(41))] + [(x + 0.42 * e, y1 + 0.1)]), g2)
            kd = rng.choice([p_ for p_ in pool if p_ not in old[-3:]])
            old.append(kd)
            put = _liner(k, ink, 0.016 * e + 0.0015)
            a = look(x, y)
            one = rng.random() < 0.3
            if one:
                _odd_eye(k, put, rng, x, y, 0.33 * e, a, ink, kd, c, 0.92)
            else:
                other = "pie" if kd in ("closed", "happy") and rng.random() < 0.6 else kd
                for z_, q_ in ((-1, kd), (1, other)):
                    if kd == "angry":
                        a = 0.6 if z_ < 0 else math.pi - 0.6
                    _odd_eye(k, put, rng, x + z_ * 0.2 * e, y, 0.29 * e, a, ink, q_, c)
        k.clip = page
    else:                                                                     # eyes that peep out between waves
        n = rng.choice([5, 6, 7])
        h = (Y + 0.2) / n
        f, ph = rng.uniform(5, 9), rng.uniform(0, 6)
        for j in range(n + 1):
            y0 = j * h - 0.12
            wave = lambda x, j=j, y0=y0: y0 + 0.22 * h * math.sin(f * x + ph + j * 1.9)
            if j:
                r = h * 0.36
                x = rng.uniform(0, 0.2)
                while x < X + 0.1:
                    put = _liner(k, ink, 0.05 * r + 0.002)
                    a = look(x, wave(x))
                    for z in (-1, 1):
                        _pie(k, put, x + z * 0.62 * r, wave(x) - 0.42 * r, r, a, ink)
                    x += r * rng.uniform(2.9, 5.0)
            R = k.poly([(i * (X + 0.2) / 160 - 0.1, wave(i * (X + 0.2) / 160 - 0.1)) for i in range(161)] + [(X + 0.1, Y + 0.3), (-0.1, Y + 0.3)])
            k.put(_off(R, 0.005 * m, pc.JT_ROUND), ink)
            k.put(R, cs[j % len(cs)])
    title = f"Many Vintage Cartoon Eyes {'Looking At One Spot' if same else 'Looking Around'}, Retro Pie Cut Pupils{', Dripping Paint' if melt and kind == 'crowd' else ''}, Funny Trippy Pop Art Pattern, Bold Colorful Background"
    return doc, _out("toon_eyes", "Retro Cartoon Eyes", title, ["Vintage Cartoon Eyes", "Funny Retro Eyes", "Pie Cut Eyes Pattern"], "Old cartoon eyes with sliced pupils fill the page and look around.", ["eyes", "cartoon", "retro", "vintage", "rubber hose", "pie cut", "funny", "looking", "trippy", "pop art", "watching", "pattern"], cs, bg)


def toon_tiles(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, EYES)
    doc, k, X, Y, m = _start(rng, W, H, bg, ink)
    n = rng.choice([2, 2, 3])
    nx, ny = max(1, round(X * n)), max(1, round(Y * n))
    if nx * ny < 2:
        nx, ny = (2, 2)
    w, h = X / nx, Y / ny
    s = min(w, h)
    melt = rng.random() < 0.55
    page = k.clip
    bodies = ["round", "square", "drip", "cloud", "egg", "cat", "flame", "clown"]
    rng.shuffle(bodies)
    for j in range(ny):
        for i in range(nx):
            q = i + j * nx
            g, c, o = cs[(i + 2 * j) % 5], cs[(i + 2 * j + 1 + q % 2) % 5], cs[(i + 2 * j + 3) % 5]
            k.clip = _clip(k.poly(_rect(i * w, j * h, (i + 1) * w, (j + 1) * h)), page, AND)
            k.put(k.clip, g)
            x, y, r = (i + 0.5) * w, (j + 0.56) * h, s * 0.36
            pat = rng.choice(["rays", "check", "dots", "waves", "disc", "plain"])
            g2 = mix(g, WHITE, 0.18)
            if pat == "check":
                for a_ in range(-4, 5):
                    for b_ in range(-4, 5):
                        if (a_ + b_) % 2:
                            k.put(k.poly(_rect(x + a_ * 0.15 * s, y + b_ * 0.15 * s, x + (a_ + 1) * 0.15 * s, y + (b_ + 1) * 0.15 * s)), g2)
            elif pat == "dots":
                for a_ in range(-5, 6):
                    for b_ in range(-5, 6):
                        k.put(k.ell(x + (a_ + 0.5 * (b_ % 2)) * 0.13 * s, y + b_ * 0.11 * s, 0.022 * s), g2)
            elif pat == "waves":
                for b_ in range(-6, 7, 2):
                    N_ = 40
                    W1 = [(x - s + 2 * s * t / N_, y + b_ * 0.1 * s + 0.03 * s * math.sin(t / N_ * 22)) for t in range(N_ + 1)]
                    k.put(k.poly(W1 + [(u, v + 0.1 * s) for u, v in W1[::-1]]), g2)
            elif pat == "disc":
                k.put(k.ell(x, y - 0.02 * s, 0.46 * s), g2)
            elif pat == "rays":
                for t in range(12):
                    k.put(k.poly([(x, y), (x + 2 * s * math.cos(TAU * t / 12), y + 2 * s * math.sin(TAU * t / 12)), (x + 2 * s * math.cos(TAU * (t + 0.5) / 12), y + 2 * s * math.sin(TAU * (t + 0.5) / 12))]), mix(g, WHITE, 0.16))
            put = _liner(k, ink, 0.07 * r)
            b = bodies[q % len(bodies)]
            E = lambda u, v, e, e2=None: k.ell(x + u * r, y + v * r, e * r, (e2 or e) * r)
            R = lambda pts: k.poly([(x + u * r, y + v * r) for u, v in pts])
            if b == "round" or b == "clown":
                B = E(0, 0, 1.0)
            elif b == "square":
                B = _off(_off(R([(-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95)]), -0.2 * r * m), 0.2 * r * m, pc.JT_ROUND)
            elif b == "cloud":
                B = _merge(E(-0.62, 0.15, 0.58) + E(0, -0.35, 0.75) + E(0.64, 0.1, 0.6) + E(0, 0.35, 0.68))
            elif b == "egg":
                B = R([(0.86 * math.cos(t) * (1 + 0.12 * math.sin(t)), -0.05 + 1.08 * math.sin(t)) for t in (TAU * z / 90 for z in range(90))])
            elif b == "cat":
                B = _merge([p if pc.Orientation(p) else p[::-1] for p in E(0, 0.08, 1.0, 0.9) + R([(-0.93, 0.0), (-0.86, -1.12), (-0.2, -0.7)]) + R([(0.93, 0.0), (0.86, -1.12), (0.2, -0.7)])])
                B = _off(_off(B, -0.05 * r * m), 0.05 * r * m, pc.JT_ROUND)
            elif b == "flame":
                B = R(smooth([(0, -1.3), (0.32, -0.75), (0.62, -1.0), (0.95, -0.1), (0.72, 0.75), (0, 1.0), (-0.72, 0.75), (-0.95, -0.1), (-0.66, -0.85), (-0.3, -0.7)], True, 12))
            else:
                B = R([(0.92 * math.sin(t) * math.sin(t / 2) ** 1.2, -1.2 * math.cos(t) - 0.1) for t in (TAU * z / 90 for z in range(90))])
            run = (lambda P, u=1.0: _drips(k, rng, P, r * 2.3, True, False, u, 2.1)) if melt else (lambda P, u=1.0: P)
            if b == "clown":
                for z in (-1, 1):
                    put(run(_merge(E(z * 0.95, -0.35, 0.36) + E(z * 1.12, 0.0, 0.36) + E(z * 0.95, 0.32, 0.3))), o)
                put(run(B, 1.2), "#FFFBF2")
                fy = 0.02
            else:
                B = run(B, 1.2)
                put(B, c)
                deco = rng.choice(["plain", "spots", "stripes", "belly", "sprinkles", "half"])
                S_ = []
                c2 = mix(c, WHITE, 0.32) if rng.random() < 0.5 else mix(c, ink, 0.22)
                if deco == "spots":
                    S_ = [p for a_ in range(-4, 5) for b_ in range(-4, 7) for p in E((a_ + 0.5 * (b_ % 2)) * 0.42, b_ * 0.36, 0.085)]
                elif deco == "stripes":
                    S_ = [p for b_ in range(-5, 9) for p in k.poly(_rot(_rect(x - 3 * r, y + b_ * 0.44 * r, x + 3 * r, y + (b_ * 0.44 + 0.2) * r), 0.55, x, y))]
                elif deco == "belly":
                    S_ = E(0, 0.85, 0.7, 0.62)
                elif deco == "sprinkles":
                    S_ = [p for _ in range(30) for u, v, t in ((x + rng.uniform(-1.2, 1.2) * r, y + rng.uniform(-1.2, 1.4) * r, rng.uniform(0, 3)),) for p in pen(k, [(u - 0.09 * r * math.cos(t), v - 0.09 * r * math.sin(t)), (u + 0.09 * r * math.cos(t), v + 0.09 * r * math.sin(t))], 0.06 * r)]
                elif deco == "half":
                    S_ = k.poly([(x - 3 * r, y + 0.42 * r)] + [(x + (t / 20 - 1.5) * r, y + 0.42 * r + 0.07 * r * (-1) ** (t // 5)) for t in range(0, 61, 5)] + [(x + 3 * r, y + 0.42 * r), (x + 3 * r, y + 4 * r), (x - 3 * r, y + 4 * r)])
                I_ = _off(B, -0.036 * r * m)
                if S_ and I_:
                    S_ = _clip(_merge([p if pc.Orientation(p) else p[::-1] for p in S_]), I_, AND)
                    if S_:
                        k.put(S_, c2)
                fy = 0.12 if b in ("drip", "flame", "cat") else 0.0
                k.put(pen(k, [(x + 0.76 * r * math.cos(t), y + 0.02 * r + 0.76 * r * math.sin(t)) for t in (math.pi * (1.16 + 0.17 * z / 10) for z in range(11))], 0.08 * r) if b in ("round", "egg", "cloud") else [], WHITE) if b in ("round", "egg", "cloud") else None
            look = rng.choice([0.3, 0.9, 1.5, 2.2, 2.9])
            if b == "clown":
                _clown_face(k, put, rng, x, y + fy * r, 0.84 * r, ink, "#F0243C", c, o, look)
                put(R([(-0.3, -0.86), (0.05, -1.62), (0.36, -0.86)]), o)
                put(E(0.05, -1.6, 0.14), WHITE)
                continue
            ne = 1 if rng.random() < 0.16 else 3 if rng.random() < 0.12 else 2
            e = {1: 0.52, 2: 0.46, 3: 0.33}[ne]
            lid = mix(c, ink, 0.18) if rng.random() < 0.25 else None
            for z in range(ne):
                _pie(k, put, x + (z - (ne - 1) / 2) * e * 1.36 * r, y + (fy - 0.22) * r, e * r, look, ink, 0.66 if ne > 1 else 0.85, lid)
            if rng.random() < 0.45 and ne > 1:                                # brows give it a mood
                t = rng.choice([-0.35, 0.0, 0.35])
                for z in (-1, 1):
                    u, v = x + z * e * 0.72 * r, y + (fy - 0.22 - e * 1.32) * r
                    k.put(pen(k, [(u - 0.2 * r, v - z * t * -0.2 * r), (u, v - 0.05 * r), (u + 0.2 * r, v + z * t * -0.2 * r)], 0.1 * r), ink)
            my, mw = y + (fy + 0.36) * r, 0.42 * r
            q = rng.choice(["open", "tongue", "teeth", "smile", "oh"])
            if q == "smile":
                k.put(pen(k, [(x - mw + 2 * mw * t / 20, my + 0.45 * mw * math.sin(math.pi * t / 20)) for t in range(21)], 0.09 * r), ink)
            elif q == "oh":
                k.put(k.ell(x, my + 0.1 * r, 0.12 * r, 0.16 * r), ink)
            else:
                M = k.poly([(x - mw, my)] + [(x + mw * math.cos(t), my + mw * math.sin(t)) for t in (math.pi - math.pi * z / 40 for z in range(41))])
                M = _off(M, 0.025 * r * m, pc.JT_ROUND)
                k.put(M, ink)
                T = _clip(k.ell(x + 0.1 * mw, my + 0.95 * mw, 0.6 * mw, 0.5 * mw), M, AND)
                if T:
                    k.put(T, "#FF6F8E")
                if q == "teeth":
                    k.put(_clip(k.poly(_rect(x - 0.7 * mw, my - mw, x + 0.7 * mw, my + 0.28 * mw)), M, AND), WHITE)
                if q == "tongue":
                    put(k.poly(smooth([(x, my + 0.55 * mw), (x + 0.55 * mw, my + 0.55 * mw), (x + 0.68 * mw, my + 1.35 * mw), (x + 0.28 * mw, my + 1.68 * mw), (x - 0.1 * mw, my + 1.3 * mw)], True, 10)), "#FF5C7A")
                    k.put(pen(k, [(x + 0.28 * mw, my + 0.7 * mw), (x + 0.28 * mw, my + 1.25 * mw)], 0.03 * r), ink)
            for z in (-1, 1):
                k.put(k.ell(x + z * 0.68 * r, my + 0.02 * r, 0.12 * r, 0.09 * r), mix("#FF5C7A", c, 0.2))
    k.clip = page
    title = f"{'Melting ' if melt else ''}Cartoon Faces With Big Vintage Pie Cut Eyes In Colorful Tiles, Funny Retro Characters, Trippy Pop Art Sticker Style Grid"
    return doc, _out("toon_tiles", "Retro Eyes Characters", title, ["Retro Cartoon Faces", "Vintage Eyes Characters", "Funny Face Tiles"], "Every tile holds a funny character with old cartoon eyes.", ["cartoon", "characters", "faces", "retro eyes", "vintage", "rubber hose", "funny", "tiles", "grid", "pop art", "sticker"], cs, bg)


STYLES = {"melt_wax": "Melting wax clown", "melt_echo": "Melting clown with rainbow echo", "melt_neon": "Neon melting clown", "melt_treats": "Ice cream clowns", "melt_dither": "Melting clown in pixel dither", "melt_bitmap": "Melting clown in two-ink bitmap", "melt_wax_dither": "Dithered wax clown", "melt_hatch": "Engraved melting clown", "melt_repeat": "Melting clown in many colors", "melt_cmyk": "Melting clown in CMYK", "clown_hose": "1930s cartoon clown", "toon_eyes": "Wall of retro cartoon eyes", "toon_tiles": "Retro eyes characters in tiles"}
GENERATORS = {k: globals()[k] for k in STYLES}
