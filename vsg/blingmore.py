"""Six more ways to set a word in bling: a script with a swash, letters on fire, a word between two bars, lines that close round an oval, a giant first letter, and a line
that lies on the floor in front of the word."""
import copy
import math
import random

import pyclipper as pc

from . import blingpaint as paint
from . import japanese, params, plate
from .blingwords import BACKS, FONTS, GEMS, _done, _shift
from .core import Shape, mix, subpaths
from .overprint import SC

TAU = math.tau
COLOURS = {"pink": "#FF3FA4", "ruby": "#F02238", "sapphire": "#2A78FF", "emerald": "#18C46A", "purple": "#9A3CFF", "aqua": "#17C8D8", "canary": "#FFC21E"}
flat = lambda P: [(int(x * SC), int(y * SC)) for x, y in P]


def _map(letters, f):
    return [[[(int(a * SC), int(b * SC)) for a, b in (f(x / SC, y / SC) for x, y in r)] for r in g] for g in letters]


def _swash(x0, x1, y, t, sign=1):
    """A stroke that swings back under a word: thin, full in its middle, and curled up at its end."""
    w, P = x1 - x0, []
    for i in range(70):
        q = i / 69
        P.append((x1 - 0.02 * w - (0.90 * w) * q, y + 0.95 * t * math.sin(math.pi * 1.35 * q + 0.15) * (1 - 0.35 * q) - 0.2 * t))
    cx, cy = P[-1]
    R = 1.05 * t                                                              # the curl
    for i in range(1, 46):
        a = math.pi / 2 + 1.55 * math.pi * i / 45
        r = R * (1 - 0.62 * i / 45)
        P.append((cx + r * math.cos(a), cy - R + r * math.sin(a)))
    n, L, Q = len(P), [], []
    for i, (x, v) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        u, z = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        q = i / (n - 1)
        k = t * (0.055 + 0.30 * math.sin(math.pi * min(1, q / 0.80)) ** 1.3 * (q < 0.8) + 0.05 * (q > 0.72) * (1 - q) / 0.28)
        L.append((x - z * k, v + u * k))
        Q.append((x + z * k, v - u * k))
    return pc.SimplifyPolygons([flat(L + Q[::-1])], pc.PFT_NONZERO)


def _neon(doc, colour, k=0.34):
    """The soft light of a tube round the letters, on a dark page."""
    from . import bling as B
    from .core import Shape
    if not doc.lit:
        return
    n, e = 46, 0.0003 * min(doc.width, doc.height) * SC
    U = [(pc.CleanPolygons(S, e) or S, h) for S, h in doc.lit]
    for i in range(n):
        t = i / (n - 1)
        P = B._join([B.off(S, k * h * (1 - t) ** 1.5 + 0.004 * h) for S, h in U])
        doc.add("Glow" if B.SOLID.get() else "Wall", Shape(B._to_path(P), fill=mix(mix(doc.background or "#000000", colour, 0.92 * t ** 1.9), "#FFFFFF", 0.75 * max(0.0, t - 0.86) / 0.14), evenodd=True))


def bling_script(rng, W, H, pal=None):
    """A name written by hand, set with tiny stones, its edge a tube of coloured glass, and a swash under it."""
    from . import bling as B
    L = B._look(rng, ["iced"] * 5 + ["leaf", "fine"], ["gold", "gold", "silver", "silver", "silver"], ["lobster"], ["rise", "rise", "straight", "arc"], ["down", "left", "right"], ["black"] * 6 + ["night", "smoke", "rays", "white"], ["diamond"] * 6 + ["canary", "pink"])
    if params.get().bl_font in ("auto", ""):
        L.font = rng.choice(["pacifico", "pacifico", "kaushan"])
        L.lt = {"pacifico": 0.004, "kaushan": 0.020}.get(L.font, 0.016)
    lines, _t = B._lines(rng, 2)
    name = rng.choice(list(COLOURS))
    K = copy.copy(L)                                                          # its edge: glass
    if params.get().bl_metal in ("auto", ""):
        c = COLOURS[name]
        K.mt = [mix(c, "#000000", 0.82), mix(c, "#000000", 0.50), mix(c, "#000000", 0.12), mix(c, "#FFFFFF", 0.16), mix(c, "#FFFFFF", 0.52), mix(c, "#FFFFFF", 0.88), "#FFFFFF"]
        K.side = [mix(q, "#000000", 0.35) for q in K.mt[:5]] + [K.mt[4], K.mt[5]] if L.side is not B.GLASS else B.GLASS
    if params.get().bl_border in ("auto", ""):
        K.border = "plain"
    K.rim = 0.036
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    box = B._box(W, H, 0.80, 0.56, 0.45)
    G = B._stack(rng, lines[0], K, box, lines if len(lines) > 1 else None)
    if G and not B._own(rng) and not japanese.has(lines[0]):                  # (no swash under kanji)
        last, h = G[-1]
        R = [q for g in last for r in g for q in r]
        x0, x1, low = min(q[0] for q in R) / SC, max(q[0] for q in R) / SC, max(q[1] for q in R) / SC
        t = min(0.34 * h, 0.085 * H)
        s = _swash(x0, x1, low + 0.72 * t, t)
        if L.bend == "rise" and len(G) == 1:
            s = [[(x, y - int((x - x0 * SC) * 0.05)) for x, y in r] for r in s]
        G[-1] = (last + [s], h)
    for letters, h in G:
        B._word(doc, rng, letters, K, h, W, H)
    if glow:
        B._light(doc, glow)
    elif L.back == "black":
        _neon(doc, COLOURS[name])
    return _done(doc, rng, L, None, W, H, "bling_script", "Custom Logo" if B._own(rng) else " ".join(lines), f"Handwritten Name With a {name.title()} Glass Edge", ["script", "neon", "signature"])


def _gas(seed):
    """What burns, if nobody has said it: the stone whose colour the fire has."""
    return random.Random(f"burn{seed}").choice(["diamond"] * 7 + ["sapphire", "sapphire", "emerald", "purple", "pink"])


def alight(p, style, seed):
    """In a video the burning letters get flames that move."""
    if style != "bling_burn" or p is None:
        return p
    get = (lambda k, z: p.get(k, z)) if isinstance(p, dict) else (lambda k, z: getattr(p, k, z))
    if get("fire_top", "none") not in (None, "none"):
        return p
    from . import press
    stone = get("bl_stone", "auto")
    stone = _gas(seed) if stone in ("auto", "", None) else stone
    return press._with(p, {"fire_top": "letters", "fire_color": {"sapphire": "blue", "emerald": "green", "purple": "purple", "pink": "pink"}.get(stone, "fire"), "fire_many": "many"})


def bling_burn(rng, W, H, pal=None):
    """Letters of iron that came out of the fire, and it still burns round them."""
    from . import bling as B
    L = B._look(rng, ["ember"], ["black"], ["abril", "arvo", "blackletter", "blackletter", "bebas", "montserrat_bold"], ["straight", "bridge", "bulge", "arc", "pinch"], ["down", "left", "right"], ["black"], [_gas(getattr(rng, "seed_no", 0))])
    Hc = paint.heat(L)
    if params.get().bl_metal in ("auto", ""):
        L.mt = [Hc[0], mix(Hc[1], Hc[2], 0.3), mix(Hc[2], "#000000", 0.2), Hc[3], Hc[4], Hc[5], Hc[7]]
        L.side = ["#020101", "#080303", mix(Hc[1], "#000000", 0.3), mix(Hc[2], "#000000", 0.3), Hc[2], Hc[4], Hc[6]]
    if params.get().bl_border in ("auto", ""):
        L.border = "plain"
    L.rim, L.spark = 0.018, 0.35 * L.spark
    lines, _t = B._lines(rng, 2)
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    G = B._stack(rng, lines[0], L, B._box(W, H, 0.82, 0.54, 0.56), lines if len(lines) > 1 else None)
    if L.back == "black" and G and not B.SOLID.get():                         # (a video has live ones)
        paint.blaze(doc, rng, B._join([g for letters, _h in G for g in letters]), Hc, max(h for _l, h in G))
    for letters, h in G:
        B._word(doc, rng, letters, L, h, W, H)
    B._light(doc, glow) if glow else None
    B._orbs(doc, rng, W, H) if params.get().bl_balls not in ("auto", "") or params.get().ball_kind not in ("auto", "") else None
    B._sparkle(doc, L)
    B._rain(doc, rng, W, H)
    return B._tell("bling_burn", L, "Custom Logo" if B._own(rng) else " ".join(lines), "Charred Letters With White Hot Edges in Flames", W, H, doc, ["fire", "flames", "burning", "hot"])


def bling_bars(rng, W, H, pal=None):
    """A word at a slant between two heavy bars."""
    from . import bling as B
    L = B._look(rng, ["liquid", "liquid", "horizon", "chrome", "leaf", "tread", "marble", "diamonds"], ["gold", "gold", "silver", "silver", "rose", "rose"], ["montserrat_bold", "bebas", "arvo", "shrikhand", "montserrat_bold"], ["straight"], ["down", "left", "right"], BACKS, ["diamond"] * 7 + GEMS)
    lines, _t = B._lines(rng, 2)
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    both = len(lines) > 1 or len(lines[0].split()) > 2
    box = B._box(W, H, 0.78, 0.46 if both else 0.36, 0.49)
    G = B._stack(rng, lines[0], L, box, lines if len(lines) > 1 else None)
    R = [q for letters, _h in G for g in letters for r in g for q in r] or [(0, 0), (SC, SC)]
    x0, x1, y0, y1 = (f(q[i] for q in R) / SC for i, f in ((0, min), (0, max), (1, min), (1, max)))
    h = G[0][1] if G else 1
    t, gap = min(0.17 * h, 0.060 * min(W, H)), 0.16 * h
    x0, x1 = x0 - 0.10 * h, x1 + 0.10 * h
    bars = []
    for k, y in enumerate((y0 - gap - t, y1 + gap)):                          # each comes to a point at one end
        e = 1.1 * t
        bars.append([flat([(x0 - (0 if k else e), y), (x1 + (e if k else 0), y), (x1 + (0 if k else e), y + t), (x0 - (e if k else 0), y + t)])])
    slant, skew, cx, cy = rng.choice([0.10, 0.13, 0.0]), rng.choice([0.18, 0.26]) if L.font != "shrikhand" else 0.06, W / 2, H / 2
    way = rng.choice([1, 1, -1]) if slant else 1
    f = lambda x, y: (x - skew * (y - cy), y - way * slant * (x - cx))
    if B._own(rng):
        f = lambda x, y: (x, y)
    low = max(0.0, max(abs(f(x, y)[1] - cy) for x in (x0, x1) for y in (y0 - gap - t, y1 + gap + t)) - 0.44 * H)
    z = 1 - low / (0.5 * H)
    far = max(abs(f(x, y)[0] - cx) for x in (x0 - t, x1 + t) for y in (y0 - gap - t, y1 + gap + t))
    z = min(z, 0.455 * W / far)
    g_ = lambda x, y: (cx + (f(x, y)[0] - cx) * z, cy + (f(x, y)[1] - cy) * z)
    N = _shift(L, "iced" if L.face != "iced" and rng.random() < 0.65 else "leaf", rng) if params.get().bl_face in ("auto", "") else copy.copy(L)
    N.border = B._border(L) if B._border(L) in ("plain", "duo", "double") else "plain"
    N.rim, N.spark, N.gem = 0.11, 0.5, 2.0 * L.gem
    for bar in bars:
        B._word(doc, rng, _map([bar], g_), N, 1.5 * t * z, W, H)
    for letters, q in G:
        B._word(doc, rng, _map(letters, g_), L, q * z, W, H)
    return _done(doc, rng, L, glow, W, H, "bling_bars", "Custom Logo" if B._own(rng) else " ".join(lines), "Slanted Word Between Two Bars", ["slanted", "emblem", "metallic"])


def _inlaid(doc, letters, q, M, P, cx, cy, a, b, m, face):
    """A word that belongs to the oval it stands on: with its rim and its low sides it stays inside the ring, and its shadow lies on the oval alone."""
    from . import bling as B
    side = M.rim * q * 2.0 + 0.10 * b                                         # what comes on round the letters, and some of the oval round that
    far = max(math.hypot((abs(x / SC - cx) + side) / a, (abs(y / SC - cy) + side) / b) for g in letters for r in g for x, y in r)
    k = min(1.0, 0.97 / far)
    for _ in range(6):                                                        # (the rim gets thinner with the letters)
        side = M.rim * q * k * 2.0 + 0.10 * b
        far = max(math.hypot((abs(x / SC - cx) * k + side) / a, (abs(y / SC - cy) * k + side) / b) for g in letters for r in g for x, y in r)
        k *= min(1.0, 0.97 / far)
    letters = [[[(int((cx + (x / SC - cx) * k) * SC), int((cy + (y / SC - cy) * k) * SC)) for x, y in r] for r in g] for g in letters]
    q *= k
    U = B._join(letters)
    layer = "Stones" if B.SOLID.get() else "Logo"
    edge = lambda t: B._clip(B.off(B.move(pc.CleanPolygons(U, 0.0004 * m * SC), 0.02 * b, 0.07 * b), M.rim * q + 0.17 * b * (1 - t)), P, pc.CT_INTERSECTION)
    under = [(s.fill, Q) for s, Q in ((s, B._clip([[(int(x * SC), int(y * SC)) for x, y in r] for r in subpaths(s.path) if len(r) > 2], P, pc.CT_INTERSECTION)) for s in face[-6000:]) if Q]
    if len(under) < 500:
        for j in range(14):                                                   # a soft shadow
            plate._shadow(doc, layer, under, edge(j / 14), 0.05 + 0.045 * j, 0.0012 * m)
    else:                                                                     # (stones all over the oval: the word lies on a strip of dark metal)
        doc.add(layer, Shape(B._to_path(edge(0.4)), fill=mix(M.mt[0], "#050208", 0.5), evenodd=True))
    return letters, q


def bling_lens(rng, W, H, pal=None):
    """Two heavy lines that close round an oval, and a third one shining in it."""
    from . import bling as B
    L = B._look(rng, ["chrome", "chrome", "leaf", "diamonds", "diamonds", "tread", "marble", "liquid"], ["gold", "gold", "gold", "silver", "silver", "rose"], ["bebas", "montserrat_bold", "arvo", "arvo", "abril"], ["straight"], ["down", "deep", "left", "right"], BACKS, ["diamond"] * 7 + GEMS)
    lines = B._three(rng)
    if japanese.has(lines[0]) and not params.get().word.strip():              # (short ones: they are bent a good deal here)
        lines = list(rng.choice([q for q in japanese.TRIPLES if len(q[0]) < 3])[:3])
    if len(lines) == 1:
        w = lines[0].split()
        lines = [w[0], " ".join(w[1:-1]) or w[-1], w[-1]] if len(w) > 2 else lines
    if len(lines) == 2:
        lines = [lines[0], "", lines[1]]
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    if len(lines) < 3 or B._own(rng):
        for letters, h in B._stack(rng, lines[0], L, B._box(W, H, 0.84, 0.64, 0.48), None):
            B._word(doc, rng, letters, L, h, W, H)
        return _done(doc, rng, L, glow, W, H, "bling_lens", "Custom Logo" if B._own(rng) else " ".join(lines), "Letters", ["emblem"])
    w = min(0.84 * W, 1.42 * H)
    h = min(0.82 * H, 0.70 * w)
    cx, cy = W / 2, 0.49 * H
    a, b = 0.415 * w, (0.110 if japanese.has(lines[0]) else 0.185) * h                                               # the oval
    top, foot = cy - h / 2, cy + h / 2
    gap = 0.050 * h
    oval = lambda x: (b + gap) * math.sqrt(max(0.0, 1 - min(1.0, abs(x) / (1.13 * a)) ** 2))
    flare = rng.uniform(0.03, 0.10) * h

    def line(text, up):
        y0, y1 = (top, cy) if up else (cy, foot)
        tall = y1 - y0
        f = (lambda u: (flare * (1 - u * u) / tall, 1 - (oval(u * w / 2) + 0.022 * h) / tall)) if up else (lambda u: ((oval(u * w / 2) + 0.022 * h) / tall, 1 - flare * (1 - u * u) / tall))
        G, q = B._set_to(text, L.font, (cx - w / 2, y0, cx + w / 2, y1), f, L.lt)
        return G, 0.42 * h * japanese.fine(text)
    P = [flat([(cx + a * math.cos(TAU * i / 160), cy + b * math.sin(TAU * i / 160)) for i in range(160)])]
    K = _shift(L, rng.choice([q for q in ("marble", "candy", "chrome", "chrome") if q != L.face]), rng) if params.get().bl_face in ("auto", "") else copy.copy(L)
    K.border, K.rim, K.spark = rng.choice(["stones", "duo", "beads"]), 0.030, 0.6
    small = lines[1]
    one = params.get().word_set >= 48                                         # the oval and what it says are one piece: an emblem

    def oval_():
        B._word(doc, rng, [P], K, 0.42 * h, W, H)
    if small and not one:
        oval_()
    for text, up in ((lines[0], True), (lines[-1], False)):
        letters, q = line(text, up)
        B._word(doc, rng, letters, L, q, W, H)
        if up and small and one:                                              # (before the sides of the upper line, so that its ring is seen all round)
            K.lean = tuple(0.45 * q for q in K.lean)
            on = doc.layer("Stones" if B.SOLID.get() and K.face != "polished" else "Logo")
            n = len(on)
            oval_()
            face = [s for s in on[n:] if s.fill]
    if small:
        M = _shift(L, "iced" if L.metal != "gold" or rng.random() < 0.6 else "leaf", rng) if params.get().bl_face in ("auto", "") else copy.copy(L)
        M.st, M.stone = L.st, L.stone
        M.font = rng.choice(["blackletter", "blackletter", "lobster", L.font]) if params.get().bl_font in ("auto", "") else L.font
        M.lean = tuple((0.10 if one else 0.5) * q for q in L.lean)
        f = lambda u: (0.5 - 0.5 * math.sqrt(1 - 0.72 * u * u), 0.5 + 0.5 * math.sqrt(1 - 0.72 * u * u))
        ww = min(1.66 * a, 0.62 * b * 2 * len(small))
        letters, q = B._set_to(small, M.font, (cx - ww / 2, cy - 0.74 * b, cx + ww / 2, cy + 0.70 * b), f, L.lt * 0.6)
        if one and letters:
            letters, q = _inlaid(doc, letters, q, M, P, cx, cy, a, b, min(W, H), face)
        B._word(doc, rng, letters, M, q, W, H)
        if one and letters and B.SOLID.get():                                 # (where the lines of a video come one by one, it comes with its oval)
            doc.solid["cuts"].pop()
    return _done(doc, rng, L, glow, W, H, "bling_lens", " ".join(q for q in lines if q), "Lines Closing Round an Oval", ["emblem", "oval", "crew"])


def bling_initial(rng, W, H, pal=None):
    """A giant first letter, and the rest of the word beside it."""
    from . import bling as B
    L = B._look(rng, ["diamonds", "diamonds", "leaf", "chrome", "halves", "marble"], ["gold"] * 5 + ["silver", "silver", "rose"], ["abril", "blackletter", "blackletter", "arvo", "shrikhand"], ["straight"], ["down", "left", "right", "deep"], BACKS, ["diamond"] * 7 + GEMS)
    lines, _t = B._lines(rng, 2)
    words = " ".join(lines).split()
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    if B._own(rng) or len(words[0]) < 3 or japanese.has(words[0]) and (len(words[0]) > 4 or words[0][0] in "一二三上下大天"):
        for letters, h in B._stack(rng, lines[0], L, B._box(W, H, 0.84, 0.64, 0.48), lines if len(lines) > 1 else None):
            B._word(doc, rng, letters, L, h, W, H)
        return _done(doc, rng, L, glow, W, H, "bling_initial", "Custom Logo" if B._own(rng) else " ".join(lines), "Letters", ["emblem"])
    first, rest, more = words[0][0], words[0][1:], " ".join(words[1:])
    w = 0.86 * W
    tall = min(0.70 * H, 0.52 * w)
    x0, y0 = (W - w) / 2, 0.48 * H - tall / 2
    big = B._set_to(first, L.font, (x0, y0, x0 + 0.34 * w, y0 + tall), lambda u: (0.0, 1.0), L.lt, True)
    R = [q for g in big[0] for r in g for q in r]
    right = max(q[0] for q in R) / SC + 0.02 * w
    font = rng.choice(["bebas", "montserrat_bold", "arvo"]) if params.get().bl_font in ("auto", "") else L.font
    N = _shift(L, rng.choice([q for q in ("leaf", "iced", "chrome", "candy", "tread") if q != L.face]), rng) if params.get().bl_face in ("auto", "") else copy.copy(L)
    N.font = font
    room = x0 + w - right
    cut = 0.60 if more else 0.74
    a = y0 + (0.10 if more else 0.14) * tall
    one = B._set_to(rest, font, (right, a, right + min(room, 0.52 * cut * tall * len(rest) * 1.25), a + cut * tall * (1 if more else 0.98)), lambda u: (0.0, 1.0), L.lt)
    far = max(q[0] for g in one[0] for r in g for q in r) / SC
    parts = [(one, N)]
    if more:
        M = _shift(L, L.face if L.face not in ("halves",) else "iced", rng) if params.get().bl_face in ("auto", "") else copy.copy(L)
        M.st, M.stone = L.st, L.stone
        far = max(far, right + min(room, 0.13 * tall * len(more)))
        parts.append((B._set_to(more, font, (right, a + (cut + 0.075) * tall, far, y0 + 0.90 * tall), lambda u: (0.0, 1.0), L.lt), M))
    d = (W - (far + min(q[0] for q in R) / SC)) / 2                           # all of it in the middle
    put = lambda G: [B.move(g, d, 0) for g in G]
    for (letters, q), K in parts:
        B._word(doc, rng, put(letters), K, q, W, H)
    B._word(doc, rng, put(big[0]), L, 0.62 * tall * japanese.fine(first), W, H)
    return _done(doc, rng, L, glow, W, H, "bling_initial", " ".join(words), "Giant First Letter", ["initial", "monogram", "emblem"])


def bling_floor(rng, W, H, pal=None):
    """A word that stands, and a line that lies on the floor in front of it, running towards you."""
    from . import bling as B
    L = B._look(rng, ["diamonds", "diamonds", "diamonds", "leaf", "halves", "marble", "cash"], ["gold"] * 5 + ["silver", "silver", "rose"], FONTS, ["bridge", "arc", "straight", "bulge"], ["down", "deep"], BACKS, ["diamond"] * 7 + GEMS)
    lines, typed = B._lines(rng, 2)
    if len(lines) == 1 and not B._own(rng):
        q = lines[0].split()
        lines = [" ".join(q[:-1]), q[-1]] if len(q) > 1 else [lines[0]] + ([] if typed else [rng.choice([s for s in (["東京", "大阪", "最高", "伝説"] if japanese.has(lines[0]) else B.BIG) if s not in lines[0]])])
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    two = len(lines) > 1 and not B._own(rng)
    box = B._box(W, H, 0.80, 0.46 if two else 0.62, 0.36 if two else 0.48)
    G = B._stack(rng, lines[0], L, box, lines[:-1] if len(lines) > 2 else [lines[0]] if two else None)
    for letters, h in G:
        B._word(doc, rng, letters, L, h, W, H)
    if two and G:
        R = [q for g in G[-1][0] for r in g for q in r]
        h = G[-1][1]
        x0, x1 = min(q[0] for q in R) / SC, max(q[0] for q in R) / SC
        cols = [(i, max([y / SC for x, y in R if i <= (x / SC - x0) / (x1 - x0) * 24 < i + 1] or [0])) for i in range(24)]
        foot = max(y for _i, y in cols)
        arch = L.bend in ("bridge", "arc")
        N = _shift(L, rng.choice([q for q in ("chrome", "leaf", "candy", "liquid", "steel") if q != L.face]), rng) if params.get().bl_face in ("auto", "") else copy.copy(L)
        N.lean, N.rim, N.border, N.spark = (0.0, 0.055, 0.0), 0.040, "plain", 0.8 * L.spark
        mid = [y for i, y in cols if 6 <= i < 18 and y]
        rise = (foot - min(mid)) if arch and mid else 0.0                     # under an arch it comes out of the gate
        wide = min(0.94 * W, 1.16 * (x1 - x0))
        t = min(0.30 * H, 0.17 * wide, H * 0.95 - foot)
        y0 = foot + 0.10 * h + 0.06 * h
        sag = 0.72 * rise
        text = " ".join(lines[1:]) if len(lines) == 2 else lines[-1]
        ww = min(wide, 0.30 * t * len(text) * (5.6 if japanese.has(text) else 3.2))
        letters, _q = B._set_to(text, rng.choice([L.font, "bebas", "montserrat_bold"]) if L.font != "blackletter" else "montserrat_bold", (-0.5, 0, 0.5, 1), lambda u: (0.0, 1.0), L.lt + 0.006, scale=1000)
        cx = W / 2

        def lay(x, y):
            u, v = x / 1000, y / 1000
            v = v ** 1.25
            return cx + u * ww * (0.64 + 0.36 * v), y0 + t * v - sag * (1 - 4 * u * u) * (1 - 0.75 * v)
        B._word(doc, rng, _map(letters, lay), N, 0.62 * t * japanese.fine(text), W, H)
    return _done(doc, rng, L, glow, W, H, "bling_floor", "Custom Logo" if B._own(rng) else " ".join(lines), "Standing Word and a Line Lying on the Floor", ["perspective", "headline", "metallic"])


STYLES = {"bling_script": "Handwritten name, a colored glass edge and a swash", "bling_burn": "Burning iron letters in flames", "bling_bars": "A slanted word between two bars",
          "bling_lens": "Lines that close round an oval", "bling_initial": "A giant first letter", "bling_floor": "A line that lies on the floor in front"}
GENERATORS = {"bling_script": bling_script, "bling_burn": bling_burn, "bling_bars": bling_bars, "bling_lens": bling_lens, "bling_initial": bling_initial, "bling_floor": bling_floor}
