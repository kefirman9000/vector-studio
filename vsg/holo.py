"""Letters like balloons of holographic foil on a page of pastel, with stickers round them, as in 2001. The letters are blown up in earnest: the foil mirrors a studio, and its
colour changes with the way it faces."""
import math
import random

import numpy as np

from .core import Doc, Path, Shape, mix, polygon
from .geoart import AND, SUB, _clip
from .metalfin import bounds, off
from .overprint import SC, _to_path

TAU, F = math.tau, np.float32
FOILS = {"auto": "Random", "holo": "Holographic", "pink": "Pink chrome", "silver": "Silver", "gold": "Gold", "blue": "Ice blue", "lilac": "Lilac", "lime": "Lime chrome"}
PAGES = {"auto": "Random", "pastel": "Pink to blue", "peach": "Peach to lilac", "mint": "Mint to sky", "night": "Dark violet", "chrome": "Silver grid", "butter": "Butter to pink"}
STICK = {"auto": "Random", "mixed": "Hearts, stars and more", "hearts": "Hearts", "stars": "Stars", "butterflies": "Butterflies", "flowers": "Flowers", "none": "None"}
OPTIONS = (("bling_holo",), [("hl_foil", "Foil", FOILS), ("hl_page", "Page", PAGES), ("hl_stick", "Stickers", STICK)])
# from the darkest thing that the foil mirrors to its light
FOIL = {"holo": ["#3A1F4E", "#7A3A8E", "#C85AB8", "#FF8AC0", "#FFC08A", "#F8F09A", "#A8F0C0", "#7ADCF4", "#8AA8FA", "#C0A8F8", "#F0D8FA", "#FFFFFF"], "pink": ["#4A0A30", "#9A1E66", "#E0489A", "#FF86C4", "#FFB8DE", "#FFDCEE", "#FFFFFF"],
        "silver": ["#1E242E", "#4A5464", "#8490A2", "#B4BECC", "#DCE4EC", "#F6F9FC", "#FFFFFF"], "gold": ["#4A2604", "#9A5E0C", "#DC9A1E", "#FFCE50", "#FFE898", "#FFF8DC", "#FFFFFF"], "blue": ["#0C2A5A", "#2A62B0", "#5AA4EA", "#96D0FA", "#C8EAFF", "#EAF8FF", "#FFFFFF"],
        "lilac": ["#2A1258", "#5E36A8", "#9A74E0", "#C4AAF6", "#E2D4FF", "#F6F0FF", "#FFFFFF"], "lime": ["#1E3A06", "#4E8A0E", "#8ED42A", "#C4F45A", "#E6FF9E", "#F8FFE0", "#FFFFFF"]}
PAGE = {"pastel": ("#FFC4DA", "#E6CDEE", "#AEDBF6"), "peach": ("#FFD9BE", "#FBC4D6", "#CDBBF2"), "mint": ("#C6F4DC", "#C4ECF4", "#B6CEF8"), "night": ("#1A0C3A", "#3A1660", "#12275E"), "chrome": ("#F2F4F8", "#DDE3EC", "#C6CEDC"), "butter": ("#FFF2BE", "#FFDCCB", "#FFC0DC")}
SAY = [q.strip() for q in """Y2K BABY, CYBER GIRL, CYBER BABE, CYBER ANGEL, DIGITAL ANGEL, BABY DOLL, GLITTER GIRL, GLOSSY, LIP GLOSS, BUBBLEGUM, POP STAR, POP PRINCESS, IT GIRL, GIRLS NIGHT, GIRL POWER, GIRLY POP, THATS HOT STUFF, SO CUTE, SO FETCHING, XOXO, BFF, BESTIES, BESTIE, CRUSH, DREAMY, DAYDREAM,
    ANGEL, SUGAR RUSH, SWEET DREAMS, CANDY, LOLLIPOP, SPARKLE, SHINE, ICONIC, MAIN CHARACTER, SLUMBER PARTY, MOVIE NIGHT, MALL RAT, DIAL UP, LOADING, AWAY MESSAGE, TTYL, BRB, LOL, FLIP PHONE, FUTURE, FUTURE NOSTALGIC, MILLENNIUM, CLUB 2000, 2000, SUMMER 2003, BUTTERFLY, STARGIRL ENERGY, MOON CHILD, ANGEL NUMBER, GOOD LUCK BABE HUGS, HEARTBREAK CLUB, HAPPY BIRTHDAY, BIRTHDAY GIRL, LOVE, LOVE ME, KISS KISS""".split(",")]
SAY = [q for q in SAY if q not in ("THATS HOT STUFF", "SO FETCHING", "FUTURE NOSTALGIC", "STARGIRL ENERGY", "GOOD LUCK BABE HUGS")]


def _blown(P, box, side):
    """How high the foil stands over every place of the letters P, on a grid: (heights, the letters, grid)."""
    from PIL import Image, ImageDraw
    from .ugkit import gauss
    x0, y0, x1, y1 = box
    s = max(x1 - x0, y1 - y0) / side
    nx, ny = int((x1 - x0) / s) + 1, int((y1 - y0) / s) + 1
    im = np.zeros((ny * 3, nx * 3), bool)
    for r in P:
        one = Image.new("1", (nx * 3, ny * 3))
        ImageDraw.Draw(one).polygon([((x / SC - x0) / s * 3, (y / SC - y0) / s * 3) for x, y in r], fill=1)
        im ^= np.asarray(one)
    M = im.reshape(ny, 3, nx, 3).mean((1, 3)).astype(F)
    return M, s, lambda q: gauss(M, q)


def _letters(doc, letters, h, foil, g, side):
    """Every letter a balloon of its own."""
    from . import film
    from .bling import _soft, _steps
    from .solids import _studio
    from .trippy import _over, _path
    cols = _soft(_steps(FOIL[foil], 60), 3.0, 90 if foil == "holo" else 70)
    by = [[] for _ in cols]
    lut = film.colours(cols)
    for no, P in enumerate(letters):
        if not P:
            continue
        b = [q / SC for q in bounds(P)]
        pad = 0.10 * h
        n = min(230, max(90, int(230 * max(b[2] - b[0], b[3] - b[1]) / (1.3 * h))))
        M, s, blur = _blown(P, (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad), n)
        u = h / s
        U = sum(w * np.clip(2 * blur(u * q) - 1, 0, 1) for q, w in ((0.014, 0.16), (0.030, 0.24), (0.058, 0.32), (0.105, 0.28)))
        Z = np.sqrt(np.clip(U, 0, 1) * (2 - np.clip(U, 0, 1)))
        from .ugkit import gauss
        Z = gauss(Z.astype(F), max(0.7, 0.012 * u))
        ny, nx = Z.shape
        Y, X = np.mgrid[0:ny, 0:nx].astype(F)
        x, y = (X - nx / 2) / u, (Y - ny / 2) / u
        # the foil is not quite smooth: long soft dents, and small creases along its edge
        Z = Z + 0.045 * np.sin(5.1 * x + 3.7 * y + no) * np.sin(4.3 * y - 2.2 * x + 2 * no) * (M > 0.5)
        rim = np.exp(-((U - 0.18) / 0.13) ** 2)
        Z = Z + 0.016 * rim * np.sin(44 * x + 9 * np.sin(6 * y)) * np.sin(38 * y + 7 * np.sin(5 * x) + no)
        gy, gx = np.gradient(Z * u * 0.19)
        k = 1 / np.sqrt(gx * gx * 2.2 + gy * gy * 2.2 + 1)
        nx_, ny_, nz = -gx * 1.48 * k, -gy * 1.48 * k, k
        rx, ry, rz = 2 * nz * nx_ + 0.30 * x, 2 * nz * ny_ + 0.30 * y, 2 * nz * nz - 1
        q = np.sqrt(rx * rx + ry * ry + rz * rz)
        rx, ry, rz = rx / q, ry / q, rz / q
        v = _studio(rx, ry, rz)
        lit = np.clip(-0.48 * nx_ - 0.66 * ny_ + 0.58 * nz, 0, 1)
        if foil == "holo":                                                    # its colour runs through the rainbow with the angle; lamps stay white, edges dark
            def tone(p, a_=4.4 * ry + 2.9 * rx + 2.0 * x + 0.8 * no, b_=2.1 * rx - 1.2 * y, v=v, lit=lit):
                t = 0.16 + 0.68 * (0.5 + 0.5 * np.sin(a_ + p + 1.3 * np.sin(b_)))
                t = t * (1 - np.clip((0.20 - v) * 3.4, 0, 0.80))
                t = np.where(v > 0.60, t + (1 - t) * np.clip((v - 0.60) * 3.0, 0, 1), t)
                t = np.where(lit > 0.965, t + (1 - t) * np.clip((lit - 0.965) * 40, 0, 1), t)
                return gauss(np.clip(t, 0, 0.998).astype(F), 0.75)
        else:
            def tone(p, rx=rx, ry=ry, rz=rz, lit=lit):                       # (the lamps go to and fro)
                a_ = 0.16 * math.sin(p)
                v = _studio(rx * math.cos(a_) + rz * math.sin(a_), ry + 0.06 * (math.cos(p) - 1), rz * math.cos(a_) - rx * math.sin(a_))
                return gauss(np.clip(0.92 * v + 0.20 * lit, 0, 0.998).astype(F), 0.75)
        t = tone(0.0)
        back = (b[0] - pad + 0.5 * s, b[1] - pad + 0.5 * s, s)
        part = (gauss(M, 0.5) - 0.48) * 8
        doc.foil.append((tone, part, back, lut))
        for i in range(1, len(cols)):
            G = np.minimum((t * len(cols) - i), part)
            p = _path(_over(G, 0.0), back)
            if p is not None:
                by[i].append(p)
    for c, L in zip(cols, by):
        if L:
            p = Path()
            for q in L:
                p.cmds += q.cmds
            doc.add("Letters", Shape(p, evenodd=True, fill=c))
    return cols


def _heart(n=44):
    return [(0.062 * 16 * math.sin(a) ** 3, -0.062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) - 0.04) for a in (TAU * i / n for i in range(n))]


def _star(k=5, inner=0.48, n=None):
    return [((1 if i % 2 == 0 else inner) * math.sin(math.pi * i / k), -(1 if i % 2 == 0 else inner) * math.cos(math.pi * i / k)) for i in range(2 * k)]


def _spark():
    P = []
    for i in range(4):
        a = TAU * i / 4
        for t in range(8):
            b = a + TAU / 4 * t / 8
            P.append((math.copysign(abs(math.sin(b)) ** 2.7, math.sin(b)) * 0.96, -math.copysign(abs(math.cos(b)) ** 2.7, math.cos(b)) * 1.12))
    return P


def _butterfly():
    up = [(0.05, -0.10), (0.25, -0.62), (0.62, -0.90), (0.95, -0.80), (0.98, -0.42), (0.72, -0.06), (0.52, 0.06), (0.70, 0.30), (0.66, 0.62), (0.40, 0.78), (0.18, 0.55), (0.05, 0.20)]
    from .riches import _smooth
    R = _smooth(up, 6)
    return [q for q in R if q[0] > 0.02] + [(-a, b) for a, b in R[::-1] if a > 0.02]


def _flower():
    return [((0.62 + 0.38 * abs(math.cos(2.5 * a)) ** 0.7) * math.sin(a), -(0.62 + 0.38 * abs(math.cos(2.5 * a)) ** 0.7) * math.cos(a)) for a in (TAU * i / 90 for i in range(90))]


def _bolt():
    return [(0.22, -1.0), (-0.52, 0.12), (-0.06, 0.12), (-0.24, 1.0), (0.54, -0.20), (0.08, -0.20), (0.50, -1.0)]


FORM = {"heart": _heart, "star": _star, "spark": _spark, "butterfly": _butterfly, "flower": _flower, "bolt": _bolt}


def _sticker(doc, g, kind, x, y, r, turn, c, how, dark, S):
    """A sticker with a white border: glitter, clear with a line round it, or glossy."""
    co, si = math.cos(turn), math.sin(turn)
    P = [[(int((x + r * (a * co - b * si)) * SC), int((y + r * (a * si + b * co)) * SC)) for a, b in FORM[kind]()]]
    P = off(off(P, 0.045 * r), -0.0 * r)
    out = lambda Q, col: Q and doc.add("Stickers", Shape(_to_path(Q), fill=col, evenodd=True))
    wide = off(P, 0.17 * r)
    low = [[(a + int(0.030 * r * SC), b + int(0.055 * r * SC)) for a, b in q] for q in wide]
    for i in range(5):
        out(off(low, 0.055 * r * (1 - i / 4)), mix(S, "#5A3A7A" if not dark else "#000000", 0.05 + 0.045 * i))
    out(wide, "#FFFFFF")
    line = mix(c, "#0A2A7A" if g.random() < 0.4 else c, 0.35)
    out(off(P, 0.05 * r), line if how != "gloss" else mix(c, "#FFFFFF", 0.35))
    inner = off(P, -0.035 * r)
    if not inner:
        return
    if how == "clear":
        out(inner, mix(c, "#FFFFFF", 0.80))
        return
    out(inner, c)
    from .bling import _inside
    if how == "glitter":
        many = 620
        q = np.column_stack([g.uniform(x - 1.1 * r, x + 1.1 * r) * 0 + np.array([g.uniform(x - 1.1 * r, x + 1.1 * r) for _ in range(many)]), np.array([g.uniform(y - 1.1 * r, y + 1.1 * r) for _ in range(many)])])
        q = q[_inside(q, off(P, -0.055 * r) or P)]
        by = {}
        for a, b in q.tolist():
            s, t = r * g.choice([0.016, 0.022, 0.030, 0.042]), g.uniform(0, TAU)
            col = g.choice([mix(c, "#FFFFFF", 0.75), mix(c, "#FFFFFF", 0.45), "#FFFFFF", mix(c, "#5A2A8A", 0.35), "#BFEFFF", "#FFD2F0", mix(c, "#000000", 0.2)])
            by.setdefault(col, []).append([(int((a + s * math.cos(t + TAU * i / 5)) * SC), int((b + s * math.sin(t + TAU * i / 5)) * SC)) for i in range(5)])
        for col, L in by.items():
            doc.add("Stickers", Shape(_to_path([w if _ccw(w) else w[::-1] for w in L]), fill=col))
    shine = _clip(inner, [[(int((x - 0.34 * r + 0.42 * r * math.cos(a) * 1.1) * SC), int((y - 0.40 * r + 0.26 * r * math.sin(a)) * SC)) for a in (TAU * i / 30 for i in range(30))]], AND)
    out(off(shine, -0.05 * r) if how == "gloss" else None, mix(c, "#FFFFFF", 0.72))


def _ccw(q):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1])) > 0


def bling_holo(rng, W, H, pal=None):
    from . import film
    return film.made(rng, W, H, _make, film.shimmer) or _make(rng, W, H)


def _make(rng, W, H):
    from . import bling as B, params, picks
    from .trippy import _over, _path
    p = params.get()
    g = random.Random(rng.getrandbits(40))
    foil = B._pick("hl_foil", rng.choice(["holo"] * 8 + ["pink", "pink", "silver", "gold", "blue", "lilac", "lime"]))
    foil = foil if foil in FOIL else "holo"
    page = B._pick("hl_page", {"dark": "night", "white": "chrome", "light": "chrome"}.get(p.background) or rng.choice(["pastel"] * 5 + ["peach", "peach", "mint", "mint", "butter", "night", "night", "chrome"]))
    page = page if page in PAGE else "pastel"
    stick = B._pick("hl_stick", rng.choice(["mixed"] * 6 + ["hearts", "stars", "butterflies", "flowers", "none"]))
    lines, typed = B._lines(rng, 3)
    if not typed:
        lines = [rng.choice(SAY)] if rng.random() < 0.85 else lines
    C = list(PAGE[page])
    own = picks.get("back")
    if own:
        C = picks.spread(own, 3)
    doc = Doc(W, H, C[1])
    for n in ("Wall", "Stickers", "Under", "Letters"):
        doc.layer(n)
    doc.gems, doc.stars, doc.lit, doc.fronts, doc.foil = [], [], [], [], []
    m = min(W, H)
    nx = 150
    s = max(W, H) / nx                                                        # the page: clouds of colour that run into one another
    Y, X = np.mgrid[0:int(H / s) + 4, 0:int(W / s) + 4].astype(F)
    a = np.random.default_rng(rng.getrandbits(32))
    way = rng.choice([1, -1])
    T = 0.5 + 0.46 * ((X / X.max() - 0.5) * way + (Y / Y.max() - 0.5)) + 0.30 * (B._noise(a, *X.shape, 46) - 0.5)
    cols = B._soft(B._steps(C, 40), 1.6, 90)
    doc.background = cols[0]
    for i in range(1, len(cols)):
        q = _path(_over(np.clip(T, 0, 0.999) * len(cols), i), (-1.5 * s, -1.5 * s, s))
        if q is not None:
            doc.add("Wall", Shape(q, evenodd=True, fill=cols[i]))
    dark = page == "night"
    if page in ("chrome", "night"):                                           # a thin grid
        d, c = m / 11, mix(C[1], "#FFFFFF" if dark else "#7A8AA8", 0.16 if dark else 0.34)
        w = 0.0011 * m
        L = [[(i * d - w, 0), (i * d + w, 0), (i * d + w, H), (i * d - w, H)] for i in range(1, int(W / d) + 1)] + [[(0, j * d - w), (W, j * d - w), (W, j * d + w), (0, j * d + w)] for j in range(1, int(H / d) + 1)]
        for q in L:
            doc.add("Wall", Shape(polygon(q), fill=c))
    K = B.Look()
    K.font, K.bend, K.arch, K.lt = B._pick("bl_font", rng.choice(["fredoka"] * 6 + ["montserrat_bold", "shrikhand"])), B._pick("bl_bend", rng.choice(["straight"] * 4 + ["arc", "bulge", "wave"])), 0.45, 0.0
    K.lt = {"fredoka": 0.030, "montserrat_bold": 0.012}.get(K.font, 0.0)
    K.bend = "arc" if K.bend == "bridge" else K.bend
    k = min(1.25, B.size())
    w, h = min(0.92 * W, 0.74 * W * k), min(0.84 * H, 0.64 * H * k)
    box = (W / 2 - w / 2, H / 2 - h / 2, W / 2 + w / 2, H / 2 + h / 2)
    said = lines if len(lines) > 1 else B._wrap(lines[0], w / h)
    G = [(L, h_) for L, h_ in B._stack(rng, lines[0], K, box, said) if L]
    G = [([off(off(q, -0.030 * h_), 0.050 * h_) for q in L], h_) for L, h_ in G]      # round at every corner
    U = B._join([q for L, _h in G for q in L])
    hh = max(h_ for _L, h_ in G)
    doc.lit.append((U, hh))
    edge = off(off(U, 0.19 * hh), -0.06 * hh)                                 # the border of the sticker, of milky film, and its shadow
    low = [[(x + int(0.02 * hh * SC), y + int(0.055 * hh * SC)) for x, y in r] for r in edge]
    mid = C[1]
    for i in range(12):
        t = i / 11
        q = off(low, 0.085 * hh * (1 - t))
        doc.add("Under", Shape(_to_path(q), fill=mix(mid, "#4A2A72" if not dark else "#05020F", 0.03 + 0.17 * t), evenodd=True))
    doc.add("Under", Shape(_to_path(edge), fill=mix(mid, "#FFFFFF", 0.72 if not dark else 0.20), evenodd=True))
    doc.add("Under", Shape(_to_path(_clip(edge, off(edge, -0.010 * hh), SUB)), fill=mix(mid, "#FFFFFF", 0.95 if not dark else 0.55), evenodd=True))
    near = off(U, 0.020 * hh)
    for i in range(5):
        doc.add("Under", Shape(_to_path(off([[(x + int(0.010 * hh * SC), y + int(0.022 * hh * SC)) for x, y in r] for r in near], 0.020 * hh * (1 - i / 4))), fill=mix(mix(mid, "#FFFFFF", 0.62 if not dark else 0.20), "#4A2A72", 0.06 + 0.07 * i), evenodd=True))
    side = 230
    for L, h_ in G:
        for q in L:
            doc.add("Letters", Shape(_to_path(off(q, 0.006 * h_)), fill=mix(FOIL[foil][0], FOIL[foil][1], 0.4), evenodd=True))
        cols_ = _letters(doc, L, h_, foil, g, side)
    if stick != "none":                                                       # stickers where there is room for them
        taken = off(edge, 0.03 * m)
        pool = {"hearts": ["heart"], "stars": ["star", "star", "spark"], "butterflies": ["butterfly"], "flowers": ["flower"]}.get(stick, ["heart", "heart", "star", "star", "spark", "butterfly", "flower", "bolt"])
        hues = ["#FF7AB8", "#7AC8FA", "#B48AF8", "#FFA0D0", "#8AE8D8", "#FFD45A"]
        at = []
        for i in range(2600):
            r = m * (0.095 if len(at) < 4 else 0.070 if len(at) < 9 else 0.042) * g.uniform(0.8, 1.15)
            x, y = g.uniform(1.35 * r, W - 1.35 * r), g.uniform(1.35 * r, H - 1.35 * r)
            if any(math.hypot(x - a_, y - b_) < 1.32 * (r + c_) for a_, b_, c_ in at):
                continue
            ring = np.array([(x + 1.25 * r * q * math.cos(TAU * j / 10), y + 1.25 * r * q * math.sin(TAU * j / 10)) for j in range(10) for q in (0.5, 1.0)])
            if B._inside(ring, taken).any():
                continue
            kind = g.choice(pool)
            how = g.choice(["glitter", "glitter", "gloss", "clear"])
            base = T[min(T.shape[0] - 1, int(y / s) + 1), min(T.shape[1] - 1, int(x / s) + 1)]
            _sticker(doc, g, kind, x, y, r, g.uniform(-0.45, 0.45), g.choice(hues), how, dark, cols[int(max(0, min(0.999, float(base))) * len(cols))])
            at.append((x, y, r))
            if len(at) > 15:
                break
    for i in range(g.choice([3, 4, 5])):                                      # lights on the foil
        r = g.choice([q for q in U if len(q) > 3])
        x, y = min(r, key=lambda q: q[1] * g.uniform(0.9, 1.1) + 0.4 * q[0])
        z = hh * g.uniform(0.07, 0.15)
        doc.add("Letters", Shape(B._flare(x / SC + 0.05 * hh, y / SC + 0.05 * hh, z), fill="#FFFFFF"))
    for n in [n for n, q in doc.layers if not q]:
        doc.layers = [e for e in doc.layers if e[0] != n]
    B._reach(doc, W, H)
    B.thin.drawing(doc)
    word = "Custom Logo" if B._own(rng) else " ".join(lines).title().replace("'S", "'s")
    what = {"holo": "Holographic", "pink": "Pink Chrome", "silver": "Silver Chrome", "gold": "Gold Foil", "blue": "Ice Blue Chrome", "lilac": "Lilac Chrome", "lime": "Lime Chrome"}[foil]
    title = f"{word} {what} Balloon Lettering, Inflated 3D Foil Letters{' With Stickers' if stick != 'none' else ''}, Y2K Aesthetic Typography"
    inf = B._out("bling_holo", f"{word} {what} Balloon Lettering", title, [f"{word} Y2K Lettering", f"{what} Balloon Letters", "Inflated 3D Typography"], f"{word} in shiny inflated foil letters.",
                 ["y2k", "holographic" if foil == "holo" else "chrome", "balloon", "inflated", "3d", "foil", "lettering", "typography", "stickers", "iridescent", "2000s", "pastel", "glossy", "cute", *[q.lower() for q in word.split() if len(q) > 2]], [FOIL[foil][len(FOIL[foil]) // 2], C[0], C[2]], doc.background)
    return doc, inf


STYLES = {"bling_holo": "Y2K foil balloon letters with stickers"}
GENERATORS = {"bling_holo": bling_holo}
