"""How a metal logo is laid out and inked: outlines of the whole, everyday words, and a dozen ways to colour it."""
import math
import random

import pyclipper as pc

from . import wordbank as _wb
from . import params
from .core import luminance, mix
from .geoart import AND, SUB, _clip, _grad
from .geoart11 import _steps
from .geoart14 import TAU
from .geoart19 import _union
from .overprint import SC

# words nobody expects in this lettering (no names of bands or people)
WORDS = ["MONDAY", "DECAF", "NAP TIME", "LAUNDRY DAY", "BRUNCH", "GRANDMA", "KITTENS", "HOUSEPLANT", "MILD SALSA", "TAX SEASON", "NO SLEEP", "BAD COFFEE", "SPREADSHEET",
         "SOFT PRETZEL", "BUBBLE BATH", "POTATO", "CASSEROLE", "EARLY BIRD", "FREE HUGS", "BOOK CLUB", "PIZZA", "TINY DOG", "OVERTIME", "LEFTOVERS", "GARAGE SALE", "BINGO NIGHT",
         "PANCAKES", "HEADACHE", "SNACKS", "WORLDS BEST DAD", "CARPOOL", "CAT NAP", "HOMEWORK", "PICKLES", "YARD WORK", "GOOD VIBES", "COFFEE FIRST", "MOSHPIT", "LOUD", "DOOM SCROLL"]
WORDS = _wb.later(WORDS, [q.strip() for q in """SOFT PILLOWS, TOAST, DENTIST, COUPONS, TEA TIME, BEDTIME, FLAT TIRE, GROUP CHAT, LEFTOVERS, OAT MILK, WET SOCKS, SMALL TALK, PARKING FINE, DISHES, HOUSE CAT, BINGO NIGHT, COLD PIZZA, SPREADSHEET, JURY DUTY, GARDEN CLUB, SLOW WIFI, TODDLER, WARM SOUP, GOLDFISH, EMAIL, SNOOZE, KNITTING, PICKLES, RUSH HOUR, BUTTERFLY""".split(",")],
                  _wb.fit(_wb.MEME + _wb.ODD + _wb.fit(_wb.EDGY, 18), 20))


def silhouette(rng, word):
    """(name, f): f(u, first, last) -> how much taller a letter gets at the top and at the foot, u from -1 to 1."""
    a, b = rng.uniform(0.35, 0.75), rng.uniform(0.25, 0.6)
    e = lambda u: abs(u) ** 1.7
    c = lambda u: (1 - min(1, abs(u)) ** 1.6)
    s = lambda u: 1.0 if abs(u) > 0.72 else 0.0
    F = {
        "crown": lambda u, f, l: (a * c(u) if f else 0, 0.1 * e(u) if l else 0),
        "fang": lambda u, f, l: (0.08 * c(u) if f else 0, (a + 0.15) * e(u) if l else 0),
        "shield": lambda u, f, l: (0.15 * e(u) if f else 0, a * c(u) if l else 0),
        "diamond": lambda u, f, l: (b * c(u) if f else 0, b * c(u) if l else 0),
        "bracket": lambda u, f, l: (b * s(u) if f else 0, b * s(u) if l else 0),
        "bow": lambda u, f, l: (b * e(u) if f else 0, b * e(u) if l else 0),
        "flat": lambda u, f, l: (0.03, 0.03),
    }
    if word:
        F["rise"] = lambda u, f, l: ((a * (u + 1) / 2) if f else 0, (0.3 * (1 - u) / 2) if l else 0)
    n = rng.choice(list(F))
    return n, F[n]


def colours(rng, sets):
    """One of the colour sets, made for a light or a dark ground when that was asked for."""
    p = params.get()
    want = {"light": lambda q: q > 0.55, "white": lambda q: q > 0.55, "dark": lambda q: q < 0.2}.get(p.background)
    fits = [s for s in sets if want(luminance(s[0]))] if want else sets
    c = rng.choice(sets)
    if fits and (want or p.color_seed):
        c = random.Random(p.color_seed or str(c)).choice(fits)
    if p.background == "white" and fits:
        c = ("#FFFFFF",) + tuple(c[1:])
    elif p.background == "custom" and p.bg_color and abs(luminance(p.bg_color) - luminance(c[1] if isinstance(c[1], str) else c[1][0])) > 0.25:
        c = (p.bg_color,) + tuple(c[1:])
    return c


def dial(name):
    """The user's slider for metal logos and graffiti; 1 = as designed."""
    v = max(0.0, float(getattr(params.get(), "lt_" + name)))
    return 2.5 + 0.35 * (v - 2.5) if name == "wings" and v > 2.5 else v        # (the word has to fit between them)


def sway(i, wild):
    """How letter i stands out of line when the lettering is turned wilder: (dx, dy, tilt, height)."""
    z = max(0.0, wild - 1)
    r = lambda q: (math.sin((i + 1) * 12.9898 + q * 78.233) * 43758.5453) % 1 * 2 - 1
    return 0.05 * z * r(1), 0.13 * z * r(2), 0.2 * z * r(3), 1 + 0.16 * z * r(4)


def runs(k, rng, U, amount):
    """Drips from the lowest edges of any finished shape (page coordinates)."""
    if amount < 0.05:
        return U
    x0, y0, x1, y1 = bounds(U)
    low = [(x, y) for r in U for i, (x, y) in enumerate(r) if r[i - 1][1] < y >= r[(i + 1) % len(r)][1] and y > y0 + 0.45 * (y1 - y0)]
    D, h = [], y1 - y0
    for x, y in rng.sample(low, min(len(low), int(9 + 13 * amount))):
        L, w = h * rng.uniform(0.04, 0.17) * amount ** 0.7, h * rng.uniform(0.004, 0.011)
        P = [(x - 2.4 * w, y - 2.5 * w), (x - w, y + w), (x - 0.8 * w, y + L)] + [(x + 1.25 * w * math.cos(t), y + L + 1.6 * w * math.sin(t)) for t in (math.pi * (1 - i / 10) for i in range(11))] + [(x + 0.8 * w, y + L), (x + w, y + w), (x + 2.4 * w, y - 2.5 * w)]
        P = [(int(a), int(b)) for a, b in P]
        D.append(P if pc.Orientation(P) else P[::-1])
    o = pc.Pyclipper()
    o.AddPaths(U, pc.PT_SUBJECT, True)
    if D:
        o.AddPaths(D, pc.PT_SUBJECT, True)
    return o.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


def split(raw, chars, join=7):
    """The typed word as lines of letters this alphabet has."""
    import unicodedata
    raw = unicodedata.normalize("NFKD", raw or "").upper()
    lines = ["".join(c for c in q if c in chars) for q in raw.replace("-", " ").replace("_", " ").split()]
    lines = [q for q in lines if q]
    while len(lines) > 4:                                                     # no word is left out: the shortest neighbours share a line
        i = min(range(len(lines) - 1), key=lambda i: len(lines[i]) + len(lines[i + 1]))
        lines[i:i + 2] = [lines[i] + lines[i + 1]]
    if len(lines) > 2:
        joined = [lines[0]]
        for q in lines[1:]:
            if len(joined[-1].replace(" ", "")) + len(q) <= join:
                joined[-1] += q
            else:
                joined.append(q)
        lines = joined
    return lines


def bounds(U):
    xs, ys = [x for r in U for x, _ in r], [y for r in U for _, y in r]
    return min(xs), min(ys), max(xs), max(ys)


def size():
    """How large the logo was asked for."""
    p = params.get()
    room = 0.80 if p.ball_move in ("cross", "cross4", "cross3", "cross_many") and p.bl_balls not in ("none", "auto") else 1.0      # (large things fly round it: room for them)
    return min(1.7, max(0.15, p.logo_size)) * room


def fit(layers, W, H, fx=0.88, fy=0.84):
    """Scale and centre [(polys, ...)] together on the page. Returns the layers and the scale."""
    x0, y0, x1, y1 = bounds([r for L in layers for r in L[0]])
    f = min(fx * W * SC / max(1, x1 - x0), fy * H * SC / max(1, y1 - y0)) * size()
    f *= 1 + 0.35 * min(1.0, max(0.0, params.get().lt_wings - 2.5) / 3.5)     # giant wings may run off the page
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    g = lambda r: [(int(W / 2 * SC + (x - cx) * f), int(H / 2 * SC + (y - cy) * f)) for x, y in r]
    return [([g(r) for r in L[0]],) + tuple(L[1:]) for L in layers], f


def off(P, d, join=pc.JT_ROUND):
    o = pc.PyclipperOffset(3, 0.12 * SC)
    o.AddPaths(P, join, pc.ET_CLOSEDPOLYGON)
    return o.Execute(d * SC)


def move(P, dx, dy):
    return [[(int(x + dx * SC), int(y + dy * SC)) for x, y in r] for r in P]


CATCH = []                                                                    # a list in here gets the finished black shape in place of the page (geoart92)
FINISH = ["fade", "fade", "flat", "contour", "hollow", "two", "grit", "misprint", "bevel", "moon", "rays", "splatter", "echo"]


def ink(rng, doc, k, U, tone, bg, page, W, H, how=None):
    """Colour a finished black shape."""
    if CATCH:
        CATCH[-1].append(U)
        return
    m = min(W, H)
    how = how or rng.choice(FINISH)
    x0, y0, x1, y1 = [q / SC for q in bounds(U)]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    dark = luminance(bg) < 0.4
    a, z = tone[0], tone[-1]
    mid = tone[len(tone) // 2]
    if a == z:
        mid = z = mix(a, bg, 0.0)
    accent = rng.choice([c for c in ("#D8202A", "#7CCB4E", "#8C5CE0", "#F2A21E", "#2FA8D8", "#FF3D9A", "#C9C2B4") if abs(luminance(c) - luminance(bg)) > 0.08])
    if a == z:
        mid = accent

    def put(P, c, where="Logo"):                                              # what lies behind the letters has layers of its own (sway.py turns them)
        k.layer = where
        P and k.put(_clip(P, page, AND), c)
        k.layer = "Logo"
    disc = lambda x, y, r, n=160: [[(int((x + r * math.cos(TAU * i / n)) * SC), int((y + r * math.sin(TAU * i / n)) * SC)) for i in range(n)]]

    def fade(P, cs, up=False):
        P = _clip(P, page, AND)
        if len(set(cs)) == 1:
            put(P, cs[0])
        else:
            _grad(doc, "Logo", P, (W / 2, y0), (W / 2, y1), _steps(cs[::-1] if up else cs, 80))
    if how == "contour":                                                      # a line runs round the whole at a distance
        g = 0.011 * m
        n = rng.choice([1, 1, 2, 3])
        for i in range(n, 0, -1):
            put(off(U, g * (1.6 * i) + 0.35 * g), mix(mid, bg, 0.22 * (i - 1)), f"Plate {i}")
            put(off(U, g * (1.6 * i) - 0.25 * g), bg, f"Plate {i}")
        fade(U, tone)
    elif how == "hollow":                                                     # only lines, one inside the other
        g, P, i = 0.0062 * m, U, 0
        while P and i < 14:
            put(P, tone[min(len(tone) - 1, i // 2)] if i % 2 == 0 else bg)
            P = off(P, -g * (0.62 if i % 2 == 0 else 1.0))
            i += 1
    elif how == "two":                                                        # split along a torn line
        n, amp = 60, 0.05 * (y1 - y0)
        L = [(x0 - 9 + (x1 - x0 + 18) * i / n, cy + rng.uniform(-amp, amp) * (1.6 if i % 2 else 0.4)) for i in range(n + 1)]
        low = [[(int(x * SC), int(y * SC)) for x, y in L + [(x1 + 9, y1 + 9), (x0 - 9, y1 + 9)]]]
        put(U, a)
        put(_clip(U, low, AND), mid if mid != a else accent)
    elif how == "grit":                                                       # a bad print: specks and scratches missing
        D = []
        for _ in range(900):
            r = m * rng.choice([0.0008, 0.0012, 0.0016, 0.003]) * rng.uniform(0.6, 1.5)
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            D.append([(int((x + r * rng.uniform(0.5, 1.3) * math.cos(TAU * i / 9)) * SC), int((y + r * rng.uniform(0.5, 1.3) * math.sin(TAU * i / 9)) * SC)) for i in range(9)])
        for _ in range(46):
            x, y, L, t, w = rng.uniform(x0, x1), rng.uniform(y0, y1), m * rng.uniform(0.03, 0.2), rng.uniform(-0.35, 0.15), m * rng.uniform(0.0005, 0.0014)
            D.append([(int((x + p * math.cos(t) - q * math.sin(t)) * SC), int((y + p * math.sin(t) + q * math.cos(t)) * SC)) for p, q in ((-L, 0), (0, -w), (L, 0), (0, w))])
        D = [r if pc.Orientation(r) else r[::-1] for r in D]
        fade(_clip(U, _union(D), SUB), tone)
    elif how == "misprint":                                                   # two or three inks that don't quite meet
        d = 0.0065 * m
        cs = rng.choice([("#00AEEF", "#EC008C", "#FFF200"), ("#FF2D2D", "#19E0E0", None), ("#FF5A1F", "#2D6BFF", None), ("#E8FF3A", "#FF2DA8", None)])
        A, B = move(U, -d, -d * 0.4), move(U, d, d * 0.4)
        put(A, cs[0], "Logo" if cs[2] else "Plate 2")
        put(B, cs[1], "Logo" if cs[2] else "Plate 1")
        if cs[2]:
            C = move(U, 0, -d * 1.2)
            put(C, cs[2])
            put(_clip(A, C, AND), "#3FAE49")
            put(_clip(B, C, AND), "#EF4136")
        AB = _clip(A, B, AND)
        put(AB, "#FFFFFF" if dark and not cs[2] else mix(cs[0], cs[1], 0.5) if not cs[2] else "#2E3192")
        if cs[2]:
            put(_clip(AB, C, AND), "#FFFFFF" if dark else "#111111")
    elif how == "bevel":                                                      # carved: lit from the upper left
        d = 0.0042 * m
        base = tone if len(set(tone)) > 1 else [mix(a, mid, 0.35)] * 2
        fade(U, [mix(c, bg, 0.25) for c in base])
        put(_clip(U, move(U, -d, -d), SUB), mix(z, "#000000", 0.55))
        put(_clip(U, move(U, d, d), SUB), mix(a, "#FFFFFF", 0.55))
    elif how == "moon":                                                       # in front of a big moon
        r = min(0.4 * H, 0.4 * (x1 - x0), 0.62 * (y1 - y0))
        my = H / 2
        c = mix(bg, mid, 0.55 if dark else 0.5)
        for i in range(24):
            put(disc(cx, my, r * (1.32 - 0.32 * i / 23)), mix(bg, c, 0.32 * (i / 23) ** 1.6), "Behind")
        put(disc(cx, my, r), c, "Behind")
        for _ in range(9):
            t, q = rng.uniform(0, TAU), rng.uniform(0.1, 0.78) * r
            put(disc(cx + q * math.cos(t), my + q * math.sin(t), r * rng.uniform(0.03, 0.13)), mix(c, bg, 0.16), "Behind")
        put(off(U, 0.006 * m), bg, "Plate 1")
        fade(U, tone)
    elif how == "rays":                                                       # light bursts from behind
        n = rng.choice([28, 36, 44])
        c = mix(bg, mid, 0.3)
        R = math.hypot(W, H)
        for i in range(n):
            t, w = TAU * i / n, TAU / n * rng.uniform(0.18, 0.42)
            q = R * 0.75
            put([[(int((cx + p * math.cos(t + e)) * SC), int((cy + p * math.sin(t + e)) * SC)) for p, e in ((0, 0), (q, -w), (q, w))]], c, "Behind")
        put(off(U, 0.007 * m), bg, "Plate 1")
        fade(U, tone)
    elif how == "splatter":                                                   # thrown on
        c = rng.choice(["#A8121C", "#C8202A", mix(accent, bg, 0.2)])
        P = [p for r in U for p in r]
        D = []
        for _ in range(16):                                                   # fine spray round a few places on the edge
            px, py = rng.choice(P)
            px, py, big = px / SC, py / SC, m * rng.uniform(0.02, 0.06)
            for _ in range(46):
                t, q = rng.uniform(0, TAU), big * abs(rng.gauss(0, 1.5))
                r = big * 0.36 * rng.random() ** 6 + m * 0.0011
                h1, h2 = rng.uniform(0, TAU), rng.uniform(0, TAU)
                z = lambda b: r * (1 + 0.16 * math.sin(2 * b + h1) + 0.1 * math.sin(3 * b + h2))
                D.append([(int((px + q * math.cos(t) + z(TAU * i / 30) * math.cos(TAU * i / 30)) * SC), int((py + q * math.sin(t) + z(TAU * i / 30) * math.sin(TAU * i / 30)) * SC)) for i in range(30)])
        for _ in range(46):                                                   # and it runs down
            px, py = rng.choice(P)
            px, py, L, w = px / SC, py / SC, (y1 - y0) * rng.uniform(0.06, 0.34), m * rng.uniform(0.0009, 0.003)
            D.append([(int((px + q) * SC), int((py + p) * SC)) for q, p in ((-w, 0), (w, 0), (w * 0.7, L), (0, L + 4 * w), (-w * 0.7, L))])
        D = [r if pc.Orientation(r) else r[::-1] for r in D]
        put(_union(D), c, "Plate 1")
        fade(U, tone)
        run = []                                                              # cracks in the letters show the same colour
        for _ in range(60):
            px, py = rng.choice(P)
            px, py, t = px / SC, py / SC, rng.uniform(0, TAU)
            A = [(px, py)]
            for _q in range(5):
                t += rng.uniform(-0.8, 0.8)
                A.append((A[-1][0] + 0.011 * m * math.cos(t), A[-1][1] + 0.011 * m * math.sin(t)))
            w = 0.0022 * m
            L_ = [(x - w * (1 - i / 5), y) for i, (x, y) in enumerate(A)] + [(x + w * (1 - i / 5), y) for i, (x, y) in reversed(list(enumerate(A)))]
            r_ = [(int(x * SC), int(y * SC)) for x, y in L_]
            run.append(r_ if pc.Orientation(r_) else r_[::-1])
        put(_clip(_union(run), U, AND), c)
    elif how == "echo":                                                       # the same shape falls back into the dark
        n = rng.choice([4, 6, 8])
        d = rng.choice([(0, 1), (0.6, 0.8), (-0.6, 0.8)])
        for i in range(n, 0, -1):
            put(move(U, d[0] * i * 0.011 * m, d[1] * i * 0.011 * m), mix(mid, bg, 0.35 + 0.6 * i / (n + 1)), f"Plate {i}")
        put(off(U, 0.0028 * m), bg, "Plate 1")
        fade(U, tone)
    elif how == "flat":
        put(U, a)
    else:
        fade(U, tone, rng.random() < 0.25)
    doc.layers.sort(key=lambda q: 0 if q[0] == "Behind" else 1 if q[0].startswith("Plate") else 2)
    return how
