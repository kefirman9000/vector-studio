"""Names and words as they were sprayed on T-shirts at the beach and the mall: soft fades from the airbrush, a black drop behind the letters, a glow round them, bubbles, rays, clouds
and stars that flash. What is soft is made of specks, as paint from an airbrush is, so that it lies on any ground and stays flat shapes."""
import math
import random

import numpy as np

from . import airscenes, japanese
from .core import Doc, Path, Shape, mix, polygon
from .geoart import AND, SUB, _clip
from .metalfin import bounds, move, off
from .overprint import SC, _to_path

TAU, F = math.tau, np.float32
LOOKS = {"auto": "Random", "fade": "Two color fade", "rainbow": "Rainbow fade", "chrome": "Sprayed chrome", "pen": "Black script on a glow", "ice": "White tops, deep feet", "neon": "Glowing outline"}
BACKS = {"auto": "Random", "bubbles": "Bubbles", "rays": "Burst of rays", "halo": "Ring of spray", "cloud": "Cloud", "splash": "Two color splash", "beach": "Sunset with palms", "heart": "Big heart", **airscenes.BACKS, "none": "Nothing"}
CLOTHS = {"auto": "Random", "white": "White shirt", "heather": "Heather grey shirt", "black": "Black shirt", "cream": "Cream canvas", "pink": "Pink shirt", "sky": "Light blue shirt"}
COLORS = {"auto": "Random", "candy": "Pink and yellow", "grape": "Pink and purple", "ocean": "Blue and turquoise", "lime": "Lime and teal", "fire": "Yellow, orange, red", "sunset": "Orange, pink, purple", "berry": "Turquoise and magenta", "royal": "Purple and blue", "love": "Red and pink", "holo": "Holographic pastels"}
OPTIONS = (("bling_air", "bling_loveair"), [("ab_look", "Letters", LOOKS), ("ab_back", "Behind them", BACKS), ("ab_cloth", "Sprayed on", CLOTHS), ("ab_color", "Colors", COLORS)])
# top of the letters, middle, foot; the glow round them, a second colour for what is behind
INK = {"candy": ("#FFE81A", "#FF9A2A", "#FF1E9A", "#E0128A", "#FFB3E0"), "grape": ("#FFF0FB", "#FF6AD0", "#8A1AC8", "#1E9AE8", "#B84AE0"), "ocean": ("#E8FBFF", "#35C4F2", "#2446D8", "#0A7AE0", "#5A48E0"), "lime": ("#F8FF6A", "#8AE82A", "#0FA07A", "#0A9A9A", "#B6F23A"),
       "fire": ("#FFF27A", "#FFA21A", "#E8201A", "#E0301A", "#FFC02A"), "sunset": ("#FFD83A", "#FF5A7A", "#8A22C0", "#E0288A", "#FF9A3A"), "berry": ("#9AFBF2", "#22C8D8", "#D41A9A", "#8A1AC8", "#1EC0D0"), "holo": ("#FFF0B8", "#FF8AD0", "#9A6AF0", "#5AB8F4", "#B4F0E0"), "love": ("#FFE6EE", "#FF6A96", "#D40E2E", "#F01E5A", "#FFA4C4"), "royal": ("#F0E6FF", "#8A5AF0", "#2A1EA8", "#5A1EC8", "#28A0F0")}
CLOTH = {"white": "#FBFBF9", "heather": "#DEDFE0", "black": "#121214", "cream": "#F3EBDA", "pink": "#FBD0E0", "sky": "#CFE6F6"}
SAY = [q.strip() for q in """BABY GIRL, 90S BABY, 80S BABY, LIVING LARGE, BEST FRIENDS, BEACH BUM, BEACH BABE, SPRING BREAK, SUMMER LOVE, SUMMER VIBES, GOOD VIBES, STAY FRESH, SO FRESH, FRESH, SUGAR, SPOILED, SPOILED ROTTEN, SWEETHEART, PRINCESS, DADDYS GIRL, MAMAS BOY, BIG SIS, LIL SIS, BIG BRO, LIL BRO, TWINS, SQUAD,
    FOREVER, TRUE LOVE, MY BOO, LOVER BOY, CUTIE PIE, HOT STUFF, SASSY, DIVA, ANGEL, HEARTBREAKER, BIRTHDAY GIRL, BIRTHDAY BOY, BIRTHDAY CREW, SWEET SIXTEEN, CLASS CLOWN, SENIORS, PARTY TIME, GAME ON, PLAYER ONE, BOARDWALK, FUNKY FRESH, TOTALLY RAD, RADICAL, TUBULAR, FLY GIRL, HOMEBOY, HOME GIRL, OLD SCHOOL,
    CRUISIN, SUNDAY CRUISE, ROLL BOUNCE, SKATE NIGHT, SURFS UP, SALT LIFE ISH, SUNSHINE, ROCK ON, PEACE OUT, WHAT EVER, AS IF, NO DOUBT ABOUT IT, WORD UP Y ALL, JUST CHILLIN, CHILL OUT, COOL BEANS, MAUI WOWIE WEEKEND, PANAMA CITY, MYRTLE BEACH, DAYTONA, VENICE BEACH, VACAY MODE""".split(",")]
SAY = [q for q in SAY if q not in ("SALT LIFE ISH", "WORD UP Y ALL", "MAUI WOWIE WEEKEND", "NO DOUBT ABOUT IT", "ROLL BOUNCE")]


class Spray:
    """Paint for one page. Soft things are pictures of how much paint lies where (0 to 1), and come out as specks."""

    def __init__(o, doc, seed, side=900):
        o.doc, o.g = doc, np.random.default_rng(seed)
        o.m = min(doc.width, doc.height)
        o.k = side / max(doc.width, doc.height)
        o.w, o.h = round(doc.width * o.k), round(doc.height * o.k)
        Y, X = np.mgrid[0:o.h, 0:o.w].astype(F)
        o.X, o.Y = (X + 0.5) / o.k, (Y + 0.5) / o.k
        o.n, o.rose, o.edge = 0, None, False                                  # edge: paint may run off the page (since word set 42)

    def cover(o, P):
        """Where the polygons (in clipper's measures) lie."""
        from PIL import Image, ImageDraw
        im = np.zeros((o.h * 2, o.w * 2), bool)
        for r in P:
            one = Image.new("1", (o.w * 2, o.h * 2))
            ImageDraw.Draw(one).polygon([(x / SC * o.k * 2, y / SC * o.k * 2) for x, y in r], fill=1)
            im ^= np.asarray(one)
        return im.reshape(o.h, 2, o.w, 2).mean((1, 3)).astype(F)

    def soft(o, A, r):
        """The same, its edges soft over r (page measures)."""
        from .ugkit import gauss
        return gauss(np.pad(A, 24, mode="edge"), max(0.3, r * o.k))[24:-24, 24:-24]

    def _ring(o, x, y, r, dots):
        a = o.g.uniform(0, TAU, len(x))[:, None] + np.arange(4) * TAU / 4
        return np.stack([x[:, None] + r[:, None] * np.cos(a), y[:, None] + r[:, None] * np.sin(a)], -1)

    def put(o, A, c, layer="Paint", grain=0.0016, within=None, ground=None, full=0.90):
        """Spray the colour c where A says. ground: the plain colour it lies on, if it does: then it is mostly soft steps. within: letters it may not leave."""
        from .trippy import _over, _path
        A = np.clip(A, 0, 1).astype(F)
        back = (0.5 / o.k, 0.5 / o.k, 1 / o.k)
        if within is not None:
            if o.edge:                                                        # where it lies thick, in one piece
                p = _path(_over(np.pad(A * np.clip(within * 1.02, 0, 1), 1), full), (back[0] - back[2], back[1] - back[2], back[2]))
                if p is not None:
                    o.doc.add(layer, Shape(p, evenodd=True, fill=c))
            A = A * (within > 0.995)
        elif ground is not None:
            for i in range(1, 15):
                p = _path(_over(A, i / 15), back)
                if p is not None:
                    o.doc.add(layer, Shape(p, evenodd=True, fill=mix(ground, c, i / 15)))
        else:
            p = _path(_over(A, full), back) if not o.edge else _path(_over(np.pad(A, 1), full), (back[0] - back[2], back[1] - back[2], back[2]))
            if p is not None:
                o.doc.add(layer, Shape(p, evenodd=True, fill=c))
        q = 0.56 * grain * o.m
        D = np.where(A >= full, 0, A) if ground is None else 0.16 * np.sqrt(A) * (1 - A) * (A > 0.02)
        lam = -np.log(1 - np.minimum(D, 0.93)) / (2.5 * q * q) / o.k ** 2
        many = float(lam.sum())
        most = 120000 if o.m > 2000 else 60000
        if many > most:                                                       # coarser where there is a lot of it
            q *= math.sqrt(many / most)
            lam *= most / many
        N = o.g.poisson(lam)
        J, I = np.nonzero(N)
        if not len(J):
            return
        J, I = np.repeat(J, N[J, I]), np.repeat(I, N[J, I])
        x, y = (I + o.g.random(len(I))) / o.k, (J + o.g.random(len(J))) / o.k
        Q = np.round(o._ring(x, y, q * o.g.uniform(0.55, 1.5, len(x)), 5), 1)
        p = Path()
        for r in Q.tolist():
            p.cmds.append(("M", *r[0]))
            p.cmds += [("L", *e) for e in r[1:]]
            p.cmds.append(("Z",))
        o.doc.add(layer, Shape(p, fill=c))

    def solid(o, P, c, layer="Paint"):
        if P:
            o.doc.add(layer, Shape(_to_path(P), fill=c, evenodd=True))

    def blob(o, x, y, r, hard=0.35):
        d = np.hypot(o.X - x, o.Y - y) / r
        return np.clip((1 - d) / (1 - hard), 0, 1) ** 1.5

    def bubble(o, x, y, r, c, shine="#FFFFFF"):
        """One touch of the spray, with a small light on it."""
        o.small((x, y), r, c)
        if r > 0.007 * o.m:
            o.small((x - 0.28 * r, y - 0.30 * r), 0.30 * r, shine, 0.5)

    def small(o, at, r, c, hard=0.62, n=None):
        """A round spot with a soft edge: specks round a disc."""
        disc = [(at[0] + hard * r * math.cos(TAU * i / 22), at[1] + hard * r * math.sin(TAU * i / 22)) for i in range(22)]
        o.doc.add("Paint", Shape(polygon(disc), fill=c))
        q = 0.0009 * o.m
        n = n or int(min(900, 1.9 * r * r * (1.6 - hard * hard) / (q * q)))
        d = r * (hard * 0.92 + np.abs(o.g.normal(0, 0.33, n)) * (1.25 - hard))
        a = o.g.uniform(0, TAU, n)
        Q = o._ring(at[0] + d * np.cos(a), at[1] + d * np.sin(a), q * o.g.uniform(0.5, 1.3, n), 5)
        p = Path()
        for s in np.round(Q, 1).tolist():
            p.cmds.append(("M", *s[0]))
            p.cmds += [("L", *e) for e in s[1:]]
            p.cmds.append(("Z",))
        o.doc.add("Paint", Shape(p, fill=c))

    def flash(o, x, y, r, c, core="#FFFFFF", turn=0.0, arms=8):
        """A star that flashes: thin strokes from a soft spot."""
        o.small((x, y), 0.20 * r, c, 0.4)
        for i in range(arms):
            a = turn + TAU * i / arms
            L = r * (1.0 if i % 2 == 0 else 0.58)
            w = 0.020 * r
            P = [(x + L * math.cos(a), y + L * math.sin(a)), (x + 0.10 * r * math.cos(a) - w * math.sin(a), y + 0.10 * r * math.sin(a) + w * math.cos(a)), (x, y), (x + 0.10 * r * math.cos(a) + w * math.sin(a), y + 0.10 * r * math.sin(a) - w * math.cos(a))]
            o.doc.add("Paint", Shape(polygon(P), fill=c))
        o.small((x, y), 0.085 * r, core, 0.6)


def _cloth(S, kind, g):
    """The weave of a shirt, hardly seen."""
    doc, c = S.doc, CLOTH[kind]
    doc.background = c
    dark = kind == "black"
    n = 5200 if kind == "heather" else 2400
    for col, many in ((mix(c, "#FFFFFF" if dark else "#70747C", 0.06 if kind != "heather" else 0.17), n), (mix(c, "#FFFFFF", 0.10 if dark else 0.6), n // 2)):
        x, y = S.g.uniform(0, doc.width, many), S.g.uniform(0, doc.height, many)
        L, w = S.m * S.g.uniform(0.004, 0.014, many), S.m * 0.0007
        p = Path()
        for a, b, e, t in np.round(np.column_stack([x, y, L, S.m * S.g.normal(0, 0.0008, many)]), 1).tolist():
            p.cmds += [("M", a, b), ("L", a + e, b + t), ("L", a + e, round(b + t + w, 1)), ("L", a, round(b + w, 1)), ("Z",)]
        doc.add("Cloth", Shape(p, fill=col))


def _palm(x, y, h, lean, g):
    """A palm in one piece: [rings], from its foot up."""
    P, n = [], 12
    at = lambda t: (x + lean * h * t * t, y - h * t)
    side = [[], []]
    for i in range(n + 1):
        t = i / n
        a, b = at(t)
        w = h * (0.030 * (1 - t) + 0.014) * (1 + 0.10 * (i % 2))
        side[0].append((a - w, b))
        side[1].append((a + w, b))
    P.append(side[0] + side[1][::-1])
    cx, cy = at(1.0)
    for k in range(9):
        a = -math.pi * 1.12 + math.pi * 1.24 * k / 8 + g.uniform(-0.06, 0.06)
        L = h * g.uniform(0.40, 0.52)
        mid = []
        for i in range(11):
            t = i / 10
            mid.append((cx + L * t * math.cos(a), cy + L * t * math.sin(a) + 0.50 * L * t * t))
        up, dn = [], []
        for i, (a_, b_) in enumerate(mid):
            t = i / 10
            w = L * 0.115 * math.sin(math.pi * min(1, t * 0.92 + 0.08)) ** 0.8
            jag = w * (1.0 if i % 2 else 0.45)
            up.append((a_, b_ - 0.35 * w))
            dn.append((a_ - 0.10 * L * (i % 2) * math.cos(a), b_ + jag * 1.9))
        P.append(up + dn[::-1])
    return P


def _behind(S, kind, C, ground, box, g, glow):
    """What was sprayed before the letters. box: where they are."""
    if kind in airscenes.DRAW:
        S.edge = True
        return airscenes.DRAW[kind](S, C, ground, box, g, glow)
    doc, m = S.doc, S.m
    W, H = doc.width, doc.height
    x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    X, Y = (S.X - cx), (S.Y - cy)
    c1, c2 = C[4], glow
    if kind == "halo":
        d = np.hypot(X / (rx * 1.02), Y / (ry * 1.32 + 0.05 * m))
        S.put(0.92 * np.exp(-((d - 1.0) / 0.20) ** 2), c1, "Behind", ground=ground)
        S.put(0.55 * np.exp(-((d - 0.74) / 0.16) ** 2), mix(c2, ground, 0.35), "Behind", 0.0022)
        for i in range(g.choice([4, 5, 6])):
            a = g.uniform(0, TAU)
            x, y = cx + rx * 1.02 * math.cos(a), cy + (ry * 1.32 + 0.05 * m) * math.sin(a)
            S.flash(min(max(x, 0.06 * m), W - 0.06 * m), min(max(y, 0.06 * m), H - 0.06 * m), m * g.uniform(0.06, 0.12), mix(c1, "#300050", 0.25), c1, g.uniform(0, 1))
    elif kind == "rays":
        d = np.hypot(X / (rx * 0.66), Y / (ry * 1.25 + 0.03 * m))
        S.put(0.95 * np.clip(1.30 - d, 0, 1) ** 0.8 * (1 - 0.45 * np.clip(1 - d * 1.5, 0, 1)), c2, "Behind", ground=ground)
        S.put(0.80 * np.exp(-((d - 0.98) / 0.13) ** 2), mix(C[2], c2, 0.3), "Behind", 0.0020)
        a = np.arctan2(Y, X * 0.9)
        n = g.choice([14, 16, 18])
        k = (a / TAU * n + 0.2) % 1.0
        odd = (np.floor(a / TAU * n + 0.2) % 2)
        wide = np.hypot(X, Y) * TAU / n
        beam = np.exp(-(((k - 0.5) * wide) / (0.013 * m + 0.014 * np.hypot(X, Y))) ** 2) * np.clip((d - 0.9) * 3, 0, 1) * np.clip((2.5 - 0.9 * odd - d) * 0.9, 0, 1)
        S.put(0.90 * beam, c2, "Behind", 0.0020)
    elif kind == "cloud":
        A = np.zeros_like(S.X)
        n = g.choice([15, 17, 19])
        for i in range(n):
            a = TAU * i / n + g.uniform(-0.08, 0.08)
            r = 0.155 * m * g.uniform(0.8, 1.25)
            x, y = cx + rx * 1.02 * math.cos(a), cy + ry * 1.18 * math.sin(a)
            d = np.hypot(S.X - x, S.Y - y) / r
            far = np.hypot((S.X - cx) / rx, (S.Y - cy) / ry)
            A = np.where(d < 1, np.clip(0.16 + 0.80 * np.clip(d, 0, 1) ** 4.5 * np.clip(far * 1.25 - 0.45, 0.15, 1), 0, 1), A)
        inside = np.hypot(X / (rx * 1.02), Y / (ry * 1.18)) < 1
        A = np.where(inside & (np.hypot(X / (rx * 0.90), Y / (ry * 1.0)) < 1), 0.16, A)
        S.put(S.soft(A, 0.004 * m), c1, "Behind", ground=ground)
    elif kind == "splash":
        for i in range(g.choice([7, 9])):
            a = TAU * i / 8 + g.uniform(-0.3, 0.3)
            S.put(0.78 * S.blob(cx + rx * 0.72 * math.cos(a), cy + ry * 0.95 * math.sin(a), 0.30 * m * g.uniform(0.7, 1.15), 0.15), c1 if i % 2 else c2, "Behind", 0.0024)
    elif kind == "beach":
        r = min(0.36 * m * 1.25, ry * 1.5)
        sy = cy - 0.10 * ry
        d = np.hypot(X, S.Y - sy) / (r * 1.25)
        on = np.clip((1 - d) * 26, 0, 1)
        t = np.clip((S.Y - sy + r * 1.25) / (2.5 * r), 0, 1)
        S.put(np.clip(1.25 - d, 0, 1) ** 2 * 0.75 * (1 - on), "#FF6A5A", "Behind", ground=ground)
        disc = [[(int((cx + r * 1.25 * math.cos(TAU * i / 120)) * SC), int((sy + r * 1.25 * math.sin(TAU * i / 120)) * SC)) for i in range(120)]]
        _bands(S, disc, [(0.0, "#FFE45A"), (0.35, "#FFA23A"), (0.62, "#F0407A"), (1.0, "#6A1EB0")], sy - r * 1.25, sy + r * 1.25, 60, "Behind")
        for side in (-1, 1):
            P = _palm(cx + side * r * 0.98, sy + r * 1.22, r * 2.15, 0.12 * side, g)
            for q in P:
                doc.add("Behind", Shape(polygon(q), fill="#16101E" if ground != CLOTH["black"] else "#2C1250"))
    elif kind == "heart":
        s = 0.43 * min(H, W)
        u, v = (S.X - W / 2) / s / 1.12, (S.Y - H / 2) / s - 0.10
        d = np.hypot(u, -v * 1.15 - 0.62 * np.sqrt(np.abs(u) + 1e-4)) - 0.92     # 0 on its line
        S.put(np.clip(0.95 * np.exp(-((d + 0.05) / 0.085) ** 2) + 0.30 * np.clip(-d * 8, 0, 1) + 0.30 * np.exp(-np.clip(d, 0, 9) / 0.10) * (d > 0), 0, 1), c1, "Behind", ground=ground)
    # a few bubbles go with everything, and with nothing else there are many
    ink = {"bubbles": C[2], "rays": "#101014" if ground != CLOTH["black"] else "#FFFFFF"}.get(kind, mix(c1, "#200030", 0.2) if ground != CLOTH["black"] else c1)
    many = {"bubbles": 9, "none": 0, "beach": 0}.get(kind, 4)
    for i in range(many):
        a = TAU * i / max(1, many) + g.uniform(-0.3, 0.3)
        ex, ey = min(rx * 1.06, W / 2 - 0.05 * m), min(ry * 1.34 + 0.02 * m, H / 2 - 0.05 * m)
        x, y = cx + ex * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)), cy + ey * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a))
        r = m * g.uniform(0.013, 0.022)
        b = g.uniform(0, TAU)
        for _ in range(g.choice([4, 5, 6, 7])):
            S.bubble(x, y, r, ink, mix(ink, "#FFFFFF", 0.65))
            b += g.uniform(-0.9, 0.9)
            x, y = x + 2.5 * r * math.cos(b), y + 2.5 * r * math.sin(b)
            r = max(0.0035 * m, r * g.uniform(0.66, 0.95))


def _bands(S, g_, stops, y0, y1, n=44, layer="Letters"):
    """A fade down a letter, in fine steps that lie over one another."""
    a, b, c, d = [q / SC for q in bounds(g_)]
    h = (y1 - y0) / n
    for i in range(n):
        y = y0 + i * h
        if y > d or i < n - 1 and y + h < b:
            continue
        t = (i + 0.5) / n
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t <= t1:
                break
        col = mix(c0, c1, max(0.0, min(1.0, (t - t0) / max(1e-6, t1 - t0))))
        top = y if i else min(b, y0) - 1
        P = _clip(g_, [[(int((a - 2) * SC), int(top * SC)), (int((c + 2) * SC), int(top * SC)), (int((c + 2) * SC), int((d + 2) * SC)), (int((a - 2) * SC), int((d + 2) * SC))]], AND)
        if P:
            S.doc.add(layer, Shape(_to_path(P), fill=col, evenodd=True))


def _letters(S, G, look, C, ground, g, glow):
    from .bling import _join
    dark = ground == CLOTH["black"]
    U = _join([q for L, _h in G for q in L])
    h = max(h for _l, h in G)
    M = S.cover(U)
    if look == "pen":
        S.put(S.soft(S.cover(off(U, 0.135 * h)), 0.045 * h) * 1.15, glow, "Behind", 0.0018)
        ring = _clip(off(U, 0.235 * h), off(U, 0.215 * h), SUB)
        S.put(S.soft(S.cover(off(U, 0.215 * h)), 0.006 * h) * 1.0 - S.soft(S.cover(off(U, 0.165 * h)), 0.030 * h), mix("#FFFFFF", glow, 0.12), "Behind", 0.0015)
        S.put(S.soft(S.cover(ring), 0.014 * h) * 1.7, C[2], "Behind", 0.0015)
        ink = "#0B0A0E" if not dark else "#FFFFFF"
        S.put(S.soft(M, 0.010 * h) * 1.1, ink, "Letters", 0.0011)
        S.solid(U, ink, "Letters")
        L = off(U, -0.026 * h)
        line = _clip(L, move(L, 0.018 * h, 0.022 * h), SUB)                   # a wet line of light along the upper edge
        S.solid([r for r in line if abs(_area(r)) > (0.02 * h) ** 2], mix(ink, "#FFFFFF" if not dark else "#8A90A0", 0.30), "Shine")
        n = 0
        for r in sorted(L, key=lambda q: -abs(_area(q))):
            for i in range(3):
                x, y = r[int(len(r) * (0.15 + 0.31 * i)) % len(r)]
                if n < 46 and g.random() < 0.8:
                    n += 1
                    q = 0.011 * h * g.uniform(0.6, 1.2)
                    S.doc.add("Shine", Shape(polygon([(x / SC + q * math.cos(TAU * j / 10), y / SC + q * math.sin(TAU * j / 10)) for j in range(10)]), fill="#FFFFFF"))
        return U, h
    # the glow: a pale line next to the letters, the colour farther out
    d = 0.072 * h
    drop = _join([move(U, -d * i / 7, d * i / 7) for i in range(8)])
    body = off(_join([drop, U]), 0.016 * h)
    big = S.soft(S.cover(off(body, 0.085 * h)), 0.030 * h)
    S.put(np.clip(big * 1.25, 0, 1), glow, "Glow", 0.0017)
    if look != "neon":
        S.put(np.clip(S.soft(S.cover(off(body, 0.034 * h)), 0.016 * h) * 1.2, 0, 1), "#FFFFFF" if not dark else mix(glow, "#FFFFFF", 0.75), "Glow", 0.0014)
    S.solid(body, "#0B0A0E", "Drop")
    shade = {"fade": mix(C[2], "#2A0030", 0.35), "rainbow": "#FFFFFF", "chrome": C[2], "ice": C[2], "neon": C[1]}[look]
    for letters, hh in G:
        a, y0, b, y1 = [q / SC for q in bounds([r for q in letters for r in q])]
        if look == "fade":
            stops = [(0.0, C[0]), (0.26, C[0]), (0.50, C[1]), (0.72, C[2]), (1.0, C[2])]
        elif look == "ice":
            stops = [(0.0, "#FFFFFF"), (0.16, C[0]), (0.44, C[1]), (0.78, C[2]), (1.0, mix(C[2], "#000000", 0.15))]
        elif look == "rainbow":
            stops = [(0.0, "#FF5AAE"), (0.20, "#FF5AAE"), (0.36, "#FFB03A"), (0.50, "#FFF04A"), (0.64, "#7AE85A"), (0.80, "#2AB8F0"), (1.0, "#4A5AE8")]
        elif look == "neon":
            stops = [(0.0, "#16121E"), (1.0, "#16121E")]
        else:                                                                 # a sky, a hard horizon, and the ground in it
            stops = [(0.0, mix(C[2], "#FFFFFF", 0.10)), (0.14, C[2]), (0.36, C[1]), (0.585, "#FFFFFF"), (0.60, "#1A0E0C"), (0.68, "#5A2E20"), (0.84, "#D89A78"), (0.95, "#FFF6EA"), (1.0, "#FFFFFF")]
        for q in letters:
            if q:
                _bands(S, q, stops, y0, y1, 46 if look != "neon" else 1)
    edge = 1 - S.soft(M, 0.030 * h)
    if look != "neon":                                                        # darker to the lower right, where the spray went round the edge
        low = np.clip(S.soft(M, 0.022 * h) - np.roll(np.roll(S.soft(M, 0.022 * h), -max(1, int(0.030 * h * S.k)), 0), -max(1, int(0.030 * h * S.k)), 1), 0, 1)
        S.put(np.clip(low * (1.5 if look != "chrome" else 0.7), 0, 0.80), shade if look != "rainbow" else "#8A2AC0", "Letters", 0.0012, within=M)
        up = np.clip(S.soft(M, 0.030 * h) - np.roll(np.roll(S.soft(M, 0.030 * h), max(1, int(0.036 * h * S.k)), 0), max(1, int(0.036 * h * S.k)), 1), 0, 1)
        S.put(np.clip(up * 1.5, 0, 0.88), "#FFFFFF", "Letters", 0.0012, within=M)
    else:
        S.put(np.clip(edge * 2.0 - 0.15, 0, 0.90), C[1], "Letters", 0.0012, within=M)
    rim = _clip(off(U, 0.016 * h), off(U, -0.004 * h), SUB)
    S.solid(rim, "#0B0A0E" if look != "neon" else mix(C[1], "#FFFFFF", 0.35), "Letters")
    L = off(U, -0.046 * h)                                                    # the white strokes put on last, by hand
    line = _clip(L, off(move(L, 0.016 * h, 0.019 * h), 0.004 * h), SUB)
    line = [r for r in line if abs(_area(r)) > (0.030 * h) ** 2]
    S.solid(line, "#FFFFFF", "Shine")
    for r in sorted(line, key=lambda q: -abs(_area(q)))[:26]:
        x, y = max(r, key=lambda p: p[0] - p[1])
        q = 0.013 * h
        S.doc.add("Shine", Shape(polygon([(x / SC + 1.9 * q + q * math.cos(TAU * j / 12), y / SC + 0.3 * q + q * math.sin(TAU * j / 12)) for j in range(12)]), fill="#FFFFFF"))
    return U, h


def _area(r):
    import pyclipper as pc
    return pc.Area(r) / SC / SC


def bling_air(rng, W, H, pal=None):
    from . import film
    return film.made(rng, W, H, _make, film.sprayed) or _make(rng, W, H)


def _make(rng, W, H):
    from . import bling as B, params
    p = params.get()
    g = random.Random(rng.getrandbits(40))
    look = B._pick("ab_look", rng.choice(["fade"] * 4 + ["ice"] * 3 + ["chrome"] * 3 + ["rainbow", "rainbow", "pen", "pen", "pen", "neon"]))
    look = look if look in LOOKS and look != "auto" else "fade"
    back = B._pick("ab_back", rng.choice(["bubbles"] * 4 + ["rays"] * 3 + ["halo"] * 4 + ["cloud", "cloud", "splash", "splash", "beach", "heart"]))
    new = p.word_set >= airscenes.SINCE
    if new and p.ab_back == "auto" and rng.random() < 0.52:
        back = rng.choice(["lowrider"] * 3 + ["flames"] * 2 + ["roses"] * 3 + ["wings"] * 2 + ["space"] * 2 + ["shapes"] * 2 + ["shore"] * 2)
        params.note(ab_back=back)
    back = back if back in BACKS and back != "auto" else "halo"
    if back == "beach" and p.ab_look == "auto" and look == "pen":
        look = "fade"
    cloth = {"white": "white", "light": "white", "dark": "black"}.get(p.background) or rng.choice(["white"] * 6 + ["heather"] * 4 + ["black"] * 3 + ["cream", "pink", "sky"])
    if new and back in airscenes.DRAW and p.background not in ("white", "light", "dark"):
        cloth = rng.choice({"flames": ["black"] * 3 + ["white"], "space": ["black"] * 3 + ["white", "heather"], "wings": ["sky", "sky", "white", "pink", "black"], "shapes": ["white", "white", "heather", "pink"], "lowrider": ["white", "white", "heather", "cream", "sky"]}.get(back, ["white", "white", "heather", "cream"]))
    if p.word_set >= 48 and p.background not in ("white", "light", "dark") and cloth in ("white", "heather"):      # (seldom a white shirt: the others show the paint better)
        cloth = rng.choice([cloth] + ["black"] * (6 if look not in ("pen", "ice") else 0) + ["pink", "pink", "sky", "sky", "cream"])
    if p.word_set >= 48 and p.background not in ("white", "light", "dark") and cloth == "black" and look in ("pen", "ice"):      # (letters one sees through are lost on it)
        cloth = rng.choice(["sky", "pink", "cream"])
    cloth = B._pick("ab_cloth", "black" if look == "neon" and rng.random() < 0.8 else cloth)
    cloth = cloth if cloth in CLOTH else "white"
    color = B._pick("ab_color", rng.choice([q for q in INK if q not in ("love", "holo")]))
    from . import picks
    C = list(INK.get(color, INK["candy"]))
    own = picks.get("liquid") or picks.get("back")
    if own:
        q = picks.spread(own, 3)
        C = [*q, mix(q[1], q[2], 0.5), q[1]]
    lines, typed = B._lines(rng, 3)
    if not typed:
        lines = lines if japanese.has(lines[0]) else [rng.choice(airscenes.SAY.get(back, SAY))] if back in airscenes.DRAW or rng.random() < 0.75 else lines
    fonts_ = {"pen": ["kaushan", "kaushan", "pacifico", "lobster"]}.get(look, ["lobster", "lobster", "shrikhand", "shrikhand", "pacifico", "kaushan"])
    L = B.Look()
    if new and look != "pen":
        fonts_ = [*fonts_, "fredoka"]
    L.font = B._pick("bl_font", rng.choice(fonts_))
    L.bend, L.arch, L.lt = B._pick("bl_bend", rng.choice(["rise", "straight", "straight", "arc", "wave"])), 0.55, {"kaushan": 0.014, "pacifico": 0.006}.get(L.font, 0.0)
    L.bend = L.bend if L.bend != "bridge" else "arc"
    title = [" ".join(w[:1] + w[1:].lower() for w in q.split()) for q in lines]
    doc = Doc(W, H, CLOTH[cloth])
    for n in ("Cloth", "Behind", "Glow", "Drop", "Letters", "Shine", "Paint"):
        doc.layer(n)
    doc.gems, doc.stars, doc.lit, doc.fronts = [], [], [], []
    S = Spray(doc, rng.getrandbits(32))
    _cloth(S, cloth, g)
    k = min(1.25, B.size())
    w, h = min(0.92 * W, 0.78 * W * k), min(0.80 * H, 0.60 * H * k)
    box = (W / 2 - w / 2, H / 2 - h / 2, W / 2 + w / 2, H / 2 + h / 2)
    if back in airscenes.DRAW:
        box = airscenes.room(back, W, H, k)
        w, h = box[2] - box[0], box[3] - box[1]
    said = title if len(title) > 1 else B._wrap(title[0], w / h)
    G = B._stack(rng, title[0], L, box, said)
    tilt = math.radians(rng.choice([-7, -6, -5, -4, 0])) if not B._own(rng) else 0
    c, s = math.cos(tilt), math.sin(tilt)
    T = lambda q: [[(int(W / 2 * SC + (x - W / 2 * SC) * c - (y - H / 2 * SC) * s), int(H / 2 * SC + (x - W / 2 * SC) * s + (y - H / 2 * SC) * c)) for x, y in r] for r in q]
    G = [([T(q) for q in L_], h_) for L_, h_ in G if L_]
    all_ = [r for L_, _h in G for q in L_ for r in q]
    at = [q / SC for q in bounds(all_)]
    ground = CLOTH[cloth]
    glow = C[3]
    _behind(S, back, C, ground, at, g, glow)
    U, hh = _letters(S, G, look, C, ground, g, glow)
    doc.lit.append((U, hh))
    edge = [q for q in U if _area(q) > 0]
    for i in range(g.choice([2, 2, 3])):                                      # it flashes where the light catches the letters
        r = g.choice(edge)
        x, y = min(r, key=lambda q: q[1] + g.uniform(0, 0.5) * hh * SC) if i else min(r, key=lambda q: q[0] + q[1])
        S.flash(x / SC + 0.03 * hh, y / SC + 0.04 * hh, hh * g.uniform(0.16, 0.26), "#FFFFFF", "#FFFFFF", g.uniform(0, 0.4))
    doc.layers.append(doc.layers.pop([n for n, _q in doc.layers].index("Paint")))
    for n in [n for n, q in doc.layers if not q]:
        doc.layers = [e for e in doc.layers if e[0] != n]
    B._reach(doc, W, H)
    B.thin.drawing(doc)
    word = "Custom Logo" if B._own(rng) else japanese.english(" ".join(title))
    what = {"fade": "Color Fade", "rainbow": "Rainbow Fade", "chrome": "Sprayed Chrome", "pen": "Black Script", "ice": "Soft Fade", "neon": "Neon Glow"}[look]
    behind = {"bubbles": "With Bubbles", "rays": "Over a Burst of Rays", "halo": "in a Ring of Spray", "cloud": "on a Cloud", "splash": "Over a Color Splash", "beach": "Before a Sunset With Palms", "heart": "on a Big Heart", **airscenes.NAMES, "none": "on a Shirt"}[back]
    title_ = f"{word} Airbrush Lettering, {what} {behind}, 90s Airbrushed T Shirt Style, Retro Boardwalk Script Typography"
    inf = B._out("bling_air", f"{word} Airbrush Lettering", title_, [f"{word} Airbrush Art", "90s Airbrush T Shirt", "Airbrushed Name Design"], f"{word} sprayed as on a T-shirt from the boardwalk.",
                 ["airbrush", "90s", "t shirt design", "lettering", "typography", "retro", "graffiti", "spray paint", "y2k", "street style", "script", "glow", {"beach": "beach", "heart": "love", **airscenes.TAGS}.get(back, "boardwalk"), *[q.lower() for q in word.split() if len(q) > 2]], [C[0], C[1], C[2]], doc.background)
    return doc, inf


STYLES = {"bling_air": "Airbrushed T-shirt lettering"}
GENERATORS = {"bling_air": bling_air}
