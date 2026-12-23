"""More metal logos, each with letters of its own build:
  metal_black  - blackletter written with a broad pen, with swashes
  metal_bones  - letters laid out of bones
  metal_steel  - flared letters carved in steel, with long blades
  metal_gore   - great outer letters with long sweeping horns, usually with blood"""
import math
import random

import pyclipper as pc

from . import params
from .core import Doc, mix
from .geoart import AND, SUB, _clip, _out, _page, _rot
from .geoart12 import Kit
from .geoart14 import TAU, pen, smooth
from .geoart17 import ALL
from .geoart19 import _union
from .metalfin import WORDS, bounds, colours, dial, fit, ink, move, off, runs, silhouette, split, sway
from .overprint import SC

TAGS = ["metal", "death metal", "black metal", "heavy metal", "band name", "gothic", "tattoo", "dark", "merch", "lettering", "typography"]
_pos = lambda P: [r if pc.Orientation(r) else r[::-1] for r in P]


def _start(rng, W, H, pal):
    c = colours(rng, pal)
    doc = Doc(W, H, c[0])
    doc.layer("Logo")
    k = Kit(doc, "Logo", "#000000")
    k.frame(W / 2, H / 2, min(W, H) * 0.3, None)
    return doc, k, c, _page(W, H)


def _say(rng, chars, join=8):
    return split(params.get().word, chars, join) or split(rng.choice(WORDS), chars, join)


def _simple(P, tol):
    """The corners that matter of a polyline (Douglas-Peucker)."""
    if len(P) < 3:
        return list(P)
    (ax, ay), (bx, by) = P[0], P[-1]
    d = math.hypot(bx - ax, by - ay)
    far, at = -1, 0
    for i, (x, y) in enumerate(P[1:-1], 1):
        q = abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / d if d > 1e-6 else math.hypot(x - ax, y - ay)
        if q > far:
            far, at = q, i
    if far < tol:
        return [P[0], P[-1]]
    return _simple(P[:at + 1], tol)[:-1] + _simple(P[at:], tol)


def _rows(rng, lines, adv, prof=None, gap=1.2, even=1.6, lean=0.0):
    """Where every letter goes: [{c, f, u, h, first, last, x, w, line, i, n}] with letters one unit high."""
    wide = lambda c: max(0.3, max(a for s in ALL[c] for a, _ in s))
    W = [sum(wide(c) + adv for c in q) - adv for q in lines]
    big = max(W)
    out = []
    for j, q in enumerate(lines):
        s = min(even, big / W[j])
        x = -W[j] * s / 2
        for i, c in enumerate(q):
            w = wide(c) * s
            u = (x + w / 2) / (W[j] * s / 2)
            pu, pd = prof(u, j == 0, j == len(lines) - 1) if prof else (0, 0)
            top, h = (j - (len(lines) - 1) / 2) * gap - 0.5 - pu, 1 + pu + pd
            gw = max(a for z in ALL[c] for a, _ in z)
            out.append(dict(c=c, u=u, h=h, x=x, w=w, line=j, i=i, n=len(q), top=top, first=j == 0, last=j == len(lines) - 1,
                            f=(lambda a, b, x=x, w=w, top=top, h=h, gw=gw, s=s: (x + (a * s if gw > 0.15 else w / 2) + lean * (0.5 - b), top + b * h))))
            x += w + adv * s
    return out


# ---------------------------------------------------------------- blackletter
GOTH = {
    "A": [[(.02, .2), (.2, .04), (.42, .14), (.42, .88), (.54, .97)], [(.42, .45), (.14, .55), (.05, .72), (.16, .95), (.42, .8)]],
    "B": [[(.1, -.5), (.1, .88), (.26, .98), (.46, .82), (.46, .2), (.32, .06), (.1, .2)]], "C": [[(.5, .16), (.34, .04), (.1, .18), (.1, .84), (.28, .98), (.5, .86)]],
    "D": [[(.1, -.46), (.5, .14), (.5, .84), (.3, .98), (.1, .84), (.1, .2), (.3, .06), (.48, .16)]], "E": [[(.1, .54), (.5, .34), (.48, .16), (.32, .04), (.1, .2), (.1, .84), (.28, .98), (.5, .84)]],
    "F": [[(.5, -.42), (.32, -.52), (.16, -.36), (.16, .9), (.1, 1.1)], [(-.02, .08), (.42, .08)]], "G": [[(.5, .1), (.3, .04), (.1, .18), (.1, .7), (.28, .84), (.48, .7)], [(.48, .08), (.48, 1.16), (.3, 1.36), (.04, 1.24)]],
    "H": [[(.1, -.5), (.1, .86), (.2, .96)], [(.1, .22), (.32, .05), (.48, .2), (.48, .9), (.36, 1.18)]], "I": [[(.02, .08), (.12, .16), (.12, .86), (.24, .96)], [(.07, -.26), (.17, -.2)]],
    "J": [[(.04, .08), (.16, .16), (.16, 1.14), (.0, 1.3)], [(.1, -.26), (.2, -.2)]], "K": [[(.1, -.5), (.1, .88), (.2, .96)], [(.12, .4), (.4, .06), (.5, .16), (.24, .42), (.46, .86), (.58, .96)]],
    "L": [[(.12, -.5), (.12, .86), (.26, .97)]], "M": [[(0, .08), (.1, .16), (.1, .86), (.2, .96)], [(.1, .2), (.3, .05), (.44, .18), (.44, .86), (.54, .96)], [(.44, .2), (.64, .05), (.78, .18), (.78, .86), (.9, .96)]],
    "N": [[(0, .08), (.1, .16), (.1, .86), (.2, .96)], [(.1, .2), (.3, .05), (.46, .18), (.46, .86), (.58, .96)]], "O": [[(.3, .04), (.1, .18), (.1, .84), (.3, .98), (.5, .82), (.5, .18), (.3, .04)]],
    "P": [[(0, .06), (.1, .16), (.1, 1.3)], [(.1, .2), (.3, .05), (.48, .2), (.48, .82), (.3, .97), (.1, .84)]], "Q": [[(.48, .06), (.48, 1.3)], [(.48, .16), (.28, .04), (.1, .18), (.1, .84), (.28, .97), (.48, .82)]],
    "R": [[(0, .08), (.1, .16), (.1, .86), (.2, .96)], [(.1, .22), (.3, .05), (.44, .16)]], "S": [[(.46, .16), (.3, .03), (.1, .16), (.12, .38), (.44, .6), (.46, .84), (.28, .98), (.06, .86)]],
    "T": [[(.16, -.24), (.16, .86), (.3, .97), (.44, .88)], [(0, .08), (.4, .08)]], "U": [[(0, .08), (.1, .16), (.1, .84), (.26, .97), (.46, .82)], [(.46, .06), (.46, .86), (.58, .96)]],
    "V": [[(0, .04), (.1, .14), (.1, .8), (.28, .98), (.46, .8), (.46, .2), (.34, .0)]], "W": [[(0, .04), (.1, .14), (.1, .8), (.26, .96), (.42, .8)], [(.42, .08), (.42, .8), (.58, .96), (.76, .8), (.76, .2), (.64, 0)]],
    "X": [[(.02, .1), (.14, .06), (.4, .92), (.54, .96)], [(.5, .06), (.28, .5), (.06, .96)], [(.1, .5), (.46, .5)]], "Y": [[(0, .06), (.1, .16), (.1, .8), (.26, .94), (.46, .8)], [(.46, .06), (.46, 1.1), (.26, 1.34), (.04, 1.22)]],
    "Z": [[(.04, .14), (.16, .04), (.48, .1), (.08, .9), (.36, .9), (.5, .98)], [(.1, .5), (.42, .5)]],
}
#        ground, colours from top to bottom
DARK = [("#070709", ["#FFFFFF", "#FFFFFF"]), ("#0B0708", ["#F2E6D0", "#C7A676"]), ("#0A0A0E", ["#F8F8FC", "#8A93A6", "#DDE3EE"]), ("#F3ECDD", ["#15110F", "#15110F"]), ("#8E1220", ["#F6E9D2", "#F6E9D2"]), ("#0A0608", ["#FFB199", "#D8202A", "#5E0A14"]), ("#111A2E", ["#F6D38A", "#C88A2E", "#6A4212"]),
        ("#1A1026", ["#E8D4FF", "#A66AF0"]), ("#0B1410", ["#D8F8B0", "#5FB03A"]), ("#E8B93A", ["#1A120A", "#1A120A"]), ("#D8D8D2", ["#23202A", "#6A1220"])]


def _nib(k, pts, w, ang=-0.66):
    """A broad pen drawn along the points: thick down, thin along the slant."""
    c, s = math.cos(ang) * w / 2, math.sin(ang) * w / 2
    t = 0.13
    N = [(-c - s * t, -s + c * t), (c - s * t, s + c * t), (c + s * t, s - c * t), (-c + s * t, -s - c * t)]
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):                              # each straight run is the hull of the pen at both ends
        Q = sorted(set([(ax + p, ay + q) for p, q in N] + [(bx + p, by + q) for p, q in N]))
        lo, up = [], []
        for S, seq in ((lo, Q), (up, Q[::-1])):
            for p in seq:
                while len(S) > 1 and (S[-1][0] - S[-2][0]) * (p[1] - S[-2][1]) - (S[-1][1] - S[-2][1]) * (p[0] - S[-2][0]) <= 0:
                    S.pop()
                S.append(p)
        out += k.poly(lo[:-1] + up[:-1])
    return _pos(out)


def metal_black(rng, W, H, pal=None):
    doc, k, (bg, tone), page = _start(rng, W, H, DARK)
    v, ch = rng.uniform, rng.choice
    lines = _say(rng, GOTH)
    word = " ".join(lines)
    nib = v(0.17, 0.215) * dial("weight") ** 0.7
    inkr = random.Random(rng.random())
    adv = nib * 0.62 + 0.03
    R, spots = [], []
    swash = ch([0, 1, 1, 2])
    swash = 0 if dial("wings") < 0.4 else 2 if dial("wings") > 1.6 else swash
    hair = lambda pts, w=0.016: R.extend(pen(k, smooth(pts, False, 14), w))
    W_ = []
    for q in lines:
        W_.append(sum((max(a for s in GOTH[c] for a, _ in s) + adv) * (1.45 if i == 0 else 1) for i, c in enumerate(q)))
    big = max(W_)
    for j, q in enumerate(lines):
        s = min(1.35, big / W_[j])
        x, y = -W_[j] * s / 2, (j - (len(lines) - 1) / 2) * 2.15
        for i, c in enumerate(q):
            g = 1.45 if i == 0 else 1.0
            z = s * g
            w = max(a for t in GOTH[c] for a, _ in t)
            y0 = y + s * (1 - g)                                              # all on one line of writing
            _sx, sy, st, _sh = sway(i + 7 * j, dial("wild"))
            f = lambda a, b: (x + a * z + st * (0.5 - b) * z, y0 + (b + sy) * z * 1.05)
            for t in GOTH[c]:
                R += _nib(k, [f(*p) for p in t], nib * z)
            if i == 0:                                                        # the initial: a bow before it and strokes through it
                R += _nib(k, smooth([f(-0.02, 1.02), f(-0.3, 0.72), f(-0.34, 0.2), f(-0.12, -0.22), f(0.3, -0.34), f(0.72, -0.24)], False, 8), nib * z * 0.62)
                for o in (0.2, 0.3):
                    hair([f(o, -0.18), f(o, 0.5), f(o - 0.02, 0.92)], 0.017)
                R += _nib(k, [f(-0.5, 0.42), f(-0.3, 0.5), f(-0.12, 0.42)], nib * z * 0.45)
                if swash:
                    hair([f(0.5, -0.3), f(0.0, -0.62), f(-0.62, -0.3), f(-0.75, 0.4), f(-0.45, 0.7)])
                    hair([f(-0.34, 0.9), f(-0.7, 1.1), f(-0.62, 1.42), f(-0.1, 1.4), f(0.5, 1.2)])
            else:
                for (a, b), d in ((t[0], -1) for t in GOTH[c][:1]):           # small barbs where the pen sets down
                    R += _nib(k, [f(a, b), f(a - 0.05, b + 0.05 * d)], nib * z * 0.8)
                if swash and rng.random() < 0.28 and c not in "GJPQY":
                    d = ch([-1, 1])
                    hair([f(w * 0.3, 0.98), f(w * 0.3 + 0.1 * d, 1.22), f(w * 0.3 - 0.12 * d, 1.42), f(w * 0.3 + 0.2 * d, 1.56)])
                if swash and rng.random() < 0.3 and c not in "BDFHKLIJT":
                    hair([f(w * 0.6, 0.05), f(w * 0.6 + 0.12, -0.14), f(w * 0.6 - 0.06, -0.32), f(w * 0.6 + 0.2, -0.5)])
            if i == len(q) - 1:
                R += _nib(k, smooth([f(w, 0.94), f(w + 0.22, 0.98), f(w + 0.42, 0.72), f(w + 0.36, 0.5)], False, 8), nib * z * 0.5)
                if swash:
                    hair([f(w * 0.6, 0.0), f(w + 0.3, -0.36), f(w + 0.7, -0.1), f(w + 0.6, 0.5), f(w + 0.3, 0.62)])
                    hair([f(w + 0.1, 1.0), f(w + 0.6, 1.24), f(w + 0.7, 1.5), f(w + 0.3, 1.46), f(w - 0.2, 1.3)])
            x += (w + adv) * z
    if swash == 2:                                                            # one long stroke under it all, split by a diamond
        yy = (len(lines) - 1) / 2 * 2.15 + 1.75
        for e in (-1, 1):
            R += _nib(k, smooth([(e * 0.12, yy), (e * big * 0.18, yy + 0.1), (e * big * 0.34, yy - 0.06), (e * big * 0.46, yy + 0.06)], False, 12), 0.1)
            hair([(e * big * 0.46, yy + 0.06), (e * big * 0.54, yy - 0.02), (e * big * 0.52, yy - 0.18), (e * big * 0.46, yy - 0.1)])
        R += k.poly([(0, yy - 0.13), (0.09, yy), (0, yy + 0.13), (-0.09, yy)])
    U = _join_all([R])
    [(U,)], _f = fit([(U,)], W, H)
    U = runs(k, rng, U, dial("drips")) if dial("drips") > 1.15 else U
    ink(inkr, doc, k, U, tone, bg, page, W, H, inkr.choice(["fade", "flat", "flat", "contour", "contour", "bevel", "bevel", "echo", "echo", "grit", "two", "splatter", "hollow", "moon", "misprint"]))
    nice = word.title()
    title = f"{nice} In Blackletter Metal Lettering, Gothic Calligraphy With Swashes, Black Metal And Doom Style Lettering, Dark Medieval Typography"
    return doc, _out("metal_black", f"{nice} Blackletter Lettering", title, [f"{nice} Gothic Lettering", "Blackletter Metal Lettering", "Old English Typography"], f"The word {nice} written with a broad pen in heavy gothic letters.", TAGS + ["blackletter", "old english", "calligraphy", "medieval", word.lower()], tone, bg)


# ---------------------------------------------------------------- bones
#        ground, bone, shade, line, glow
BONE = [("#0B0B10", "#F6EFD9", "#C2AE86", "#1A1512", "#2A2A38"), ("#3A0A12", "#FBF3E2", "#D8B08C", "#1C0508", "#6A1622"), ("#12201C", "#E8F2D0", "#9CB87A", "#08110E", "#24443A"), ("#F0C33C", "#FFFDF4", "#D9C9A8", "#1B130C", "#F8DB7E"), ("#1C1638", "#F4ECFF", "#B09CDC", "#0C0820", "#3A2C70"), ("#E9E2D3", "#FFFFFF", "#CFC3AE", "#1D1A19", "#D8CDB8"), ("#0C2A3C", "#FFF4DC", "#D6A878", "#06141D", "#17506E")]


def metal_bones(rng, W, H, pal=None):
    doc, k, (bg, bone, shade, ln, glow), page = _start(rng, W, H, BONE)
    v, ch = rng.uniform, rng.choice
    lines = _say(rng, ALL)
    word = " ".join(lines)
    _n, prof = silhouette(rng, True) if rng.random() < 0.5 else ("", None)
    th = v(0.095, 0.125) * dial("weight") ** 0.8
    lw = 0.024
    L = []

    def one(p, q, w):
        """A bone from p to q with two knuckles at either end."""
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        d = math.dist(p, q)
        n = [(0, w * 0.5), (d * 0.5, w * 0.36), (d, w * 0.5)]
        S = smooth(n, False, 8)
        G = lambda pts: k.poly([(p[0] + x, p[1] + y) for x, y in _rot(pts, a)])
        R = G(S + [(x, -y) for x, y in S[::-1]])
        for x in (0, d):
            for e in (-1, 1):
                X, Y = _rot([(x + (0.12 * w if x else -0.12 * w), e * 0.4 * w)], a)[0]
                R += k.ell(p[0] + X, p[1] + Y, 0.5 * w)
        A = _union(_pos(R))
        A = pc.SimplifyPolygons(off(off(A, 0.012 * k.U), -0.012 * k.U), pc.PFT_POSITIVE)
        L.append((off(A, lw * k.U), ln))
        L.append((A, bone))
        L.append((_clip(A, move(A, -0.24 * w * k.U, -0.28 * w * k.U), SUB), shade))
        L.append((_union(_pos(pen(k, [(p[0] + x, p[1] + y) for x, y in _rot([(0.3 * d, -0.12 * w), (0.62 * d, -0.1 * w)], a)], w * 0.09))), mix(shade, ln, 0.35)))

    def spine(P, w):
        """A curve becomes a row of vertebrae."""
        d = [0.0]
        for a, b in zip(P, P[1:]):
            d.append(d[-1] + math.dist(a, b))
        n = max(3, round(d[-1] / (w * 1.02)))
        for i in range(n):
            t = d[-1] * (i + 0.5) / n
            j = max(1, next((q for q, e in enumerate(d) if e >= t), len(d) - 1))
            f = (t - d[j - 1]) / max(1e-9, d[j] - d[j - 1])
            x, y = P[j - 1][0] + (P[j][0] - P[j - 1][0]) * f, P[j - 1][1] + (P[j][1] - P[j - 1][1]) * f
            a = math.atan2(P[j][1] - P[j - 1][1], P[j][0] - P[j - 1][0])
            G = lambda pts: k.poly([(x + p, y + q) for p, q in _rot(pts, a)])
            A = _union(_pos(G(smooth([(-0.42 * w, -0.5 * w), (0, -0.4 * w), (0.42 * w, -0.5 * w), (0.36 * w, 0), (0.42 * w, 0.5 * w), (0, 0.4 * w), (-0.42 * w, 0.5 * w), (-0.36 * w, 0)], True, 5)) + G([(-0.16 * w, -0.45 * w), (0, -1.0 * w), (0.16 * w, -0.45 * w)]) + G([(-0.16 * w, 0.45 * w), (0.16 * w, 0.45 * w), (0, 1.0 * w)])))
            L.append((off(A, lw * k.U), ln))
            L.append((A, bone))
            L.append((_clip(A, move(A, -0.2 * w * k.U, -0.24 * w * k.U), SUB), shade))
    for q_, g in enumerate(_rows(rng, lines, 0.3, prof, 1.36, 1.5)):
        _sx, sy, st, _sh = sway(q_, dial("wild"))
        g["top"] += sy
        g["f"] = (lambda a, b, f0=g["f"], sy=sy, st=st: (f0(a, b)[0] + st * (0.5 - b), f0(a, b)[1] + sy))
        for s in ALL[g["c"]]:
            Q = [g["f"](a, b) for a, b in s]
            C = _simple(Q, 0.085)
            if len(s) > 6 and len(C) > 3:                                     # really round
                spine(Q, th * 0.95)
            else:
                for a, b in zip(C, C[1:]):
                    if math.dist(a, b) > 0.12:
                        one(a, b, th)
    L = [q for q in L if q[0]]
    whole = _union([r for q in L for r in q[0] if pc.Area(r) > 0])
    halo = [(off(whole, (0.3 - 0.26 * i / 14) * k.U), mix(bg, glow, (i + 1) / 15)) for i in range(15)]
    L, _f = fit(halo + L, W, H, 0.92, 0.86)
    for P, c in L:
        k.put(_clip(P, page, AND), c)
    nice = word.title()
    title = f"{nice} Spelled Out In Bones, Skeleton Lettering With Vertebrae, Death Metal And Halloween Typography, Horror Style"
    return doc, _out("metal_bones", f"{nice} Bone Lettering", title, [f"{nice} In Bones", "Skeleton Lettering", "Halloween Typography"], f"The word {nice} laid out of bones, and vertebrae.", TAGS + ["bones", "skeleton", "halloween", "horror", word.lower()], [bone, shade, ln], bg)


# ---------------------------------------------------------------- chiselled steel
#        ground, glow, shadow side, middle, light, edge
STEEL = [("#08080C", "#2A3550", "#1C2130", "#78849C", "#F4F8FF", "#050508"), ("#0C0506", "#5A0E12", "#3A0408", "#B81A22", "#FFC9A8", "#080204"), ("#0B0805", "#4A3010", "#3A2006", "#C08A2C", "#FFF3BE", "#070402"), ("#050A0E", "#0E4A5C", "#0A2A3A", "#3E9CB8", "#EAFDFF", "#02060A"), ("#07050E", "#35206A", "#1C0F3E", "#7C5AC8", "#F3E8FF", "#04020A"),
         ("#060A06", "#23501E", "#0E260C", "#5E9A3A", "#F0FFC8", "#030603"), ("#EDE6D6", "#C9B894", "#2A2420", "#8A8078", "#FFFDF6", "#120E0C"), ("#8C1018", "#C8242A", "#15100F", "#6A6262", "#F6EEE4", "#080404")]


def _flare(pts, w, barb, n=22, waist=0.6):
    """A stroke that is narrow in the middle and spreads into barbed ends: (left edge, middle, right edge)."""
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(a, b))
    n = max(8, min(60, int(n * max(0.5, d[-1]))))
    P = []
    for i in range(n + 1):
        t = d[-1] * i / n
        j = max(1, next((q for q, e in enumerate(d) if e >= t - 1e-9), len(d) - 1))
        f = (t - d[j - 1]) / max(1e-9, d[j] - d[j - 1])
        P.append((pts[j - 1][0] + (pts[j][0] - pts[j - 1][0]) * f, pts[j - 1][1] + (pts[j][1] - pts[j - 1][1]) * f))
    A, B = [], []
    for i, (x, y) in enumerate(P):
        p, q = P[max(0, i - 1)], P[min(n, i + 1)]
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        s = abs(2 * i / n - 1)
        r = w / 2 * (waist + (1 - waist) * s ** 1.6 + barb * 0.75 * max(0, (s - 0.72) / 0.28) ** 2.2)
        push = barb * w * 0.42 * max(0, (s - 0.72) / 0.28) ** 2 * (1 if i > n / 2 else -1)      # the corners run ahead of the middle
        A.append((x - r * math.sin(a) + push * math.cos(a), y + r * math.cos(a) + push * math.sin(a)))
        B.append((x + r * math.sin(a) + push * math.cos(a), y - r * math.cos(a) + push * math.sin(a)))
    return A, P, B


def _blade(x, y, a, L, w, curl, n=30):
    """A long tapering blade: (left edge, middle, right edge)."""
    A, P, B = [], [], []
    for i in range(n + 1):
        t = i / n
        r = w / 2 * (1 - t) ** 1.1 * (1 + 0.5 * math.sin(math.pi * min(1, t * 2.2)) * 0.5) + 0.0004
        A.append((x - r * math.sin(a), y + r * math.cos(a)))
        P.append((x, y))
        B.append((x + r * math.sin(a), y - r * math.cos(a)))
        x, y = x + L / n * math.cos(a), y + L / n * math.sin(a)
        a += curl / n
    return A, P, B


def _carve(rng, k, lines, sweep=False):
    """Flared letters with thorns and long blades, as strokes (left edge, middle, right edge)."""
    v, ch = rng.uniform, rng.choice
    spikes, wings, wild = dial("spikes"), dial("wings"), dial("wild")
    big = v(0.6, 0.95) if sweep else v(0.45, 0.75)
    n_, prof = silhouette(rng, True)
    if sweep or rng.random() < 0.6:                                                    # great first and last letters
        prof = lambda u, f, l: ((big * 0.55 if abs(u) > 0.7 else 0) if f else 0, (big if abs(u) > 0.7 else 0) if l else 0)
    th = v(0.2, 0.26) * dial("weight") ** 0.8
    barb = v(0.5, 0.95) * spikes
    S = []                                                                    # every stroke as (left, middle, right)
    G = _rows(rng, lines, th + 0.1, prof, 1.24, 1.5, ch([0, 0, 0, 0.16]))
    for q_, g in enumerate(G):
        _sx, sy, st, _sh = sway(q_, wild)
        f = lambda a, b: (g["f"](a, b)[0] + st * (0.5 - b), g["f"](a, b)[1] + sy)
        for s in ALL[g["c"]]:
            Q = [f(a, b) for a, b in s]
            closed = math.dist(Q[0], Q[-1]) < 0.03
            if closed:                                                        # a bowl is two bows that meet in points
                m = len(Q) // 2
                parts = [Q[:m + 1], Q[m:]]
            else:
                C = _simple(Q, 0.1)
                parts = [Q] if len(s) > 6 else list(zip(C, C[1:]))
            for p in parts:
                if sum(math.dist(a, b) for a, b in zip(p, p[1:])) > 0.1:
                    up = abs(p[-1][1] - p[0][1]) / (abs(p[-1][0] - p[0][0]) + 1e-6)
                    S.append(_flare(p, th * (1.0 if up > 1 or len(p) > 2 else 0.78), barb * (0.6 if closed else 1)))
        lone = rng.random()
        if spikes > 0.05:                                                     # thorns out of the sides
            for _ in range(2):
                a, b = ch([0.0, 1.0]), v(0.2, 0.8)
                x, y = f(a * max(p for z in ALL[g["c"]] for p, _ in z), b)
                near = min((p for z in S[-6:] for p in z[1]), key=lambda p: math.dist(p, (x, y)))
                z = 1 if a > 0.5 else -1
                S.append(_blade(near[0], near[1], (0 if z > 0 else math.pi) + v(-0.7, 0.7), th * v(1.0, 1.5) * spikes ** 0.7 + 0.02, th * 0.5, v(-0.6, 0.6)))
        del lone
    # long blades: the same on both sides
    for j in range(len(lines)):
        row = [g for g in G if g["line"] == j]
        A, Z = row[0], row[-1]
        if wings < 0.05:
            break
        plan = []
        if sweep:                                                             # every letter grows horns, longer towards the sides
            for g in row:
                for up in ((-1,) if j == 0 else ()) + ((1,) if j == len(lines) - 1 else ()):
                    u = g["u"]
                    near = [p for s in S for p in s[1] if abs(p[0] - g["x"] - g["w"] / 2) < 0.6 * g["w"] + 0.05 and g["top"] - 0.1 < p[1] < g["top"] + g["h"] + 0.1]
                    for _q in range(2):
                        if not near:
                            break
                        lim = min(p[1] * -up for p in near)
                        x, y = ch([p for p in near if p[1] * -up < lim + 0.12])
                        z = 1 if u + v(-0.2, 0.2) > 0 else -1
                        S.append(_blade(x, y - 0.04 * up, up * math.pi / 2 - up * z * v(0.15, 0.55), wings * v(0.45, 0.85) * (0.8 + 1.0 * abs(u)), th * 0.55, up * z * v(0.5, 1.5) * -1))
            if j == 0:
                plan += [(0.02, -1.15, v(0.8, 1.1), v(-0.9, 0.2)), (0.2, -0.55, v(0.6, 0.9), v(-1.3, -0.7)), (0.42, -0.1, v(0.45, 0.7), v(-1.2, -0.6))]
            if j == len(lines) - 1:
                plan += [(0.98, 1.1, v(1.1, 1.6), v(-0.9, -0.3)), (0.82, 0.6, v(0.7, 1.1), v(0.6, 1.2)), (0.62, 0.2, v(0.45, 0.7), v(0.6, 1.2))]
        if j == 0 and not sweep:
            plan += [(0.06, -0.75, v(0.9, 1.3), v(-1.2, -0.5)), (0.3, -0.3, v(0.5, 0.8), v(-1.2, -0.6))]
        if j == len(lines) - 1 and not sweep:
            plan += [(0.94, 0.7, v(1.0, 1.5), v(0.5, 1.2)), (0.7, 0.35, v(0.5, 0.8), v(0.6, 1.2))]
        for b, a, L, cu in plan:
            for g, z in ((A, -1), (Z, 1)):
                y = g["top"] + b * g["h"]
                pts = [p for s in S for p in s[1] if abs(p[1] - y) < 0.16] or [p for s in S for p in s[1]]
                x, y = max(pts, key=lambda p: p[0] * z)
                S.append(_blade(x - z * th * 0.25, y, a if z > 0 else math.pi - a, L * wings, th * 0.95, cu * z))
    if wings > 0.05:                                                          # and down the middle
        low = [p for s in S for p in s[1] if abs(p[0]) < 0.25]
        if low:
            x, y = max(low, key=lambda p: p[1])
            S.append(_blade(x, y - 0.05, math.pi / 2, v(0.5, 0.9) * wings, th * 0.8, 0))
    return S


def metal_steel(rng, W, H, pal=None):
    doc, k, (bg, glow, lo, md, hi, edge), page = _start(rng, W, H, STEEL)
    v, ch = rng.uniform, rng.choice
    lines = _say(rng, ALL)
    word = " ".join(lines)
    S = _carve(rng, k, lines)
    ring = lambda s: _pos(k.poly(s[0] + s[2][::-1]))
    U = _union([r for s in S for r in ring(s)])
    U = pc.SimplifyPolygons(off(off(U, 0.008 * k.U), -0.008 * k.U), pc.PFT_POSITIVE)
    if dial("drips") > 1.15:
        U = runs(k, rng, U, dial("drips"))
    # carved: each half of a stroke catches the light by the way it faces
    lay = [(U, None)]
    LV = 14
    for s in S:
        bins = {}
        A, P, B = s
        for E, sg in ((A, 1), (B, -1)):
            for i in range(len(P) - 1):
                a = math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0])
                nx, ny = -math.sin(a) * sg, math.cos(a) * sg                  # which way this facet looks
                b = 0.5 + 0.5 * (nx * -0.55 + ny * -0.83)
                b = b * 0.86 + 0.14 * (1 - i / len(P))
                bins.setdefault(max(0, min(LV - 1, int(b * LV))), []).append([P[i], P[i + 1], E[i + 1], E[i]])
        lay.append((ring(s), "edge"))
        for b, F in sorted(bins.items()):
            lay.append((off(_union([r for q in F for r in _pos(k.poly(q))]), 0.0022 * k.U), (b + 0.5) / LV))
        lay.append((_pos(k.poly([(x + (a[0] - x) * 0.07, y + (a[1] - y) * 0.07) for (x, y), a in zip(P, A)] + [(x + (a[0] - x) * 0.07, y + (a[1] - y) * 0.07) for (x, y), a in reversed(list(zip(P, B)))])), 1.0))
    out, sc = fit(lay, W, H, 0.9, 0.84)
    s, m = sc * k.U, min(W, H)
    U = out[0][0]
    x0, y0, x1, y1 = [q / SC for q in bounds(U)]
    put = lambda P, c: P and k.put(_clip(P, page, AND), c)
    for i in range(30):                                                       # a glow behind
        q = 1 - i / 30
        put(_pos([[(int((W / 2 + (x1 - x0) * 0.62 * q * math.cos(TAU * j / 90)) * SC), int(((y0 + y1) / 2 + (y1 - y0) * 0.78 * q * math.sin(TAU * j / 90)) * SC)) for j in range(90)]]), mix(bg, glow, 0.75 * ((i + 1) / 30) ** 1.5))
    for _ in range(int(120)):                                                 # sparks
        x, y, r = v(0, W), v(0, H), m * 0.0022 * rng.random() ** 2 + m * 0.0006
        put(_pos([[(int((x + p * r) * SC), int((y + q * r) * SC)) for p, q in ((0, -1.6), (1, 0), (0, 1.6), (-1, 0))]]), mix(glow, hi, v(0, 0.6)))
    d = 0.085 * s
    for i in range(16, 0, -1):                                                # thickness, falling away
        put(off(move(U, 0, d * i / 16), 0.02 * s), mix(mix(lo, edge, 0.55), edge, i / 16))
    put(off(U, 0.034 * s), edge)
    put(off(U, 0.02 * s), mix(md, hi, 0.25))
    put(off(U, 0.007 * s), edge)
    tone = lambda b: mix(lo, md, b / 0.55) if b < 0.55 else mix(md, hi, (b - 0.55) / 0.45)
    put(U, md)
    for P, b in out[1:]:
        put(_clip(P, U, AND), edge if b == "edge" else tone(b))
    # nicks and scratches
    D = []
    for _ in range(int(70)):
        x, y, L, t = v(x0, x1), v(y0, y1), m * v(0.01, 0.05), v(-0.9, -0.5)
        w = m * v(0.0004, 0.0012)
        D.append([(int((x + p * math.cos(t) - q * math.sin(t)) * SC), int((y + p * math.sin(t) + q * math.cos(t)) * SC)) for p, q in ((-L, 0), (0, -w), (L, 0), (0, w))])
    put(_clip(_union(D), U, AND), mix(lo, edge, 0.4))
    top = [p for r in U for p in r if p[1] / SC < y0 + 0.6 * (y1 - y0)]
    for x, y in rng.sample(top, min(len(top), ch([3, 4, 5]))):                # it glints
        r = m * v(0.018, 0.05)
        for a, q in ((0, 1.0), (math.pi / 4, 0.4)):
            put(_pos([[(int(x + p * r * q * SC), int(y + z * r * q * SC)) for p, z in _rot([(0, -1), (0.06, -0.06), (1, 0), (0.06, 0.06), (0, 1), (-0.06, 0.06), (-1, 0), (-0.06, -0.06)], a)]]), hi)
    nice = word.title()
    title = f"{nice} In Chiselled Steel Heavy Metal Lettering, Spiked Carved Letters With Long Blades, Epic Power Metal And Thrash Style Lettering"
    return doc, _out("metal_steel", f"{nice} Steel Metal Lettering", title, [f"{nice} Steel Lettering", "Heavy Metal Band Lettering", "Chiselled Metal Typography"], f"The word {nice} carved in steel with spikes and long blades.", TAGS + ["chrome", "steel", "80s", "thrash", "power metal", "3d", word.lower()], [md, hi, lo], bg)


def _spindle(k, pts, w):
    """A drawn line, thick in the middle and pointed at both ends."""
    P = smooth(pts, False, 8) + [pts[-1]] if len(pts) > 2 else [(pts[0][0] + (pts[1][0] - pts[0][0]) * i / 6, pts[0][1] + (pts[1][1] - pts[0][1]) * i / 6) for i in range(7)]
    n, A, B = len(P) - 1, [], []
    for i, (x, y) in enumerate(P):
        p, q = P[max(0, i - 1)], P[min(n, i + 1)]
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        r = w / 2 * math.sin(math.pi * (0.06 + 0.88 * i / n)) ** 0.8
        A.append((x - r * math.sin(a), y + r * math.cos(a)))
        B.append((x + r * math.sin(a), y - r * math.cos(a)))
    return k.poly(A + B[::-1])


def metal_gore(rng, W, H, pal=None):
    """Great outer letters, sweeping horns off every letter, and usually blood."""
    from .metal import METAL
    from .metal import _round
    doc, k, (bg, tone), page = _start(rng, W, H, METAL + [("#060505", ["#FFF6E8", "#EBD9C4"])] * 5)
    lines = _say(rng, ALL)
    word = " ".join(lines)
    S = _carve(rng, k, lines, True)
    inkr = random.Random(rng.random())
    U = _union([r for s in S for r in _pos(k.poly(s[0] + s[2][::-1]))])
    e = 0.014 * k.U
    U = pc.SimplifyPolygons(_round(U, e, -e), pc.PFT_POSITIVE)
    D = []                                                                    # sinews: thin cuts along the strokes
    for A, P, B in S:
        n = len(P)
        if n < 6:
            continue
        for _ in range(rng.choice([1, 2, 2, 3])):
            i0 = rng.randrange(1, max(2, n - 5))
            i1 = min(n - 1, i0 + rng.randint(3, max(4, n // 2)))
            t = rng.uniform(-0.62, 0.62)
            Q = [(P[i][0] + ((A if t > 0 else B)[i][0] - P[i][0]) * abs(t), P[i][1] + ((A if t > 0 else B)[i][1] - P[i][1]) * abs(t)) for i in range(i0, i1 + 1)]
            if len(Q) > 2:
                D += _pos(_spindle(k, Q[::2] if len(Q) > 5 else Q, 0.02))
    U = _clip(U, _union(D), SUB)
    if dial("drips") > 1.15 or (dial("drips") > 0.05 and rng.random() < 0.6):
        U = runs(k, rng, U, dial("drips"))
    [(U,)], _f = fit([(U,)], W, H, 0.9, 0.84)
    ink(inkr, doc, k, U, tone, bg, page, W, H, inkr.choice(["splatter"] * 7 + ["fade", "bevel", "flat", "grit", "contour", "echo", "moon", "misprint"]))
    nice = word.title()
    title = f"{nice} In Horned Death Metal Lettering, Giant First And Last Letters With Sweeping Blades, Blood Splatter Horror Style Band Lettering"
    return doc, _out("metal_gore", f"{nice} Death Metal Lettering", title, [f"{nice} Death Metal Lettering", "Horror Band Lettering", "Bloody Horned Typography"], f"The word {nice} in sinewy letters with long sweeping horns.", TAGS + ["horror", "blood", "horns", "halloween", "deathcore", word.lower()], tone, bg)


def _join_all(parts):
    o = pc.Pyclipper()
    for P in parts:
        if P:
            o.AddPaths(P, pc.PT_SUBJECT, True)
    return o.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


STYLES = {"metal_black": "Blackletter with swashes", "metal_bones": "Built from bones", "metal_steel": "Chiselled steel (heavy metal)", "metal_gore": "Horned letters and blood (death metal)"}
GENERATORS = {"metal_black": metal_black, "metal_bones": metal_bones, "metal_steel": metal_steel, "metal_gore": metal_gore}
