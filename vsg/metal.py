"""Logos in the manner of extreme metal bands. Type a word (params.word) and it is drawn as thorny, winged lettering;
without one the letters of nothing in particular are mirrored into an emblem that nobody can read.
  metal_slam   - dense and heavy, full of thorns and holes
  metal_roots  - thinner letters that grow into branches and roots
  metal_drip   - thick letters that run down in long drips
  metal_barbed - sharp horns and crossing barbed wire
  metal_blade  - clean curved blades, the most readable one"""
import math
import random

import numpy as np
import pyclipper as pc

from . import anim, metalfin, params
from .core import Doc, luminance, mix, subpaths
from .geoart import AND, SUB, _clip, _out, _page
from .geoart12 import Kit
from .geoart14 import TAU, pen
from .geoart17 import ALL
from .geoart19 import _union
from .overprint import SC
from .overprint import _union as _join
from .metalfin import WORDS, colours, dial, ink, silhouette, split, sway

#        ground, colours from top to bottom
METAL = [("#050505", ["#FFFFFF", "#FFFFFF"]), ("#050505", ["#F4F1EA", "#C9C2B4"]), ("#060A06", ["#E6FFD2", "#7CCB4E", "#1F5A17"]), ("#0B0506", ["#FFD9C8", "#E0282E", "#5E0710"]), ("#07060F", ["#EBDDFF", "#8C5CE0", "#2D1466"]), ("#F2EDE2", ["#111111", "#111111"]), ("#0A0A0C", ["#FFF3B8", "#F2A21E", "#A3270F"]), ("#04080D", ["#E9FBFF", "#6FC3E8", "#174A78"]),
         ("#8E1018", ["#0B0304", "#0B0304"]), ("#0D0A0B", ["#E8D9C0", "#A8824E", "#5A3A1E"]), ("#12060F", ["#FFD1F0", "#FF3D9A", "#6B0F4A"]),
         ("#F4C82E", ["#120E08", "#120E08"]), ("#D9D4C8", ["#7A0C14", "#7A0C14"]), ("#0A0F1C", ["#FFE7B0", "#FF7A45", "#C2255C", "#3B1C71"]), ("#050B0A", ["#F2FFF9", "#3FE0C0", "#0C5C58"]), ("#1C2B22", ["#D6E8B8", "#D6E8B8"]), ("#F6F1EA", ["#1B1440", "#6A2FA0", "#E0407A"]), ("#101010", ["#FF5A1F", "#FF5A1F"]), ("#C9D8DE", ["#0E1B2A", "#2F4A60"]), ("#2A0A12", ["#F5E6D0", "#F5E6D0"]), ("#0C0C10", ["#F6F6FA", "#8E96A8", "#5F687C", "#C9D0DC"])]


def _thorn(k, x, y, a, L, w, curl, base=0.0):
    """A horn that starts w wide at (x, y), runs L long in the direction a and bends by curl; base widens its foot."""
    n = max(8, int(L * 70))
    A, B = [], []
    d = L / n
    for i in range(n + 1):
        t = i / n
        r = w / 2 * ((1 - t) ** 1.2 + base * max(0, 1 - t * 4) ** 2) + 0.0003
        A.append((x - r * math.sin(a), y + r * math.cos(a)))
        B.append((x + r * math.sin(a), y - r * math.cos(a)))
        x, y = x + d * math.cos(a), y + d * math.sin(a)
        a += curl / n
    return k.poly(A + B[::-1]), (x, y, a)


def _round(polys, *steps):
    """Grow and shrink one after another with round corners, dropping points too close together to see."""
    for d in steps:
        o = pc.PyclipperOffset(2, 0.12 * SC)
        o.AddPaths(polys, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        polys = [r for r in pc.CleanPolygons(o.Execute(d * SC), 0.35 * SC) if len(r) > 2]
    return polys


def _antler(k, rng, x, y, a, L, w, depth, R):
    P, (x1, y1, a1) = _thorn(k, x, y, a, L, w, rng.uniform(-0.8, 0.8))
    R += P
    if depth:
        for t in (0.28, 0.5, 0.72):
            if rng.random() < 0.88:
                z = rng.choice([-1, 1])
                _antler(k, rng, x + (x1 - x) * t, y + (y1 - y) * t, a + (a1 - a) * t + z * rng.uniform(0.45, 0.95), L * rng.uniform(0.35, 0.62), w * (1 - t) * 0.95, depth - 1, R)


#          stroke, thorns per letter height, thorn size, webbing between strokes, wings
LOOK = {"slam": (0.25, 11, 0.95, 0.02, 0.5), "roots": (0.17, 8, 0.8, 0.012, 0.45), "drip": (0.27, 5, 0.7, 0.026, 0.35), "barbed": (0.16, 7, 1.15, 0.01, 0.6), "blade": (0.2, 3, 1.2, 0.016, 0.7),
        "web": (0.235, 5, 0.95, 0.014, 0.6), "flame": (0.2, 0.6, 1.0, 0.02, 0.6), "hair": (0.1, 9, 1.2, 0.006, 0.4), "cells": (0.17, 2, 0.8, 0.012, 0.3)}


def _stroke(k, rng, pts, w, look, R, H, end, seen):
    """One stroke of a letter: swelling, sharp at its ends, with thorns along both sides."""
    _sw, many, size, _web, _wing = LOOK[look]
    _s0 = size
    size *= dial("spikes")
    wild = dial("wild")
    P = []
    for p, q in zip(pts, pts[1:]):
        n = max(1, int(math.dist(p, q) / (0.05 * H)))
        P += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    P.append(pts[-1])
    n = len(P)
    if n < 2:
        return
    if look == "hair":                                                        # scratched over and over, never quite on the same line
        for _ in range(5):
            i0, i1 = rng.randint(0, n // 4), rng.randint(3 * n // 4, n - 1)
            dx, dy = rng.gauss(0, 0.2) * w, rng.gauss(0, 0.2) * w
            Q = [(x + dx + rng.gauss(0, 0.07) * w, y + dy + rng.gauss(0, 0.07) * w) for x, y in P[i0:i1 + 1]]
            if len(Q) > 1:
                (ax, ay), (bx, by), (cx, cy), (ex, ey) = Q[0], Q[1], Q[-2], Q[-1]
                za, zb = rng.uniform(1, 9), rng.uniform(1, 9)
                Q = [(ax + (ax - bx) * za, ay + (ay - by) * za)] + Q + [(ex + (ex - cx) * zb, ey + (ey - cy) * zb)]
                z = len(Q)
                E, G = [], []
                for i, (x, y) in enumerate(Q):
                    p, q = Q[max(0, i - 1)], Q[min(z - 1, i + 1)]
                    a = math.atan2(q[1] - p[1], q[0] - p[0])
                    r = 0.13 * w * math.sin(math.pi * min(1, max(0, i / (z - 1)))) ** 0.5 + 0.0003
                    E.append((x - r * math.sin(a), y + r * math.cos(a)))
                    G.append((x + r * math.sin(a), y - r * math.cos(a)))
                R += k.poly(E + G[::-1])
    ph, f = rng.uniform(0, TAU), rng.uniform(1.5, 3)
    A, B, ang = [], [], []
    for i, (x, y) in enumerate(P):
        p, q = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        a = math.atan2(q[1] - p[1], q[0] - p[0])
        ang.append(a)
        t = i / (n - 1)
        up = abs(math.sin(a))                                                 # uprights are heavy, cross strokes thin
        r = w / 2 * (0.56 + 0.5 * up) * (1 + (-0.1 + 0.2 * math.sin(f * TAU * t + ph)) * min(1.6, wild)) * (0.72 + 0.28 * math.sin(math.pi * t) ** 0.4)
        if look not in ("blade", "flame"):
            r *= 1 + rng.uniform(-0.1, 0.1) * wild
        A.append((x - r * math.sin(a), y + r * math.cos(a)))
        B.append((x + r * math.sin(a), y - r * math.cos(a)))
        seen.append((x, y, r, a))
    R += k.poly(A + B[::-1])
    length = sum(math.dist(p, q) for p, q in zip(P, P[1:]))
    side = rng.choice([-1, 1])
    for j in range(int(length / H * many + rng.random())):                    # thorns: they lean along the stroke, now left, now right
        i = rng.randrange(1, n) if n > 2 else 1
        side = -side
        lean = rng.choice([0.6, 0.9, 1.2, -0.8 + math.pi])
        L = w * size * rng.uniform(0.55, 1.35)
        s = A[i] if side > 0 else B[i]
        x, y = P[i][0] * 0.35 + s[0] * 0.65, P[i][1] * 0.35 + s[1] * 0.65
        R += _thorn(k, x, y, ang[i] + side * lean, L, w * rng.uniform(0.3, 0.5), side * rng.uniform(-1.0, 0.4), 0.7)[0]
    for i in (0, n - 1):                                                      # the ends run out into horns, up at the top and down at the foot
        a = ang[i] + (math.pi if i == 0 else 0)
        x, y = P[i]
        up = -1 if y < end[0] else 1
        for q in range(2 if look not in ("blade", "flame") else 1):
            t = a + rng.uniform(-0.55, 0.55) if q == 0 else up * math.pi / 2 + rng.uniform(-0.6, 0.6)
            R += _thorn(k, x, y, t, w * (0.25 + 0.75 * dial("spikes")) * _s0 * rng.uniform(1.1, 2.1), w * (0.72 if q == 0 else 0.5), rng.uniform(-1.1, 1.1), 0.5)[0]


def _word(rng, k, line, look, y0, hh, span, mirror, R, seen, prof=None, first=True, last=True, vary=1.0):
    """A line of letters between -span and span whose outer letters are taller. Returns where each letter ended up."""
    sw, _m, _s, _w, wing = LOOK[look]
    wing *= rng.uniform(0.7, 1.35)
    ws = [max(0.42, max(x for s in ALL[c] for x, _ in s)) + 0.2 for c in line]
    total = sum(ws)
    dip = rng.uniform(0.0, 0.5)                                               # how much the line sags in the middle
    x, out = -span if not mirror else 0.0, []
    unit = (2 * span if not mirror else span) / total
    for c, wd in zip(line, ws):
        u = (x + wd * unit / 2) / span
        e = abs(u) ** 1.7
        h = hh * (0.86 + wing * e)
        top = y0 - hh / 2 - (h - hh * 0.86) * (0.62 + 0.2 * dip) + hh * 0.12 * dip * (1 - e)
        if prof:                                                              # another outline than the wide bat
            pu, pd = prof(u, first, last)
            h = hh * (0.86 + pu + pd)
            top = y0 - hh * (0.43 + pu)
        g = ALL[c]
        gw = max(0.12, max(a for s in g for a, _ in s))
        bw = (wd - 0.2) * unit if gw > 0.2 else 0
        w = min(unit * sw * 1.05, hh * 0.24, 0.0 + (0.062 if not mirror else 0.075) * (sw / 0.25) ** 0.5) * vary
        lean = 0.12 * u * rng.uniform(0.6, 1.3)
        sx, sy, st, sh = sway(len(out) + int(100 * (y0 + 9)), dial("wild"))
        h0, h, top = h, h * sh, top + sy * hh + h * (1 - sh) / 2
        f = lambda a, b: (x + sx * unit + st * (0.5 - b) * h * 0.6 + 0.1 * unit + (a / gw * bw if bw else (wd - 0.2) * unit / 2) + lean * (0.5 - b) * h * 0.5, top + b * h + 0.02 * hh * math.sin(7 * a + 3 * b))
        n0 = len(seen)
        for s in g:
            s = s if len(s) < 14 else s[::3] + [s[-1]]
            _stroke(k, rng, [f(a, b) for a, b in s], w, look, R, h, (top + h / 2,), seen)
        mine = seen[n0:]
        ty, by = min(q[1] for q in mine), max(q[1] for q in mine)
        tops, feet = [q[:2] for q in mine if q[1] < ty + 0.1 * h], [q[:2] for q in mine if q[1] > by - 0.1 * h]     # where horns can grow from
        edge = max(abs(q[0]) for q in mine)
        out.append((x + wd * unit / 2, top, top + h, w, u, tops, feet, edge))
        x += wd * unit
    return out


def _bat(k, rng, hold, z, t, b, L, w):
    """A bat's wing that grows out of the side z of a letter between the heights t and b. Returns (its shape, the lines beside its fingers)."""
    (sx, sy), (lx, ly) = hold(z, t + 0.16 * (b - t)), hold(z, t + 0.74 * (b - t))
    sx, lx = sx - 0.35 * w * z, lx - 0.35 * w * z
    at = lambda x, y, a, d: (x + z * d * math.cos(a), y + d * math.sin(a))
    bow = lambda p, c, q, n=12: [((1 - u) ** 2 * p[0] + 2 * u * (1 - u) * c[0] + u * u * q[0], (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * c[1] + u * u * q[1]) for u in (i / n for i in range(n + 1))]
    wx, wy = at(sx, sy, rng.uniform(-0.95, -0.7), 0.5 * L)                    # the wrist
    arm = bow((sx, sy), at(sx, sy, -0.25, 0.3 * L), (wx, wy))
    fingers = []
    for a, d, c in ((-0.42, 1.0, -0.42), (0.12, 0.98, -0.34), (0.62, 0.86, -0.24), (1.12, 0.7, -0.12)):
        a += rng.uniform(-0.06, 0.06)
        q = at(wx, wy, a, d * L * rng.uniform(0.94, 1.06))
        fingers.append(bow((wx, wy), at(wx, wy, a + c, 0.55 * d * L), q))
    skin = arm + fingers[0]
    ends = [f[-1] for f in fingers] + [(lx, ly)]
    for i, (p, q) in enumerate(zip(ends, ends[1:])):                          # the skin hangs in bows from tip to tip, torn here and there
        c = ((p[0] + q[0]) / 2 * 0.62 + wx * 0.38, (p[1] + q[1]) / 2 * 0.62 + wy * 0.38)
        e = bow(p, c, q, 16)
        if rng.random() < 0.6:
            j = rng.choice([5, 6, 9, 10])
            e[j] = (e[j][0] + (wx - e[j][0]) * 0.22, e[j][1] + (wy - e[j][1]) * 0.22)
        skin += e[1:]
    S = k.poly(skin + [(sx, ly)])

    def bone(pts, w0, w1):
        A, B = [], []
        for i, (x, y) in enumerate(pts):
            p, q = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            a = math.atan2(q[1] - p[1], q[0] - p[0])
            r = (w0 + (w1 - w0) * i / (len(pts) - 1)) / 2
            A.append((x - r * math.sin(a), y + r * math.cos(a)))
            B.append((x + r * math.sin(a), y - r * math.cos(a)))
        return k.poly(A + B[::-1])
    S += bone(arm, w * 0.95, w * 0.6)
    lines = []
    for i, f in enumerate(fingers):
        (ax, ay), (bx, by) = f[-2:]
        S += bone(f, w * 0.5, w * 0.16) + _thorn(k, bx, by, math.atan2(by - ay, bx - ax), 0.1 * L, w * 0.2, 0)[0]
        if i:                                                                 # the skin before each finger is cut free of it
            g = f[3:-2]
            m = len(g)
            lines += bone([(x - z * 0, y - w * (0.36 - 0.16 * j / m)) for j, (x, y) in enumerate(g)], w * 0.2, w * 0.07)
    S += _thorn(k, wx, wy + 0.1 * w, -math.pi / 2 + z * 0.25, 0.26 * L, w * 0.62, -0.9 * z, 0.5)[0]      # the thumb
    return S, lines


def _metal(rng, W, H, look):
    bg, tone = colours(rng, METAL)
    from . import picks
    if picks.one("logo") or picks.get("back") or picks.one("page"):           # picked by hand: the letters, and what is behind them
        C = [picks.one("logo")] if picks.one("logo") else picks.get("back")[:3]
        rest = picks.get("back")[0 if picks.one("logo") else 3:]
        tone = (C + [mix(C[0], "#000000", 0.35), mix(C[0], "#000000", 0.62)])[:3] if C else tone
        bg = picks.one("page") or (rest[0] if rest else bg if abs(luminance(bg) - luminance(tone[0])) > 0.3 else "#0A0A0E" if luminance(tone[0]) > 0.4 else "#F4F1EA")
    lines = split(params.get().word, ALL, 99 if len(params.get().word.replace(" ", "")) <= 11 else 7)      # (a long name on one line could not be read)
    if not lines and rng.random() < 0.4:
        lines = split(rng.choice(WORDS), ALL, 99)
    word = " ".join(lines)
    if len(lines) > 1:                                                        # short words share a line
        joined = [lines[0]]
        for q in lines[1:]:
            if len(joined[-1]) + len(q) <= 7 and len(lines) > 2:
                joined[-1] += q
            else:
                joined.append(q)
        lines = joined
    doc = Doc(W, H, bg)
    doc.layer("Logo")
    m = min(W, H)
    page = _page(W, H)
    k = Kit(doc, "Logo", tone[0])
    k.frame(W / 2, H / 2, m, page)
    sw, many, size, web, wing = LOOK[look]
    shape, prof = silhouette(rng, bool(word)) if rng.random() < 0.72 else ("bat", None)
    if look == "web" and rng.random() < 0.6:                                 # great first and last letters
        shape, prof = "bracket", lambda u, f, l: ((0.5 if abs(u) > 0.7 else 0.0) if f else 0, (0.5 if abs(u) > 0.7 else 0.0) if l else 0)
    vary = rng.uniform(0.75, 1.3) * dial("weight")
    wings = dial("wings")
    inkr = random.Random(rng.random())                                        # the colouring doesn't change when a slider moves
    horns, wingy = rng.choice([0.3, 0.7, 1.0, 1.0, 1.5]), rng.choice(["horns", "horns", "horns", "sweep", "sweep", "bat", "none"])
    R, seen, eaten = [], [], []
    mirror = not word
    if mirror:
        pool = [c for c in ALL if c not in "I1!?#&"]
        n = rng.choice([3, 3, 4, 4, 5])
        lines = ["".join(rng.choice(pool) for _ in range(n))]
        if rng.random() < 0.4:
            lines.append("".join(rng.choice(pool) for _ in range(max(2, n - 1))))
    longest = max(len(q) for q in lines) * (2 if mirror else 1)
    sq = rng.uniform(0.85, 1.35) * (1.25 if look in ("cells", "hair") else 1.0)                                              # tall and narrow or low and wide
    span = 0.72
    hh = min(0.62, max(0.2, 2 * span / longest * 1.75 * sq))
    several = len(lines) > 1 and not mirror
    if several:                                                               # lines on top of one another are lower, so that the whole fills the page
        hh *= {2: 0.8, 3: 0.68}.get(len(lines), 0.6)
    spots, cuts = [], []
    # a short line is spread out and gets taller letters: it carries as much weight as the long one
    wide = [min(1.0, len(q) * 1.8 / longest) if several else 1.0 for q in lines]
    tall = [min(1.32, (v * longest / len(q)) ** 0.5) if several else 1.0 if i == 0 else 0.9 for i, (q, v) in enumerate(zip(lines, wide))]
    if several:
        mid_ = [0.0]
        for a, b in zip(tall, tall[1:]):
            mid_.append(mid_[-1] + 0.605 * hh * (a + b))
        mid_ = [q - (mid_[0] + mid_[-1]) / 2 for q in mid_]
    else:
        mid_ = [(i - (len(lines) - 1) / 2) * hh * 1.12 for i in range(len(lines))]
    for i, q in enumerate(lines):
        y = mid_[i]
        s = span * wide[i] if several else span * min(1.0, max(0.5, len(q) * (2 if mirror else 1) / longest * (1.0 if i == 0 else 0.92)) + (0.08 if i == 0 else 0))
        spots.append(_word(rng, k, q, look, y, hh * tall[i], s, mirror, R, seen, prof, i == 0, i == len(lines) - 1, vary))
    w0 = spots[0][0][3]
    first, last = spots[0], spots[-1]
    # long horns from the tops of the first line and the feet of the last one
    for S, up in ((first, -1), (last, 1)):
        for _x, _t, _b, w, u, tops, feet, _e in S:
            foot = tops if up < 0 else feet
            for _ in range(rng.choice([1, 2, 2]) if look not in ("blade", "flame") else 1):
                L = wings * (max(1.5, horns * 2.1) if look == "flame" else max(1.0, horns) if look == "web" else horns) * (hh * rng.uniform(0.18, 0.4)) * (0.55 + 0.85 * abs(u) if up < 0 else 1.15 - 0.5 * abs(u))
                x, y = rng.choice(foot)
                R += _thorn(k, x, y, up * math.pi / 2 + (0.5 * u + rng.uniform(-0.3, 0.3)) * -up, L, w * rng.uniform(0.5, 0.8), rng.uniform(-0.8, 0.8), 0.6)[0]
            if look == "roots" and horns > 0.5:
                for _ in range(3):
                    x, y = rng.choice(foot)
                    _antler(k, rng, x, y, up * math.pi / 2 + rng.uniform(-0.6, 0.6), wings ** 0.7 * hh * rng.uniform(0.2, 0.42), w * 0.42, 2, R)
    def hold(z, y):
        """The outermost point of the letters on side z near the height y."""
        c = [q for q in seen if abs(q[1] - y) < 0.12 * hh] or seen
        q = max(c, key=lambda q: q[0] * z)
        return q[0], q[1]
    sides = (1,) if mirror else (1, -1)
    if look in ("web", "flame", "hair", "cells"):
        wingy = "own"
        yt, yb = min(q[1] for q in seen), max(q[1] for q in seen)
        full = yb - yt
    if look in ("web", "flame"):                                              # scythes that swing up, out and down
        n = rng.choice([6, 7, 8, 9]) if look == "web" else rng.choice([4, 5, 6])
        plan = []
        for q in range(n):
            v = (q + 0.3) / n
            a = (-1.05 + 2.1 * v if look == "web" else -1.25 + 2.5 * v) + rng.uniform(-0.12, 0.12)
            L = wings * hh * (rng.uniform(0.85, 1.15) * (1.35 if q in (0, n - 1) else 1.0) if look == "web" else rng.uniform(0.6, 0.95) * (1.5 if q in (0, n - 1) else 1.0))
            plan.append((v, a, L, (-1 if v < 0.5 else 1) * (rng.uniform(0.3, 0.9) if look == "web" else rng.uniform(1.0, 1.9))))
        for z in sides:
            tips = []
            for v, a, L, cu in plan:
                x, y = hold(z, yt + v * full)
                x -= 0.25 * w0 * z
                P, (x1, y1, a1) = _thorn(k, x, y, a if z > 0 else math.pi - a, L, w0 * (0.8 if look == "web" else 1.15), cu * z, 0.7)
                R += P
                tips.append((x, y, x1, y1))
                if look == "flame":                                           # a smaller tongue beside each
                    R += _thorn(k, x + 0.2 * (x1 - x), y + 0.2 * (y1 - y), (a if z > 0 else math.pi - a) + 0.5 * z * (1 if v < 0.5 else -1), L * 0.55, w0 * 0.6, -cu * z * 1.2, 0.6)[0]
                else:
                    for t in (0.35, 0.6):
                        R += _thorn(k, x + t * (x1 - x), y + t * (y1 - y), (a if z > 0 else math.pi - a) + rng.choice([-1, 1]) * 0.9, L * 0.22, w0 * 0.35, 0.4, 0.8)[0]
            if look == "web":                                                 # cobwebs between them
                thr = 0.0012 + 0.0012 * hh
                for (ax, ay, bx, by), (cx, cy, dx, dy) in zip(tips, tips[1:]):
                    for t in (0.97, 0.76, 0.55):
                        p, q = (ax + (bx - ax) * t, ay + (by - ay) * t), (cx + (dx - cx) * t, cy + (dy - cy) * t)
                        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
                        s_ = 0.3 * math.dist(p, q)                            # sags towards the letters
                        l_ = math.hypot(mx - cx, my - cy) or 1
                        mx, my = mx - (mx - (ax + cx) / 2) / l_ * s_, my - (my - (ay + cy) / 2) / l_ * s_
                        R += pen(k, [((1 - u) ** 2 * p[0] + 2 * u * (1 - u) * mx + u * u * q[0], (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * my + u * u * q[1]) for u in (i / 12 for i in range(13))], thr * rng.uniform(0.7, 1.3))
                    e = 0.5
                    R += pen(k, [((ax + cx) / 2, (ay + cy) / 2), ((ax + (bx - ax) * e + cx + (dx - cx) * e) / 2, (ay + (by - ay) * e + cy + (dy - cy) * e) / 2)], thr)
        if look == "web":
            for _ in range(26):                                               # and through the letters
                p, q = rng.choice(seen), rng.choice(seen)
                if 0.12 * hh < math.dist(p[:2], q[:2]) < 0.75 * hh:
                    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.12 * hh
                    R += pen(k, [((1 - u) ** 2 * p[0] + 2 * u * (1 - u) * mx + u * u * q[0], (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * my + u * u * q[1]) for u in (i / 10 for i in range(11))], 0.0022)
    if look == "hair":                                                        # hairs stand off in every direction
        my = (yt + yb) / 2
        for _ in range(230 if word else 150):
            x, y, r, a = rng.choice(seen)
            o = math.atan2((y - my) * 2.6 / max(0.2, full), x * 1.5 + rng.uniform(-0.1, 0.1))
            far = min(1.0, math.hypot(x / span, (y - my) / full * 1.6))
            R += _thorn(k, x, y, o + rng.gauss(0, 0.4), dial("spikes") * hh * rng.uniform(0.14, 0.36) * (0.5 + 2.1 * far * rng.random() ** 2), w0 * rng.uniform(0.1, 0.26), rng.uniform(-0.9, 0.9), 0.8)[0]
    if look == "cells":                                                       # flesh between the letters, eaten into round holes
        for z in sides:
            for v, a, L, cu in ((0.05, -1.0, 0.7, -1.1), (0.2, -0.5, 0.5, 0.9), (0.42, 0.0, 0.42, -1.0), (0.62, 0.25, 0.42, 1.0), (0.8, 0.5, 0.6, 1.0), (0.97, 0.75, 1.25, 1.2)):
                x, y = hold(z, yt + v * full)
                R += _thorn(k, x - 0.2 * w0 * z, y, (a if z > 0 else math.pi - a), wings * hh * L * rng.uniform(0.8, 1.25), w0 * 1.3, cu * z, 0.8)[0]
        L_ = _union(R)
        g = (0.085 if word else 0.13) * hh * k.U
        B = _round(L_, g, -g)
        L2 = _round(L_, (0.02 if word else 0.008) * hh * k.U)
        gap = (0.088 if word else 0.1) * hh
        S_ = []
        for _ in range(9000):
            x, y = rng.uniform(-span * 1.1 if not mirror else -0.05, span * 1.1), rng.uniform(yt - 0.1 * hh, yb + 0.1 * hh)
            q = gap * rng.uniform(0.8, 1.6)
            if all((x - a) ** 2 + (y - b) ** 2 > (0.5 * (q + c)) ** 2 * 1.35 for a, b, c in S_):
                S_.append((x, y, q))
        D = []
        for x, y, q in S_:
            C = [(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)]
            for a, b, c in S_:
                d = math.hypot(a - x, b - y)
                if 0 < d < 2.4 * q:                                           # its share of the room
                    nx, ny = (a - x) / d, (b - y) / d
                    o = d * q / (q + c)
                    N = []
                    for i in range(len(C)):
                        p, s_ = C[i - 1], C[i]
                        e0, e1 = (p[0] - x) * nx + (p[1] - y) * ny - o, (s_[0] - x) * nx + (s_[1] - y) * ny - o
                        if (e0 <= 0) != (e1 <= 0):
                            t = e0 / (e0 - e1)
                            N.append((p[0] + (s_[0] - p[0]) * t, p[1] + (s_[1] - p[1]) * t))
                        if e1 <= 0:
                            N.append(s_)
                    C = N
                    if len(C) < 3:
                        break
            if len(C) > 2:
                D += k.poly(C)
        D = [r if pc.Orientation(r) else r[::-1] for r in D]
        s_ = 0.012 * hh * k.U
        hol = []
        for r in D:
            q_ = 0.3 * math.sqrt(abs(pc.Area(r))) / SC
            hol += _round([r], -s_ * 1.3 - q_, q_)
        hol = _round(_clip(hol, L2, SUB), -s_ * 0.7, s_ * 0.7)
        R += B
        eaten = hol
    # the wings: the same on both sides
    for S, up in ((first, -1), (last, 1)):
        _x, t, b, w = S[-1][:4]
        near = lambda y, z: max([q[0] * z for q in seen if abs(q[1] - y) < 0.06 * hh] or [S[-1][7]]) - 0.2 * w      # the outermost stroke at a height
        x0 = 2 * k.cx * SC
        n = {"slam": 4, "roots": 4, "drip": 2, "barbed": 4, "blade": 3}.get(look, 0)
        if wingy != "horns":
            n = 0
            if (wingy == "sweep" and up > 0) or (wingy == "bat" and up < 0):
                g1, g2, g3, g4 = rng.uniform(0.15, 0.5), rng.uniform(0.7, 1.1), rng.uniform(1.0, 1.9), rng.uniform(0.85, 1.25)
                for z in ((1,) if mirror else (1, -1)):
                    xe, y = hold(z, b - 0.18 * hh if up > 0 else t + 0.3 * (b - t))
                    xe -= 0.2 * w * z
                    if wingy == "sweep":                                      # long blades under everything
                        for da, zl, zw in ((g1, g2, 1.3), (g1 + 0.55, g2 * 0.55, 0.9)):
                            R += _thorn(k, xe, y, da if z > 0 else math.pi - da, wings * hh * zl, w * zw, -g3 * z, 0.6)[0]
                    else:
                        S_, l_ = _bat(k, rng, hold, z, t, b, wings * hh * g4 * (1.15 if several else 0.95) + 0.01, w)
                        R += S_
                        cuts += l_
        for q in range(n):
            y = t + (b - t) * (q + 0.5) / n
            a = -0.95 + 1.7 * q / max(1, n - 1) + rng.uniform(-0.2, 0.2)
            if up > 0:
                a += 0.35
            ws, xe = [], near(y, 1) + 1.4 * w
            L = wings * hh * rng.uniform(0.45, 0.85) * (1.15 if q == 0 else 0.85)
            if look == "roots":
                _antler(k, rng, xe - 1.4 * w, y, a, L, w * 0.7, 2, ws)
            else:
                P, (x1, y1, a1) = _thorn(k, xe - 1.4 * w, y, a, L, w * 1.05, rng.choice([-1, 1]) * rng.uniform(0.5, 1.5), 0.6)
                ws += P
                for z in range(2 if look not in ("blade", "flame") else 1):
                    f = 0.35 + 0.3 * z
                    ws += _thorn(k, xe - 1.4 * w + (x1 - xe + 1.4 * w) * f, y + (y1 - y) * f, a + (a1 - a) * f + rng.choice([-1, 1]) * rng.uniform(0.6, 1.1), L * rng.uniform(0.3, 0.5), w * 0.42, rng.uniform(-1, 1), 0.7)[0]
            R += ws
            if not mirror:                                                    # the same wing on the other side, moved to where that side's letter ends
                dx = int((near(y, -1) - near(y, 1)) * k.U * SC)
                R += [[(int(x0 - u_) - dx, v_) for u_, v_ in r][::-1] for r in ws]
    # a spine through the middle
    yb, yt = max(q[2] for q in last), min(q[1] for q in first)
    c0 = min(abs(q[0]) for q in seen) + 1.2 * w0
    mid = [q[1] for q in seen if abs(q[0]) <= c0]
    cb, ct = max(mid) + 0.6 * w0, min(mid) - 0.6 * w0                         # it grows out of the letters, never beside them
    R += _thorn(k, 0, cb - w0, math.pi / 2, (0.3 + 0.7 * wings) * hh * rng.uniform(0.5, 0.95), w0 * 1.0, 0, 0.5)[0]
    if rng.random() < 0.6:
        R += _thorn(k, 0, ct + w0, -math.pi / 2, hh * rng.uniform(0.3, 0.6), w0 * 0.9, 0, 0.5)[0]
    if look == "barbed":                                                      # wire that crosses the letters
        for q in range(rng.choice([1, 2])):
            y1, bow = (yt + yb) / 2 + rng.uniform(-0.2, 0.3) * (yb - yt), rng.uniform(-0.3, 0.3) * hh
            wire = [(span * 1.12 * (2 * i / 60 - 1), y1 + bow * math.cos(math.pi * (i / 60 - 0.5)) * 1.0) for i in range(61)]
            R += pen(k, wire, w0 * 0.17)
            for i in range(2, 60, 3):
                x, y = wire[i]
                for z in (-1, 1):
                    R += _thorn(k, x, y, z * 1.25 + rng.uniform(-0.2, 0.2), w0 * 0.85, w0 * 0.22, 0)[0] + _thorn(k, x, y, math.pi - z * 1.25, w0 * 0.85, w0 * 0.22, 0)[0]
    U = _union(R)
    if eaten:
        U = _clip(U, eaten, SUB)
    if mirror:
        half = _clip(U, k.poly([(0, -3), (3, -3), (3, 3), (0, 3)]), AND)
        x0 = 2 * k.cx * SC
        U = _join(half + [[(int(x0 - x), y) for x, y in r][::-1] for r in half])
    # flesh grows in the corners where strokes and thorns meet
    e = web * min(hh, 0.36 if word else 0.5) / 0.4 * k.U
    U = _round(U, e, -e)
    if cuts:                                                                  # only now, or the flesh would close them again
        U = _clip(U, _union(cuts + ([[(int(2 * k.cx * SC - x), y) for x, y in r][::-1] for r in cuts] if mirror else [])), SUB)
    if look == "slam":                                                        # eaten through with holes
        D = []
        for x, y, r, a in rng.sample(seen, min(len(seen), int(len(seen) * (0.05 if word else 0.09)))):
            q = r * rng.uniform(0.22, 0.5)
            for z in ((-1, 1) if mirror else (1,)):
                D += k.ell(x * z, y, q * rng.uniform(0.7, 1.7), q * 0.8, rot=(a if z > 0 else math.pi - a) + rng.uniform(-0.4, 0.4), a0=0.0)
        U = _clip(U, _union(D), SUB)
    drips = dial("drips")
    if (look == "drip" or rng.random() < (0.6 if look == "web" else 0.25) or drips > 1.15) and drips > 0.05:                                 # drops hang from the lowest edges
        pts = [(x / SC / k.U - k.cx / k.U, y / SC / k.U - k.cy / k.U, r[i - 1], r[(i + 1) % len(r)]) for r in U for i, (x, y) in enumerate(r)]
        low = [(x, y) for x, y, p, q in pts if p[1] / SC / k.U - k.cy / k.U < y - 1e-5 and q[1] / SC / k.U - k.cy / k.U < y - 1e-5]
        low = [q for q in low if q[1] > (yt + yb) / 2 - hh * 0.1] or low
        D = []
        for x, y in rng.sample(low, min(len(low), int((60 if look == "drip" else 22) * drips))):
            L = drips ** 0.6 * hh * rng.uniform(0.06, 0.4 if look == "drip" else 0.2) * (0.6 + 0.8 * rng.random())
            w = w0 * rng.uniform(0.1, 0.24)
            for z in ((-1, 1) if mirror else (1,)):
                D += _thorn(k, x * z, y - w, math.pi / 2, L, w, 0, 1.6)[0]
                if rng.random() < 0.3 and look == "drip":
                    D += k.ell(x * z, y + L * 1.12, w * 0.45, w * 0.8)
        U = _join(U + _union(D))
        U = _round(U, e * 0.35, -e * 0.35)
    U = _round(U, -0.0007 * k.U, 0.0007 * k.U)  # dust and hairlines go
    U = [r for r in U if abs(pc.Area(r)) > (0.0022 * k.U * SC) ** 2]
    if look != "drip":                                                        # nothing floats beside the logo
        big = max(pc.Area(r) for r in U)
        U = [r for r in U if pc.Area(r) < 0 or pc.Area(r) > 0.012 * big]
        U = pc.SimplifyPolygons(U, pc.PFT_POSITIVE)
    xs, ys = [x / SC for r in U for x, _ in r], [y / SC for r in U for _, y in r]
    f = min(0.88 * W / (max(xs) - min(xs)), 0.84 * H / (max(ys) - min(ys))) * metalfin.size()    # to the size of the page
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    U = _clip([[(int((W / 2 + (x / SC - cx) * f) * SC), int((H / 2 + (y / SC - cy) * f) * SC)) for x, y in r] for r in U], page, AND)
    k.frame(0, 0, m, page)
    ink(inkr, doc, k, U, tone, bg, page, W, H)
    what = {"slam": ("Dense Thorny", "Brutal"), "roots": ("Branching Roots", "Atmospheric"), "drip": ("Dripping", "Gory Horror Style"), "barbed": ("Barbed Wire", "Hardcore"), "blade": ("Sharp Curved", "Gothic"), "web": ("Cobweb And Scythe", "Dark"), "flame": ("Flowing Flame", "Occult Style"), "hair": ("Scratched Hairy", "Raw"), "cells": ("Perforated Flesh", "Goregrind")}[look]
    tags = ["metal", "death metal", "black metal", "grindcore", "band name", "spikes", "thorns", "gothic", "tattoo", "horror", "dark", "merch", "lettering"]
    if word:
        nice = word.title()
        title = f"{nice} In {what[0]} Extreme Metal Lettering, {what[1]} Death Metal And Grindcore Style Lettering, Spiky Gothic Band Typography"
        return doc, _out("metal_" + look, f"{nice} Metal Lettering", title, [f"{nice} Metal Lettering", "Spiky Band Lettering", "Grindcore Typography"], f"The word {nice} in thorny lettering in the manner of extreme metal band logos.", tags + ["typography", word.lower()], tone, bg)
    title = f"{what[0]} Extreme Metal Emblem, Symmetrical Illegible Ornament, {what[1]} Death Metal And Grindcore Aesthetic, Gothic Tattoo And Merch Design"
    return doc, _out("metal_" + look, "Metal Emblem", title, ["Extreme Metal Emblem", "Spiky Symmetrical Ornament", "Gothic Horned Symbol"], "A mirrored tangle of strokes and thorns in the manner of extreme metal logos, without any readable name.", tags + ["emblem", "symmetry", "ornament"], tone, bg)


from . import metal2 as _metal2  # noqa: E402
STYLES = {"metal_slam": "Brutal and thorny (grindcore)", "metal_roots": "Roots and branches (black metal)", "metal_drip": "Dripping (death metal)", "metal_barbed": "Barbed wire (hardcore)", "metal_blade": "Curved blades (easy to read)",
          "metal_web": "Scythes and cobwebs (deathcore)", "metal_flame": "Flowing flames (occult)", "metal_hair": "Scratches and hairs (raw black metal)", "metal_cells": "Flesh full of holes (goregrind)"}
GENERATORS = {k: (lambda rng, W, H, pal=None, look=k[6:]: _metal(rng, W, H, look)) for k in STYLES if k[6:] in LOOK}
STYLES.update(_metal2.STYLES)
GENERATORS.update(_metal2.GENERATORS)
from . import geoart92 as _g92  # noqa: E402  the same in colours that run
STYLES.update(_g92.STYLES)
GENERATORS.update(_g92.GENERATORS)
from . import geoart98 as _g98  # noqa: E402  and seen through glass marbles
STYLES.update(_g98.STYLES)
GENERATORS.update(_g98.GENERATORS)
from . import geoart99 as _g99  # noqa: E402  dithered eyeballs
STYLES.update(_g99.STYLES)
GENERATORS.update(_g99.GENERATORS)

from . import geoart100 as _g100  # noqa: E402  in coarse pixels
STYLES.update(_g100.METAL)
GENERATORS.update(_g100.METALS)
from . import geoart104 as _g104  # noqa: E402  part of the lava
STYLES.update(_g104.METAL)
GENERATORS.update(_g104.METALS)
from . import geoart103 as _g103  # noqa: E402  before a fractal tunnel
STYLES.update(_g103.METAL)
GENERATORS.update(_g103.METALS)
from . import volt as _volt  # noqa: E402  made of lightning
STYLES.update(_volt.METAL)
GENERATORS.update(_volt.METALS)
from . import blaze as _blaze  # noqa: E402  made of fire
STYLES.update(_blaze.METAL)
GENERATORS.update(_blaze.METALS)
from . import metalholo as _holo  # noqa: E402  of foil
STYLES.update(_holo.STYLES)
GENERATORS.update(_holo.GENERATORS)


from .sway import SOLID as _SOLID  # noqa: E402


def _pressed(make, name):
    """A plain logo with the effects a user has chosen (vsg/press.py)."""
    def design(rng, W, H, pal=None):
        from . import press
        seed = rng.getstate()
        if name in _SOLID and params.get().bling_on != "none" and not metalfin.CATCH and not anim.INSIDE.get():      # the same shape, set with stones
            from . import bling
            metalfin.CATCH.append([])
            try:
                doc, inf = make(rng, W, H, pal)
            finally:
                got = metalfin.CATCH.pop()
            U = got[-1] if got else [q for n, L in doc.layers if n == "Logo" for s in L if s.fill for q in pc.SimplifyPolygons(
                [[(int(x * SC), int(y * SC)) for x, y in r] for r in subpaths(s.path) if len(r) > 2], pc.PFT_EVENODD if s.evenodd else pc.PFT_NONZERO)]
            out = bling.set_stones(random.Random(repr(seed[1][:9])), W, H, U, inf)
            if out:
                return out
            rng.setstate(seed)
        doc, inf = make(rng, W, H, pal)
        if press.wanted() and not metalfin.CATCH and not anim.INSIDE.get():
            fx = press.plan(seed, True)
            if fx["page"] in press.FOILED:                                    # (letters have to be read on it)
                fx = dict(fx, page=press.iris.behind(fx["page"], fx["logo"], luminance(doc.background) < 0.5))
            far = {id(q) for q in getattr(doc, "back", ())} if fx["logo"] in press.FOILED else ()      # (a glow behind the letters is no letter)
            logo = [(n, L) for n, L in doc.layers if n == "Logo"]
            G = [q for _n, L in logo for s in L if s.fill and id(s) not in far for q in pc.SimplifyPolygons([[(int(x * SC), int(y * SC)) for x, y in r] for r in subpaths(s.path) if len(r) > 2],
                                                                                      pc.PFT_EVENODD if s.evenodd else pc.PFT_NONZERO)]
            if fx["page"] != "none":                                          # the page goes on under the letters: they may be turned in a video
                back = Doc(W, H, doc.background)
                for n, L in doc.layers:
                    if n != "Logo":
                        back.layer(n).extend(L)
                from .export import render
                all_ = np.asarray(render(doc, round(max(W, H) / min(W, H) * 1080)).convert("RGB")) if fx["page"] == "mosh" else None      # what melts there are the letters
                press.vector(back, dict(fx, logo=fx["page"]), [], [], ("Behind",) * 3, img=all_)
                doc.layers[:] = [(n, L) for n, L in back.layers if n == "Behind"] + logo
            if G and fx["logo"] != "none":
                press.vector(doc, dict(fx, page="none"), _union(G), [], ("Behind", "Logo", "Logo"))
                doc.layers.sort(key=lambda q: 0 if q[0] == "Behind" else 1 if q[0].startswith("Plate") else 2)
        if params.get().fx_bare == "logo" and not metalfin.CATCH and not anim.INSIDE.get():
            back = {id(q) for q in getattr(doc, "back", [])}
            doc.layers[:] = [(n, L if n == "Behind" else [q for q in L if id(q) in back]) for n, L in doc.layers]
        return doc, inf
    return design


for _k in list(GENERATORS):
    if _k.startswith("metal_"):
        GENERATORS[_k] = _pressed(GENERATORS[_k], _k)
