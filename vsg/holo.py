"""Letters like balloons of holographic foil on a page of pastel, with stickers round them, as in 2001. The letters are blown up in earnest: the foil mirrors a studio, and its
colour changes with the way it faces."""
import contextvars
import math
import random

import numpy as np

from . import japanese
from .core import Doc, Path, Shape, mix, polygon
from .geoart import AND, SUB, _clip
from .metalfin import bounds, off
from .overprint import SC, _to_path

TAU, F = math.tau, np.float32
FOILS = {"auto": "Random", "holo": "Holographic", "pink": "Pink chrome", "silver": "Silver", "gold": "Gold", "blue": "Ice blue", "lilac": "Lilac", "lime": "Lime chrome", "red": "Red chrome", "candy": "Holographic, pink", "ember": "Holographic, red to peach", "ice": "Holographic, blue", "oil": "Holographic, dark", "opal": "Holographic, pale pearl", "green": "Holographic, green", "neon": "Neon rainbow", "neonpink": "Neon pink and violet", "neonsun": "Neon sunset", "neonsea": "Neon ocean", "neonlime": "Neon lime"}
PAGES = {"auto": "Random", "pastel": "Pink to blue", "peach": "Peach to lilac", "mint": "Mint to sky", "night": "Dark violet", "chrome": "Silver grid", "butter": "Butter to pink", "blush": "Pink and red", "hot": "Hot pink", "black": "Black", "swirl": "Liquid hologram", "pumpkin": "Orange", "wine": "Deep red", "neon": "Liquid neon rainbow", "neonsun": "Liquid neon sunset", "neonsea": "Liquid neon ocean"}
STICK = {"auto": "Random", "mixed": "Hearts, stars and more", "hearts": "Hearts", "stars": "Stars", "butterflies": "Butterflies", "flowers": "Flowers", "love": "Hearts, lips and bows", "balloons": "Foil hearts on strings", "things": "Foil things: hearts, lips, bows ...", "halloween": "Foil things for Halloween", "xmas": "Foil things for Christmas", "easter": "Foil things for Easter", "party": "Foil things for a party", "space": "Foil planets and stars", "gadgets": "Foil gadgets of 2000", "shapes": "Abstract foil shapes", "lucky": "Foil lucky charms", "zoo": "Foil animals", "sea": "Foil sea animals", "none": "None"}
BEHIND = {"auto": "Random", "none": "Nothing", "heart": "One big foil heart", "two": "Two big foil hearts", "star": "A big foil star", "butterfly": "A big foil butterfly", "lips": "Big foil lips"}
HEARTO = {"auto": "Random", "yes": "Yes", "no": "No"}
PRINT = {"auto": "Random", "none": "None", "leopard": "Leopard spots", "zebra": "Zebra stripes", "stars": "Stars", "hearts": "Hearts"}
OPTIONS = (("bling_holo", "bling_lovefoil"), [("hl_foil", "Foil", FOILS), ("hl_page", "Page", PAGES), ("hl_stick", "Round it", STICK), ("hl_behind", "Behind the word", BEHIND), ("hl_heart", "A heart for the letter O", HEARTO), ("hl_print", "Printed on the letters", PRINT)])
# from the darkest thing that the foil mirrors to its light
FOIL = {"holo": ["#3A1F4E", "#7A3A8E", "#C85AB8", "#FF8AC0", "#FFC08A", "#F8F09A", "#A8F0C0", "#7ADCF4", "#8AA8FA", "#C0A8F8", "#F0D8FA", "#FFFFFF"], "pink": ["#4A0A30", "#9A1E66", "#E0489A", "#FF86C4", "#FFB8DE", "#FFDCEE", "#FFFFFF"],
        "silver": ["#1E242E", "#4A5464", "#8490A2", "#B4BECC", "#DCE4EC", "#F6F9FC", "#FFFFFF"], "gold": ["#4A2604", "#9A5E0C", "#DC9A1E", "#FFCE50", "#FFE898", "#FFF8DC", "#FFFFFF"], "blue": ["#0C2A5A", "#2A62B0", "#5AA4EA", "#96D0FA", "#C8EAFF", "#EAF8FF", "#FFFFFF"],
        "lilac": ["#2A1258", "#5E36A8", "#9A74E0", "#C4AAF6", "#E2D4FF", "#F6F0FF", "#FFFFFF"], "red": ["#3A0208", "#8A0618", "#D8122C", "#FF4A5E", "#FF98A4", "#FFDCE0", "#FFFFFF"], "lime": ["#1E3A06", "#4E8A0E", "#8ED42A", "#C4F45A", "#E6FF9E", "#F8FFE0", "#FFFFFF"],
        "candy": ["#5A1440", "#B03A8A", "#FF6AB4", "#FF9AC8", "#FFC4B4", "#FFE8C4", "#FFCDEA", "#E4B0FF", "#C298FF", "#F2C4FF", "#FFE8F8", "#FFFFFF"], "ember": ["#3A0418", "#8A0A34", "#E01450", "#FF3C6E", "#FF7A5A", "#FFB870", "#FFDCA4", "#FF98BE", "#F458BE", "#FFB0E0", "#FFE0F0", "#FFFFFF"],
        "ice": ["#0E1C4E", "#2A4AA0", "#4A8AE8", "#6AC8F8", "#96F0EA", "#D4FFE4", "#B4E2FF", "#9CACFF", "#C0A4FF", "#E0D6FF", "#F4F4FF", "#FFFFFF"], "oil": ["#05030C", "#1A0C3A", "#42147A", "#8A1EA0", "#D82A8A", "#FF7A4A", "#EEDC4A", "#34CC8C", "#12A4CC", "#2450D0", "#9484F4", "#FFFFFF"],
        "neon": ["#2A0A7A", "#6A1AE0", "#D01AE0", "#FF2E9A", "#FF6A3C", "#FFC41F", "#F6FF3C", "#4CF57E", "#14DCFF", "#2A7CFF", "#B08AFF", "#FFFFFF"],
        "neonpink": ["#3A0A6A", "#8A12C8", "#D41AE8", "#FF1FB0", "#FF5A9A", "#FF9A6A", "#FF4AC0", "#C83CFF", "#7A5CFF", "#C4A8FF", "#FFE4FA", "#FFFFFF"], "neonsun": ["#4A0A6A", "#C01AA8", "#FF2E8E", "#FF5A3C", "#FFA41A", "#FFE93C", "#FFB81F", "#FF5AA8", "#D02EF0", "#FF8AD8", "#FFE0F4", "#FFFFFF"],
        "neonsea": ["#0A0A5A", "#2A2CD8", "#1F7CFF", "#12D4FF", "#3CF5C4", "#B4FF6A", "#3CF0D0", "#2AA8FF", "#7A4CFF", "#C47AFF", "#ECE0FF", "#FFFFFF"], "neonlime": ["#06403A", "#0A9A6A", "#2AE06A", "#A8FF2A", "#F6FF3C", "#7CF54A", "#14E0B0", "#12B4FF", "#5A6CFF", "#A8B4FF", "#E8FFE0", "#FFFFFF"],
        "green": ["#06301C", "#0E6A3A", "#1FB060", "#5ADE7A", "#B4F27A", "#F6F4A0", "#B8FAD0", "#6AE8D0", "#58C8E8", "#A8F0D0", "#E4FFF0", "#FFFFFF"],
        "opal": ["#9A86B0", "#C8AED2", "#F4C6DC", "#FFE0D8", "#FFF8D8", "#DEFBE6", "#CAF0FA", "#CCD8FF", "#E6D6FF", "#FAECFC", "#FFF8FE", "#FFFFFF"]}
LOVE = contextvars.ContextVar("vector_studio_holo_love", default=False)       # only foils that go with Valentine's Day (lovewords.py)
NEONS = ("neon", "neonpink", "neonsun", "neonsea", "neonlime")
RAIN = {*NEONS, "green", "holo", "candy", "ember", "ice", "oil", "opal"}                         # those whose colour runs with the angle
DARK = {"night", "black", "wine"}
WHAT = {"holo": "Holographic", "pink": "Pink Chrome", "silver": "Silver Chrome", "gold": "Gold Foil", "blue": "Ice Blue Chrome", "lilac": "Lilac Chrome", "lime": "Lime Chrome", "red": "Red Chrome", "candy": "Pink Holographic", "ember": "Red Holographic", "ice": "Blue Holographic", "oil": "Dark Holographic", "opal": "Opal Holographic", "green": "Green Holographic", "neon": "Neon Rainbow Foil", "neonpink": "Neon Pink Foil", "neonsun": "Neon Sunset Foil", "neonsea": "Neon Ocean Foil", "neonlime": "Neon Lime Foil"}
FOILY = ("balloons", "things", "halloween", "xmas", "easter", "party", "space", "gadgets", "shapes", "lucky", "zoo", "sea")      # round the word: blown up, not flat stickers
SINCE = 46                                                                    # params.word_set from which on the newer foils and things come by chance
SWIRL = ["#FFB8DC", "#FFD6C0", "#FFF4C4", "#C8F6DC", "#B4E6FA", "#C4C4FC", "#E8C0FA", "#FFC4E4"]
RUN = {"swirl": SWIRL, "neonsun": ["#FFE93C", "#FFA41A", "#FF5A4A", "#FF2E8E", "#D41AE0", "#8A2CF2", "#FF2EB8", "#FF8A3C"], "neonsea": ["#1F5CFF", "#12B8FF", "#14F0E0", "#6AF5A0", "#14D8F0", "#4A5CFF", "#A83CFA", "#3A3CF0"],
       "neon": ["#FF2E9A", "#FF8A3C", "#FFE93C", "#4CF58E", "#1FD8FF", "#3A6CFF", "#A82CFA", "#FF2ED0"]}
PAGE = {"neonsun": ("#FF8A3C", "#FF2E8E", "#A82CFA"), "neonsea": ("#14E0E8", "#1F7CFF", "#7A3CFA"), "neon": ("#FF3CA8", "#A83CFA", "#1FC8FF"), "pumpkin": ("#FFB45A", "#FF8A2A", "#E85E10"), "wine": ("#8A1024", "#62081A", "#3A0410"), "hot": ("#FF7AC0", "#FF3C9E", "#E0187E"), "black": ("#15101C", "#0B080F", "#170C22"), "swirl": ("#FFC4E0", "#E6CCF6", "#BEE2FA"), "pastel": ("#FFC4DA", "#E6CDEE", "#AEDBF6"), "peach": ("#FFD9BE", "#FBC4D6", "#CDBBF2"), "mint": ("#C6F4DC", "#C4ECF4", "#B6CEF8"), "night": ("#1A0C3A", "#3A1660", "#12275E"), "chrome": ("#F2F4F8", "#DDE3EC", "#C6CEDC"), "blush": ("#FFD2DE", "#FF9EB8", "#F0607E"), "butter": ("#FFF2BE", "#FFDCCB", "#FFC0DC")}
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


def _letters(doc, letters, h, foil, g, side, layer="Letters", res=None, levels=None):
    """Every letter a balloon of its own."""
    from . import film
    from .bling import _soft, _steps
    from .solids import _studio
    from .trippy import _over, _path
    cols = _soft(_steps(FOIL[foil], max(60, levels or 0)), 3.0, levels or (90 if foil in RAIN else 70))
    by = [[] for _ in cols]
    lut = film.colours(cols)
    for no, P in enumerate(letters):
        if not P:
            continue
        b = [q / SC for q in bounds(P)]
        pad = 0.10 * h
        n = min(230, max(90, int(230 * max(b[2] - b[0], b[3] - b[1]) / (1.3 * h))))
        n = res or n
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
        if foil in RAIN:                                                      # its colour runs through the rainbow with the angle; lamps stay white, edges dark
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
        doc.foil.append((tone, part, back, lut, getattr(doc, "group", None)))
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
            doc.add(layer, Shape(p, evenodd=True, fill=c))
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


def _lips():
    from .riches import _smooth
    top = [(-1.0, -0.02), (-0.62, -0.34), (-0.26, -0.52), (0.0, -0.38), (0.26, -0.52), (0.62, -0.34), (1.0, -0.02)]
    low = [(0.66, 0.34), (0.30, 0.54), (0.0, 0.58), (-0.30, 0.54), (-0.66, 0.34)]
    return _smooth(top + low, 5)


def _bow():
    from .riches import _smooth
    half = [(0.10, -0.12), (0.45, -0.50), (0.86, -0.56), (1.0, -0.20), (0.92, 0.18), (0.55, 0.20), (0.22, 0.13), (0.42, 0.50), (0.62, 0.86), (0.38, 0.82), (0.24, 0.92), (0.08, 0.42)]
    R = [q for q in _smooth(half, 5) if q[0] > 0.03]
    return R + [(-a, b) for a, b in R[::-1]]


FORM = {"lips": _lips, "bow": _bow, "heart": _heart, "star": _star, "spark": _spark, "butterfly": _butterfly, "flower": _flower, "bolt": _bolt}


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
    turned = lambda Q: [[(int((x + r * (a * co - b * si)) * SC), int((y + r * (a * si + b * co)) * SC)) for a, b in Q]]
    if kind == "lips":                                                        # where the lips meet
        line = [(-0.92, 0.0), (-0.5, -0.03), (-0.2, -0.10), (0.0, -0.03), (0.2, -0.10), (0.5, -0.03), (0.92, 0.0), (0.5, 0.06), (0.2, 0.03), (0.0, 0.08), (-0.2, 0.03), (-0.5, 0.06)]
        out(turned(line), mix(c, "#3A0010", 0.65))
    if kind == "bow":                                                         # its knot, and the folds beside it
        for s in (-1, 1):
            out(turned([(s * 0.16, -0.03), (s * 0.62, -0.26), (s * 0.60, -0.20)]), mix(c, "#3A0010", 0.45))
            out(turned([(s * 0.16, 0.04), (s * 0.60, 0.02), (s * 0.58, 0.07)]), mix(c, "#3A0010", 0.45))
        knot = [(0.17 * math.cos(TAU * i / 20), 0.19 * math.sin(TAU * i / 20)) for i in range(20)]
        out(turned([(a * 1.18, b * 1.18) for a, b in knot]), mix(c, "#3A0010", 0.45))
        out(turned(knot), mix(c, "#FFFFFF", 0.25))


def _ccw(q):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1])) > 0


grid = lambda W, H: max(W, H) / 150


def ground(doc, rng, page):
    """The page: clouds of colour that run into one another."""
    from . import bling as B, picks
    from .trippy import _over, _path
    W, H = doc.width, doc.height
    C = list(PAGE[page])
    own = picks.get("back")
    if own:
        C = picks.spread(own, 3)
    m = min(W, H)
    s = grid(W, H)
    Y, X = np.mgrid[0:int(H / s) + 4, 0:int(W / s) + 4].astype(F)
    a = np.random.default_rng(rng.getrandbits(32))
    way = rng.choice([1, -1])
    T = 0.5 + 0.46 * ((X / X.max() - 0.5) * way + (Y / Y.max() - 0.5)) + 0.30 * (B._noise(a, *X.shape, 46) - 0.5)
    cols = B._soft(B._steps(C, 40), 1.6, 90)
    if page in RUN and not own:                                           # a hologram that runs like oil on water
        N1, N2 = B._noise(a, *X.shape, 40), B._noise(a, *X.shape, 26)
        q = TAU / max(X.shape)
        T = 0.5 + 0.49 * np.sin(1.6 * q * (X + 0.6 * Y) + 5.0 * N1 + 1.5 * np.sin(2.2 * q * (Y - 0.4 * X) + 5.0 * N2)).astype(F)
        cols = B._soft(B._steps(RUN[page], 40), 1.6, 110)
    doc.background = cols[0]
    for i in range(1, len(cols)):
        q = _path(_over(np.clip(T, 0, 0.999) * len(cols), i), (-1.5 * s, -1.5 * s, s))
        if q is not None:
            doc.add("Wall", Shape(q, evenodd=True, fill=cols[i]))
    dark = page in DARK
    if page in ("chrome", "night", "black"):                                           # a thin grid
        d, c = m / 11, mix(C[1], "#FFFFFF" if dark else "#7A8AA8", 0.16 if dark else 0.34)
        w = 0.0011 * m
        L = [[(i * d - w, 0), (i * d + w, 0), (i * d + w, H), (i * d - w, H)] for i in range(1, int(W / d) + 1)] + [[(0, j * d - w), (W, j * d - w), (W, j * d + w), (0, j * d + w)] for j in range(1, int(H / d) + 1)]
        for q in L:
            doc.add("Wall", Shape(polygon(q), fill=c))
    return T, cols, C


def partner(rng, foil, love=False):
    """Another foil that goes with it."""
    return rng.choice({"holo": ["pink", "silver", "candy"], "candy": ["holo", "red", "silver"] if love else ["holo", "lilac"], "ember": ["candy", "gold", "pink"], "ice": ["silver", "holo", "lilac"], "oil": ["pink", "holo", "silver"], "opal": ["pink", "gold", "candy"],
                       "lilac": ["candy", "pink"] if love else ["holo", "silver"], "pink": ["holo", "red", "silver"] if love else ["holo", "silver"], "silver": ["holo", "ice", "pink"], "gold": ["holo", "opal"], "red": ["candy", "pink", "gold"], "blue": ["ice", "silver"], "lime": ["silver", "holo"], "green": ["gold", "silver", "holo"], "neon": ["silver", "neonpink", "holo"], "neonpink": ["neonsea", "silver", "neon"], "neonsun": ["neonpink", "gold", "neon"], "neonsea": ["neonpink", "silver", "neonlime"], "neonlime": ["neonsea", "silver", "neonpink"]}[foil])


NEWER = 47                                                                    # ... and the neon ones, and prints


def neon(rng, foil, page=None, love=False, much=0.42):
    """Often the foil is neon instead, on a page that goes with it. Designs made before stay as they were."""
    from . import params
    p = params.get()
    if p.word_set < NEWER:
        return foil, page
    q = random.Random(f"neon{rng.getstate()[1][:4]}")
    if q.random() < much and (p.hl_foil or "auto") == "auto":
        foil = q.choice(["neonpink", "neonpink", "neonsun", "neon"] if love else ["neon", "neon", "neon", "neonpink", "neonpink", "neonsun", "neonsun", "neonsea", "neonsea", "neonlime"])
    if page and foil in NEONS and (p.hl_page or "auto") == "auto":
        page = q.choice({"neon": ["black", "black", "night", "pastel", "chrome", "hot"], "neonpink": ["black", "night", "neonsea", "blush", "pastel"], "neonsun": ["night", "black", "neonsea", "butter", "peach"], "neonsea": ["neonsun", "black", "night", "mint", "hot"], "neonlime": ["black", "black", "night", "hot", "neonsun"]}[foil])
    elif page and foil in ("holo", "silver", "opal", "ice", "candy") and (p.hl_page or "auto") == "auto" and q.random() < 0.16:
        page = q.choice(["neon", "neonsun", "neonsea"])
    return foil, page


def news(p, g, foil, page, stick, late):
    """What came later: more foils and pages, big foil shapes behind the word, foil things round it, a heart for the O. Designs made before get none of it by chance."""
    from . import params
    q = random.Random(f"news{g.getstate()[1][:4]}")
    auto = lambda k: (getattr(p, k, "auto") or "auto") == "auto"
    if late and auto("hl_foil") and q.random() < 0.50:
        foil = q.choice(["candy", "candy", "ice", "ice", "oil", "oil", "opal", "ember"])
    if late and auto("hl_page") and p.background == "palette" and q.random() < 0.40:
        page = q.choice(["swirl", "swirl", "black", "black", "hot"])
    if late and foil == "oil" and page in DARK and auto("hl_page") and p.background == "palette":      # (dark on dark)
        page = "swirl"
    foil, page = neon(g, foil, page if p.background == "palette" else None, LOVE.get())[0], neon(g, foil, page, LOVE.get())[1] if p.background == "palette" else page
    if late and auto("hl_stick") and q.random() < 0.45:
        stick = q.choice(["things", "things", "balloons"])
    behind = p.hl_behind if not auto("hl_behind") else q.choice(["heart", "heart", "star", "butterfly"]) if late and q.random() < 0.28 else "none"
    hearty = p.hl_heart == "yes" or auto("hl_heart") and late and q.random() < 0.30
    params.note(hl_foil=foil, hl_page=page, hl_stick=stick, hl_behind=behind, hl_heart="yes" if hearty else "no")
    return foil, page, stick, behind if behind in BEHIND else "none", hearty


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
        if japanese.on():
            q = rng.choice(japanese.CUTE)
            lines = list(q) if params.get().bl_lang == "both" else [q[0]]
    late = p.word_set >= SINCE
    foil, page, stick, behind, hearty = news(p, g, foil, page, stick, late)
    doc = Doc(W, H, PAGE[page][1])
    for n in ("Wall", "Stickers", "Big", "Under", "Letters", "Things"):
        doc.layer(n)
    doc.gems, doc.stars, doc.lit, doc.fronts, doc.foil = [], [], [], [], []
    m = min(W, H)
    T, cols, C = ground(doc, rng, page)
    s = grid(W, H)
    dark = page in DARK
    K = B.Look()
    K.font, K.bend, K.arch, K.lt = B._pick("bl_font", rng.choice(["fredoka"] * 6 + ["montserrat_bold", "shrikhand"])), B._pick("bl_bend", rng.choice(["straight"] * 4 + ["arc", "bulge", "wave"])), 0.45, 0.0
    K.lt = {"fredoka": 0.030, "montserrat_bold": 0.012}.get(K.font, 0.0)
    K.bend = "arc" if K.bend == "bridge" else K.bend
    k = min(1.25, B.size())
    w, h = min(0.92 * W, 0.74 * W * k), min(0.84 * H, 0.64 * H * k)
    if behind != "none":
        w, h = min(w, 0.68 * W, 1.05 * H), min(0.44 * H, 0.36 * H * k)
    if stick in FOILY:                                                        # (room for them)
        w, h = min(w, 0.78 * W), min(h, 0.50 * H if W > 0.8 * H else 0.40 * H)
    box = (W / 2 - w / 2, H / 2 - h / 2, W / 2 + w / 2, H / 2 + h / 2)
    said = lines if len(lines) > 1 else B._wrap(lines[0], w / h)
    G = B._stack(rng, lines[0], K, box, said)
    o_ = []
    if hearty and not B._own(rng) and len(G) == len(said):                    # hearts in place of the letter O
        for i, ((L, h_), line) in enumerate(zip(G, said)):
            line = line.replace(" ", "")
            if len(L) != len(line):
                continue
            for j, c in enumerate(line):
                if c == "O" and len(o_) < 2 and L[j]:
                    a_, b_, c_, d_ = [q / SC for q in bounds(L[j])]
                    from .holoart import _heart as full, _turn
                    r_ = min(0.56 * (d_ - b_), 0.60 * (c_ - a_))
                    L[j] = [[(int(x * SC), int(y * SC)) for x, y in r] for r in _turn(full(), (a_ + c_) / 2, (b_ + d_) / 2, r_)]
                    o_.append((i, j))
    first = [(i, L, h_) for i, (L, h_) in enumerate(G) if L]
    G = [(L, h_) for _i, L, h_ in first]
    swap = {(n, j) for n, (i, _L, _h) in enumerate(first) for k_, j in o_ if k_ == i}
    G = [([off(off(q, -0.030 * h_), 0.050 * h_) for q in L], h_) for L, h_ in G]      # round at every corner
    U = B._join([q for L, _h in G for q in L])
    hh = max(h_ for _L, h_ in G)
    doc.lit.append((U, hh))
    from . import holoart
    other = partner(random.Random(f"{foil}{g.getstate()[1][1]}"), foil, LOVE.get() or page in ("blush", "hot"))
    big = []
    if behind != "none":                                                      # one big thing of foil behind the word
        r = min(0.47 * H, 0.45 * W)
        y = H / 2 + (0.03 if behind in ("heart", "two") else 0.0) * H
        big = holoart.outline(behind, W / 2, y, r, 0.0)
        holoart.under(doc, big, 0.8 * r, C[1], dark, "Stickers", False)
        holoart.draw(doc, g, behind, W / 2, y, r, 0.0, other, foil, "Big", 1.5, 110)
    edge = off(off(U, 0.19 * hh), -0.06 * hh) if not big else off(off(U, 0.11 * hh), -0.045 * hh)                                 # the border of the sticker, of milky film, and its shadow
    low = [[(x + int(0.02 * hh * SC), y + int(0.055 * hh * SC)) for x, y in r] for r in edge]
    mid = C[1]
    for i in range(12):
        t = i / 11
        q = off(low, 0.085 * hh * (1 - t))
        doc.add("Under", Shape(_to_path(q), fill=mix(mid, "#4A2A72" if not dark else "#05020F", 0.03 + 0.17 * t), evenodd=True))
    doc.add("Under", Shape(_to_path(edge), fill=mix(mid, "#FFFFFF", 0.72 if not dark else 0.20), evenodd=True))
    doc.add("Under", Shape(_to_path(_clip(edge, off(edge, -0.010 * hh), SUB)), fill=mix(mid, "#FFFFFF", 0.95 if not dark else 0.55), evenodd=True))
    if big:
        doc.mid = (len(doc.foil), off(edge, 0.02 * hh))
    near = off(U, 0.020 * hh)
    for i in range(5):
        doc.add("Under", Shape(_to_path(off([[(x + int(0.010 * hh * SC), y + int(0.022 * hh * SC)) for x, y in r] for r in near], 0.020 * hh * (1 - i / 4))), fill=mix(mix(mid, "#FFFFFF", 0.62 if not dark else 0.20), "#4A2A72", 0.06 + 0.07 * i), evenodd=True))
    side = 230
    for L, h_ in G:
        for q in L:
            doc.add("Letters", Shape(_to_path(off(q, 0.006 * h_)), fill=mix(FOIL[foil][0], FOIL[foil][1], 0.4), evenodd=True))
    q_ = random.Random(f"print{g.getstate()[1][:4]}")
    how = p.hl_print if (p.hl_print or "auto") != "auto" else q_.choice(["leopard", "leopard", "zebra", "zebra", "stars", "hearts"]) if p.word_set >= NEWER and q_.random() < (0.40 if foil in NEONS else 0.12) else "none"
    how = how if how in PRINT else "none"
    params.note(hl_print=how)
    if how != "none":
        doc.group = len(doc.foil)                                             # (in a video the print moves with its letter)
    for n, (L, h_) in enumerate(G):
        _letters(doc, [q if (n, j) not in swap else [] for j, q in enumerate(L)], h_, foil, g, side)
        for j, q in enumerate(L):
            if (n, j) in swap:
                _letters(doc, [q], 1.25 * h_, other, g, side, res=190)
        if how != "none":
            from .neon90 import ink, spots
            for j, q in enumerate(L):
                if q and (n, j) not in swap:
                    ink(doc, spots(q, q_, 0.20 * h_, how), "Letters", mix(FOIL[foil][0], "#0A0418", 0.45))
    doc.group = None
    if stick != "none":                                                       # stickers where there is room for them
        taken = off(edge, 0.03 * m)
        pool = {"hearts": ["heart"], "stars": ["star", "star", "spark"], "butterflies": ["butterfly"], "flowers": ["flower"], "love": ["heart", "heart", "heart", "lips", "bow", "spark"]}.get(stick, ["heart", "heart", "star", "star", "spark", "butterfly", "flower", "bolt"])
        hues = ["#FF7AB8", "#7AC8FA", "#B48AF8", "#FFA0D0", "#8AE8D8", "#FFD45A"] if stick != "love" else ["#FF5A8A", "#F0284E", "#FF9EC4", "#FF7AB0"]
        at = []
        if stick in FOILY:
            holoart.round_(doc, g, [taken, off(big, 0.02 * m)] if big else [taken], stick, foil, other, m, T, cols, s, dark, LOVE.get() or page in ("blush", "hot"))
        for i in range(2600 if stick not in FOILY else 0):
            r = m * (0.095 if len(at) < 4 else 0.070 if len(at) < 9 else 0.042) * g.uniform(0.8, 1.15)
            x, y = g.uniform(1.35 * r, W - 1.35 * r), g.uniform(1.35 * r, H - 1.35 * r)
            if any(math.hypot(x - a_, y - b_) < 1.32 * (r + c_) for a_, b_, c_ in at):
                continue
            ring = np.array([(x + 1.25 * r * q * math.cos(TAU * j / 10), y + 1.25 * r * q * math.sin(TAU * j / 10)) for j in range(10) for q in (0.5, 1.0)])
            if B._inside(ring, taken).any() or big and B._inside(ring, big).any():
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
    word = "Custom Logo" if B._own(rng) else japanese.english(" ".join(lines).title().replace("'S", "'s"))
    what = WHAT[foil]
    title = f"{word} {what} Balloon Lettering, Inflated 3D Foil Letters{' With Stickers' if stick not in ('none', *FOILY) else {'balloons': ' With Heart Balloons', 'things': ' With Foil Hearts'}.get(stick, ' With Foil Icons') if stick != 'none' else ''}, Y2K Aesthetic Typography"
    inf = B._out("bling_holo", f"{word} {what} Balloon Lettering", title, [f"{word} Y2K Lettering", f"{what} Balloon Letters", "Inflated 3D Typography"], f"{word} in shiny inflated foil letters.",
                 ["y2k", "holographic" if foil in RAIN else "chrome", "balloon", "inflated", "3d", "foil", "lettering", "typography", "stickers", "iridescent", "2000s", "pastel", "glossy", "cute", *[q.lower() for q in word.split() if len(q) > 2]], [FOIL[foil][len(FOIL[foil]) // 2], C[0], C[2]], doc.background)
    return doc, inf


from . import holoart as _ha  # noqa: E402
STYLES = {"bling_holo": "Y2K foil balloon letters with stickers", **_ha.STYLES}
GENERATORS = {"bling_holo": bling_holo, **_ha.GENERATORS}
