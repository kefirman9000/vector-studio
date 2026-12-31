"""More things that hover round the bling lettering: goblets and bottles, watches, crowns, bags of money, ice, and heavy drops of syrup. Each draws itself the way
things.py does: (P, x, y, r, t, own, C, turns, finish) adds [(rings, colour)] to P, the lowest first. t: the moment, 0..1, all of it comes back to where it was."""
import math
import random

from . import things as T
from .core import mix

TAU = math.tau
KINDS = {"goblet": "Jeweled goblets", "bottle": "Gold bottles", "watch": "Iced out watches", "crown3": "Crowns", "sack": "Bags of money", "ice": "Ice cubes", "gob": "Drops of syrup"}


def _tone(ramp, v):
    v = max(0.0, min(0.999, v)) * (len(ramp) - 1)
    return mix(ramp[int(v)], ramp[int(v) + 1], v - int(v))


def _metal(a, lie):
    """How light round metal is at the angle a (-90..90 degrees) round it: a bright band, a dark one beside it, a lit edge."""
    v = 0.30 + 0.30 * math.cos(1.15 * (a + 0.55)) + 0.30 * math.sin(5.2 * a + 0.5 * lie) * math.cos(a) + 0.13 * math.sin(11 * a - 1.4 * lie) * math.cos(a)
    v -= 0.42 * math.exp(-((a - 0.42 - 0.12 * math.sin(lie)) / 0.17) ** 2)                 # what is dark in the room shows in it
    return v + 0.35 * math.exp(-((a + 0.62 - 0.10 * math.sin(lie)) / 0.10) ** 2) + 0.22 * math.exp(-((a - 1.18) / 0.12) ** 2)


class Lathe:
    """Something round about its axis. (u, v): across, and down its axis; tip: how much from above we see it."""

    def __init__(o, P, x, y, r, roll, tip):
        o.P, o.x, o.y, o.r, o.c, o.s, o.tip, o.cp = P, x, y, r, math.cos(roll), math.sin(roll), math.sin(tip), math.cos(tip)

    def at(o, a, w, v):
        """The place at the angle a round it (0 is towards us), w from its axis, v down it."""
        X, Y = w * math.sin(a), v * o.cp + w * math.cos(a) * o.tip
        return o.x + o.r * (X * o.c - Y * o.s), o.y + o.r * (X * o.s + Y * o.c)

    def put(o, R, c):
        o.P.append((R, c))

    def body(o, prof, tone, n=30, a0=-math.pi / 2, a1=math.pi / 2):
        """prof: [(v, w)] from above to below. tone(angle, v): its colour."""
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            b += 0.012 if i < n - 1 else 0
            o.put([[o.at(a, w, v) for v, w in prof] + [o.at(b, w, v) for v, w in prof[::-1]]], tone((a + b) / 2))

    def round(o, w, v, c, n=44):
        o.put([[o.at(TAU * i / n, w, v) for i in range(n)]], c)

    def line(o, prof, d, c):
        """A thin edge round all of it."""
        W = [(v, w + d) for v, w in prof]
        top, low = W[0], W[-1]
        L = [o.at(-math.pi / 2, w, v) for v, w in W] + [o.at(-math.pi / 2 + math.pi * i / 16, low[1], low[0] + 0.6 * d) for i in range(17)] + [o.at(math.pi / 2, w, v) for v, w in W[::-1]]
        o.put([L + [o.at(math.pi / 2 + math.pi * i / 16, top[1], top[0] - 0.6 * d) for i in range(17)]], c)

    def stones(o, v, w, q, turn, C, n=None, own=0):
        """A row of stones round it, q the size of one."""
        n = n or max(6, int(TAU * w / (2.15 * q)))
        by = [{}, {}, {}]
        for i in range(n):
            a = (TAU * i / n + turn + math.pi) % TAU - math.pi
            if abs(a) > 1.45:
                continue
            f, (cx, cy) = max(0.16, math.cos(a)), o.at(a, w * 1.01, v)
            j = 0.5 + 0.42 * math.sin(6 * a + 2.4 * i + own)
            for k, (s, m) in enumerate(((1.0, 0.10), (0.80, 0.25 + 0.55 * j), (0.42, 0.55 + 0.45 * j))):
                d = -0.10 * q * k
                L = []
                for e in range(10):
                    p, z = (q * s * math.cos(TAU * e / 10) + d) * f, q * s * math.sin(TAU * e / 10) + d
                    L.append((cx + o.r * (p * o.c - z * o.s), cy + o.r * (p * o.s + z * o.c)))
                by[k].setdefault(_tone(C, round(m * 8) / 8), []).append(L)
        for q_ in by:
            for c, R in q_.items():
                o.put(R, c)


def _way(own, t, turns, much=0.16):
    g = random.Random(own)
    a, b, c = g.uniform(0, TAU), g.uniform(0, TAU), g.uniform(-0.30, 0.30)
    w = TAU * turns * t
    return c + much * math.sin(w + a), 0.24 + 0.12 * math.sin(w + b), w + a                 # how it leans, how much from above, how far it has turned


def _ramp(finish, own):
    return T.STEEL if finish == "chrome" or finish == "stones" and own % 3 == 0 else T.GOLD


def goblet(P, x, y, r, t, own, C, turns, finish=None):
    roll, tip, turn = _way(own, t, turns)
    ramp = _ramp(finish, own)
    o = Lathe(P, x, y, r, roll, tip)
    prof = [(-0.92, 0.55), (-0.86, 0.565), (-0.55, 0.57), (-0.30, 0.51), (-0.10, 0.36), (0.02, 0.18), (0.07, 0.11), (0.12, 0.11), (0.17, 0.19), (0.23, 0.20), (0.29, 0.12), (0.36, 0.085), (0.58, 0.085), (0.70, 0.13), (0.78, 0.30), (0.83, 0.46), (0.91, 0.48)]
    lie = 1.3 * math.sin(turn) + own % 5
    o.line(prof, 0.014, ramp[0])
    o.body(prof, lambda a: _tone(ramp[1:7], _metal(a, lie)), 40)
    ring = lambda v0, w0, v1, w1, up: o.body([(v0, w0), (v1, w1)], lambda a: _tone(ramp[1:7], _metal(a, lie) + up), 20)
    ring(-0.79, 0.575, -0.76, 0.575, 0.30)
    ring(-0.44, 0.555, -0.41, 0.548, 0.30)
    ring(0.80, 0.375, 0.83, 0.47, 0.22)
    drink = C if own % 3 == 0 else ["#1E0546", "#3C0E86", "#5E1FB4", "#8B45E0", "#C79BFF", "#FFFFFF"]
    o.round(0.55, -0.92, ramp[5])
    o.round(0.515, -0.92, ramp[1])
    rim = [o.at(TAU * i / 44, 0.515, -0.92) for i in range(44)]
    from .drank import _clip
    for q, c in ((0.505, drink[1]), (0.44, drink[2]), (0.33, drink[3])):      # (it stays level while the cup leans)
        R = _clip([(a, b + 0.05 * r * math.sin(roll) * math.cos(TAU * i / 44)) for i, (a, b) in enumerate(o.at(TAU * i / 44, q, -0.86) for i in range(44))], rim)
        if R:
            P.append((R, c))
    o.stones(-0.60, 0.572, 0.098, turn, C, own=own)
    o.stones(0.20, 0.20, 0.052, -turn, T_CLEAR, own=own)
    o.stones(0.87, 0.475, 0.042, turn, T_CLEAR, own=own)
    if finish == "stones":
        o.stones(-0.28, 0.50, 0.050, turn * 1.0, T_CLEAR, own=own)
        o.stones(-0.16, 0.41, 0.045, turn * 1.0, C, own=own)
    X, Y = o.at(-0.75, 0.55, -0.90)
    T._flare(P, X, Y, 0.26 * r * (0.7 + 0.3 * math.sin(TAU * 2 * turns * t + own)))


T_CLEAR = ["#39424F", "#76828F", "#A9B4C0", "#D2DBE4", "#EDF3F8", "#FFFFFF"]


def bottle(P, x, y, r, t, own, C, turns, finish=None):
    roll, tip, turn = _way(own, t, turns, 0.20)
    ramp = _ramp(finish, own)
    glass = ramp if own % 2 else ["#010402", "#04140B", "#0A2A18", "#14502E", "#3E9A66", "#B9F2D0", "#FFFFFF"]
    o = Lathe(P, x, y, r, roll, 0.6 * tip)
    lie = 1.3 * math.sin(turn) + own % 5
    prof = [(-0.99, 0.088), (-0.96, 0.105), (-0.90, 0.108), (-0.885, 0.088), (-0.50, 0.105), (-0.36, 0.145), (-0.20, 0.235), (-0.06, 0.300), (0.08, 0.322), (0.90, 0.322), (0.965, 0.290)]
    o.line(prof, 0.010, glass[0])
    o.body(prof, lambda a: _tone(glass[1:7], _metal(a, lie) - (0.0 if own % 2 else 0.12)), 40)
    o.body(prof[:6] + [(-0.31, 0.168)], lambda a: _tone(ramp[1:7], _metal(a, lie + 1.0) + 0.06), 20)                       # the foil round its neck
    o.body([(-0.335, 0.156), (-0.31, 0.170)], lambda a: ramp[6], 12)
    o.body([(-0.885, 0.094), (-0.865, 0.094)], lambda a: ramp[1], 10)
    face = 0.35 * math.sin(turn)
    patch = lambda a0, a1, v0, v1, c, w=0.325: o.put([[o.at(face + a0 + (a1 - a0) * i / 12, w, v0) for i in range(13)] + [o.at(face + a1 - (a1 - a0) * i / 12, w, v1) for i in range(13)]], c)
    a1 = 1.02
    paper = "#0B0B10" if own % 2 else "#F4ECD8"
    patch(-a1, a1, 0.13, 0.76, ramp[2])
    patch(-a1 + 0.05, a1 - 0.05, 0.15, 0.74, ramp[5])
    patch(-a1 + 0.09, a1 - 0.09, 0.17, 0.72, paper)
    kind = ("crown", "star", "dollar", "skull")[own % 4]
    S = [[o.at(face + 0.62 * a, 0.327, 0.37 + 0.165 * b) for a, b in q] for q in T._sign(kind)[1]]
    P.append((S, ramp[3] if own % 2 else ramp[2]))
    for v, w in ((0.575, 0.62), (0.625, 0.44), (0.665, 0.52)):
        patch(-w, w, v, v + 0.017, ramp[3] if own % 2 else ramp[2], 0.327)
    if finish == "stones":
        o.stones(0.045, 0.318, 0.034, turn, T_CLEAR, own=own)
        o.stones(0.845, 0.324, 0.034, turn, T_CLEAR, own=own)
    X, Y = o.at(-0.7, 0.31, 0.02)
    T._flare(P, X, Y, 0.24 * r * (0.7 + 0.3 * math.sin(TAU * 2 * turns * t + own)))


def watch(P, x, y, r, t, own, C, turns, finish=None):
    ramp = _ramp(finish, own)
    way = T._sway(own, t, turns, 0.50)
    lie = 2.2 * math.sin(way[0]) + own % 5
    strap, art = [], []
    for s in (-1, 1):                                                         # its band: rows of three links
        for i in range(5):
            v0, w = 0.45 + 0.112 * i, 0.315 - 0.018 * i
            strap.append([(-w, s * v0), (w, s * v0), (w - 0.012, s * (v0 + 0.104)), (-w + 0.012, s * (v0 + 0.104))])
            for j, (a, b) in enumerate(((-1.0, -0.42), (-0.38, 0.38), (0.42, 1.0))):
                v = 0.55 + 0.32 * math.sin(2.2 * j + 0.8 * i + lie) + (0.10 if j == 1 else 0)
                box = lambda e, c: art.append(([[(a * w + e, s * (v0 + e)), (b * w - e, s * (v0 + e)), (b * w - e, s * (v0 + 0.104 - e)), (a * w + e, s * (v0 + 0.104 - e))]], c))
                box(0.0, ramp[1])
                box(0.010, _tone(ramp[2:7], v))
                box(0.030, _tone(ramp[1:6], v - 0.06))
                if finish == "stones":
                    for k in range(3 if j == 1 else 2):
                        cx, q = (a + (b - a) * (k + 0.5) / (3 if j == 1 else 2)) * w, 0.026
                        m = 0.5 + 0.45 * math.sin(5 * lie + 9 * cx + 3 * i)
                        art += [([T._round(q * 1.15, 9, cx, s * (v0 + 0.052))], T_CLEAR[0]), ([T._round(q, 9, cx, s * (v0 + 0.052))], _tone(T_CLEAR[1:], m)), ([T._round(0.45 * q, 7, cx - 0.2 * q, s * (v0 + 0.052) - 0.2 * q)], T_CLEAR[5])]
    T._plate(P, x, y, r, way, strap, art, 0.045, ramp, 0.030)
    knob = [T._rect(0.045, 0.060, 0.015, 0.60, 0.0), T._rect(0.030, 0.035, 0.01, 0.57, -0.24), T._rect(0.030, 0.035, 0.01, 0.57, 0.24)]
    T._plate(P, x, y, r, way, knob, [(knob, ramp[4])], 0.05, ramp, 0.030)
    art = [([T._round(0.57, 60)], ramp[5]), ([T._round(0.545, 60)], ramp[2])]
    n = 26
    for s, d in ((1.0, 0), (0.80, 1), (0.42, 2)):                             # a ring of stones round the glass
        by = {}
        for i in range(n):
            a, m = TAU * i / n, 0.5 + 0.42 * math.sin(3 * lie + 2.4 * i)
            q = 0.0605
            c = (T_CLEAR[0], _tone(T_CLEAR[1:], m), T_CLEAR[5 if m > 0.35 else 4])[d]
            by.setdefault(c, []).append(T._round(q * s, 10, 0.483 * math.cos(a) - 0.010 * d, 0.483 * math.sin(a) - 0.010 * d))
        art += [(R, c) for c, R in by.items()]
    dial = C if own % 2 else ["#050608", "#101218", "#1E212B", "#343947", "#747C90", "#FFFFFF"]
    art += [([T._round(0.418, 50)], ramp[4]), ([T._round(0.400, 50)], dial[1])]
    art += [([[(0, 0)] + [(0.40 * math.cos(b0 + 0.09 * j + lie * 0.5), 0.40 * math.sin(b0 + 0.09 * j + lie * 0.5)) for j in range(12)]], dial[2]) for b0 in (-2.6, 0.5)]
    for i in range(12):
        a = TAU * i / 12
        c, s, l, w = math.cos(a), math.sin(a), 0.052 if i % 3 else 0.082, 0.011 if i % 3 else 0.019
        art.append(([[(0.375 * c - w * s, 0.375 * s + w * c), (0.375 * c + w * s, 0.375 * s - w * c), ((0.375 - l) * c + w * s, (0.375 - l) * s - w * c), ((0.375 - l) * c - w * s, (0.375 - l) * s + w * c)]], ramp[5]))
    g = random.Random(own)
    big = g.uniform(0, TAU) + TAU * turns * t * 2
    for a, l, w, c in ((big / 12 + 3.6, 0.20, 0.022, ramp[6]), (big, 0.30, 0.015, ramp[6]), (big * 1.0 + 2.2, 0.33, 0.005, "#FF3B30")):
        c_, s_ = math.sin(a), -math.cos(a)
        art.append(([[(-0.05 * c_ - w * s_, -0.05 * s_ + w * c_), (-0.05 * c_ + w * s_, -0.05 * s_ - w * c_), (l * c_, l * s_)]], c))
    art += [([T._round(0.026, 14)], ramp[5]), ([[(-0.33, -0.21), (-0.21, -0.33), (0.05, -0.385), (-0.385, 0.05)]], mix(dial[3], dial[4], 0.35))]
    T._plate(P, x, y, r, way, [T._round(0.57, 60)], art, 0.10, ramp)
    X, Y, _z = T._turned(*way)(-0.36, -0.36, 0.10)
    T._flare(P, x + r * X, y + r * Y, 0.30 * r * (0.7 + 0.3 * math.sin(TAU * 2 * turns * t + own)))


def crown3(P, x, y, r, t, own, C, turns, finish=None):
    roll, tip, turn = _way(own, t, turns)
    ramp, lie = _ramp(finish, own), 1.3 * math.sin(turn) + own % 5
    o = Lathe(P, x, y + 0.12 * r, r, 0.8 * roll, tip)
    n, yaw = 8, 0.5 * math.sin(turn)

    def spike(i, front):
        a = (TAU * (i + 0.5) / n + yaw + math.pi) % TAU - math.pi
        if (abs(a) < math.pi / 2) != front:
            return
        d, high = TAU / n / 2, -0.66 if i % 2 else -0.52
        L = [o.at(a - d, 0.80, 0.24), o.at(a - d, 0.83, 0.02), o.at(a, 0.97, high), o.at(a + d, 0.83, 0.02), o.at(a + d, 0.80, 0.24)]
        m = o.at(a, 0.80, 0.24)
        v = 0.45 + 0.30 * math.cos(1.2 * (a + 0.5)) + 0.16 * math.sin(5 * a + lie) if front else 0.20 + 0.10 * math.sin(4 * a + lie)
        P.append(([L], _tone(ramp[1:6], v - 0.12)))
        P.append(([[L[0], L[1], L[2], m]], _tone(ramp[1:7], v + (0.14 if front else 0.0))))
        k = [(o.at(a, 0.86, -0.05), 0.075), (L[2], 0.088)]
        for (cx, cy), q in k[0 if front else 1:]:
            stone = C if q < 0.08 else (ramp[1:7])
            for s, c in ((1.0, stone[0]), (0.86, stone[2]), (0.62, stone[3]), (0.26, stone[5])):
                P.append(([T._round(q * s * r, 14, cx - 0.35 * (1 - s) * q * r, cy - 0.35 * (1 - s) * q * r)], c))
    for i in range(n):
        spike(i, False)
    P.append(([[o.at(TAU * i / 44, 0.80, 0.24) for i in range(44)]], _tone(ramp[0:4], 0.35)))
    o.round(0.76, 0.27, C[1])                                                 # the velvet in it
    o.round(0.55, 0.24, C[2])
    prof = [(0.20, 0.805), (0.24, 0.825), (0.28, 0.805), (0.54, 0.785), (0.58, 0.805), (0.63, 0.80)]
    for i in sorted(range(n), key=lambda i: math.cos(TAU * (i + 0.5) / n + yaw)):
        spike(i, True)
    o.body(prof, lambda a: _tone(ramp[1:7], _metal(a, lie)), 40)
    o.body([(0.20, 0.812), (0.225, 0.826)], lambda a: _tone(ramp[2:7], _metal(a, lie) + 0.25), 20)
    o.body([(0.56, 0.800), (0.585, 0.812)], lambda a: _tone(ramp[2:7], _metal(a, lie) + 0.25), 20)
    o.stones(0.41, 0.795, 0.098, yaw, C, 16, own)
    o.stones(0.41, 0.795, 0.045, yaw + TAU / 32, T_CLEAR, 16, own)
    if finish == "stones":
        o.stones(0.605, 0.803, 0.026, yaw, T_CLEAR, own=own)
    X, Y = o.at(-0.6, 0.82, 0.22)
    T._flare(P, X, Y, 0.30 * r * (0.7 + 0.3 * math.sin(TAU * 2 * turns * t + own)))


def _smooth(L, n=8):
    """A closed line through all of them, without corners."""
    out = []
    for i in range(len(L)):
        a, b, c, d = L[i - 1], L[i], L[(i + 1) % len(L)], L[(i + 2) % len(L)]
        for j in range(n):
            u = j / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u ** 3) for k in (0, 1)))
    return out


def _nest(P, to, L, cx, cy, tones, reach=0.60):
    """A round soft body: the same outline again and again, smaller and lighter, towards the light."""
    n = len(tones)
    for i, c in enumerate(tones):
        k = 1 - reach * i / max(1, n - 1)
        P.append(([[to(cx + (a - cx) * k, cy + (b - cy) * k) for a, b in L]], c))


def sack(P, x, y, r, t, own, C, turns, finish=None):
    g = random.Random(own)
    w = TAU * turns * t + g.uniform(0, TAU)
    roll = g.uniform(-0.22, 0.22) + 0.10 * math.sin(w)
    c_, s_, sq = math.cos(roll), math.sin(roll), 1 + 0.018 * math.sin(2 * w)
    to = lambda a, b: (x + r * (a * sq * c_ - b / sq * s_), y + r * (a * sq * s_ + b / sq * c_))
    ramp = [["#2B1D0C", "#5A4020", "#8D6A38", "#B8935A", "#DDBE88", "#F6E6C2"], ["#04200F", "#0B4524", "#14703C", "#23A05A", "#67D392", "#D6FAE3"], C][own % 3]
    bag = _smooth([(-0.20, -0.42), (0.20, -0.42), (0.50, -0.16), (0.78, 0.28), (0.74, 0.72), (0.36, 0.93), (-0.36, 0.93), (-0.76, 0.72), (-0.78, 0.28), (-0.50, -0.16)])
    top = _smooth([(-0.17, -0.44), (-0.30, -0.70), (-0.42, -0.88), (-0.18, -0.82), (-0.04, -0.95), (0.13, -0.83), (0.38, -0.92), (0.29, -0.70), (0.17, -0.44)], 6)
    edge = 0.012
    for q in (top, bag):
        P.append(([[to(a, b) for a, b in T._grown([q], edge)[0]]], ramp[0]))
    for i, (a, b, e) in enumerate(((-0.20, -0.80, -0.35), (0.08, -0.88, 0.10), (0.25, -0.78, 0.45))):      # some of it looks out
        ce, se = math.cos(e), math.sin(e)
        B = lambda k: [to(a + p * k * ce - q * k * se, b + p * k * se + q * k * ce) for p, q in ((-0.13, -0.24), (0.13, -0.24), (0.13, 0.30), (-0.13, 0.30))]
        P += [([B(1.0)], T.PAPER[0]), ([B(0.93)], T.PAPER[2]), ([B(0.70)], T.PRINT[2]), ([B(0.62)], T.PAPER[1])]
    _nest(P, to, top, -0.03, -0.62, [ramp[1], ramp[2], ramp[3]], 0.35)
    for a in (-0.17, -0.03, 0.12):                                            # folds
        P.append(([[to(a * 0.55, -0.44), to(a * 1.3 - 0.02, -0.66), to(a * 1.9, -0.84), to(a * 1.3 + 0.03, -0.66)]], ramp[1]))
    _nest(P, to, bag, -0.17, 0.12, [mix(ramp[1 + i // 3], ramp[2 + i // 3], (i % 3) / 3) for i in range(9)], 0.78)
    for a, b, e in ((-0.42, 0.10, 0.5), (0.45, 0.06, -0.5), (0.0, -0.28, 0.0), (0.60, 0.50, -0.2), (-0.60, 0.52, 0.2)):
        P.append(([[to(a, b - 0.17), to(a + 0.035 + e * 0.06, b), to(a - e * 0.12, b + 0.20), to(a - 0.02 + e * 0.03, b)]], mix(ramp[1], ramp[2], 0.35)))
    F = T._sign("dollar")[1]
    for d, c in ((0.022, ramp[0]), (0.0, T.GOLD[2]), (-0.010, T.GOLD[4])):
        P.append(([[to(0.40 * a + d, 0.34 + 0.40 * b + d) for a, b in q] for q in F], c))
    gold = _ramp(finish, own)
    for i in range(12):                                                       # and a rope of gold holds it shut
        a = -0.215 + 0.43 * i / 11
        b = -0.42 + 0.030 * math.cos(3 * a / 0.215 * 0.5)
        P += [([[to(a + 0.036 * math.cos(q) + 0.012 * math.sin(q), b + 0.056 * math.sin(q)) for q in (TAU * j / 10 for j in range(10))]], gold[1]), ([[to(a - 0.006 + 0.024 * math.cos(q) + 0.010 * math.sin(q), b - 0.008 + 0.040 * math.sin(q)) for q in (TAU * j / 10 for j in range(10))]], gold[4 if i % 3 else 5])]


ICE = ["#1D4C74", "#3F86B8", "#7DBDE2", "#B5E0F5", "#E0F5FF", "#FFFFFF"]


def ice(P, x, y, r, t, own, C, turns, finish=None):
    g = random.Random(own)
    ramp = ICE if own % 3 else ["#2C0D66", "#5A25B0", "#9560E6", "#C4A0FA", "#E9DBFF", "#FFFFFF"]
    a0, b0, c0 = g.uniform(0, TAU), g.uniform(0, TAU), g.uniform(-0.5, 0.5)
    w = TAU * turns * t
    way = (0.75 + 0.35 * math.sin(w + a0), -0.55 + 0.20 * math.sin(w + b0), c0 + 0.15 * math.sin(w + a0 + 1))
    V, F = T._box(0.60, 0.60, 0.60)
    lit = lambda n: max(0.0, min(1.0, 0.44 + 0.34 * (-0.45 * n[0] - 0.80 * n[1]) + 0.14 * n[2]))
    go, seen = T._solid(P, x, y, r, way, V, F, lambda no, n: _tone(ramp, lit(n) - 0.10), 1.012 if T.SOFT.get() else 1.05)
    for _z, no, f, n in sorted(seen):
        W = [V[i] for i in f]
        m = [sum(q[k] for q in W) / 4 for k in range(3)]
        pt = lambda u, v: [W[0][k] + (W[1][k] - W[0][k]) * u + (W[3][k] - W[0][k]) * v for k in range(3)]

        def face(L, c):
            P.append(([[(x + r * p[0], y + r * p[1]) for p in (go(*pt(u, v)) for u, v in L)]], c))
        h = random.Random(own * 7 + no)
        soft = lambda e, q: [(0.5 + (0.5 - e) * math.copysign(abs(math.cos(z)) ** q, math.cos(z)), 0.5 + (0.5 - e) * math.copysign(abs(math.sin(z)) ** q, math.sin(z))) for z in (TAU * i / 28 for i in range(28))]
        v = lit(n)
        face([(0.02, 0.02), (0.98, 0.02), (0.98, 0.98), (0.02, 0.98)], _tone(ramp, v + 0.30))          # its worn edges are the lightest
        face(soft(0.045, 0.30), _tone(ramp, v + 0.02))
        face(soft(0.13, 0.45), _tone(ramp, v - 0.10))
        face([(p * 0.62 + 0.22, q * 0.62 + 0.24) for p, q in soft(0.06, 0.7)], _tone(ramp, v + 0.05))      # cloudy in its middle
        for _ in range(4):                                                    # cracks and bubbles
            a, b, e, l = h.uniform(0.2, 0.7), h.uniform(0.2, 0.7), h.uniform(0, TAU), h.uniform(0.10, 0.28)
            ce, se = math.cos(e), math.sin(e)
            face([(a, b), (a + 0.5 * l * ce - 0.016 * se, b + 0.5 * l * se + 0.016 * ce), (a + l * ce, b + l * se), (a + 0.5 * l * ce + 0.016 * se, b + 0.5 * l * se - 0.016 * ce)], _tone(ramp, v + 0.38))
        s = 0.5 + 0.5 * math.sin(3 * way[0] + no * 2.0)                       # a light that slides over it
        u = -0.1 + 0.8 * s
        k = lambda q: max(0.06, min(0.94, q))
        face([(k(u), 0.06), (k(u + 0.10), 0.06), (k(u - 0.20), 0.94), (k(u - 0.30), 0.94)], _tone(ramp, v + 0.12))
        face([(k(u + 0.13), 0.06), (k(u + 0.15), 0.06), (k(u - 0.15), 0.94), (k(u - 0.17), 0.94)], _tone(ramp, v + 0.16))
    X, Y, _z = go(-0.60, -0.60, 0.60)
    T._flare(P, x + r * X, y + r * Y, 0.28 * r * (0.7 + 0.3 * math.sin(TAU * 2 * turns * t + own)))


def gob(P, x, y, r, t, own, C, turns, finish=None):
    """A heavy drop of syrup that wobbles in the air."""
    from . import drank
    g = random.Random(own)
    ramp = drank.RAMP["purple" if own % 4 else "pink"]
    a, b, w = g.uniform(0, TAU), g.uniform(0, TAU), TAU * turns * t
    long, lean = g.uniform(0.0, 0.42), g.uniform(-0.35, 0.35)

    def shape(k, dx=0.0, dy=0.0, still=1.0):
        L = []
        for i in range(56):
            q = TAU * i / 56
            u = 1 + still * (0.055 * math.sin(2 * q + w * 2 + a) + 0.035 * math.sin(3 * q - w * 2 + b))
            X, Y = 0.72 * k * u * math.cos(q), 0.72 * k * u * math.sin(q)
            if Y < 0:                                                         # it is drawn out above
                f = (-Y / 0.72) ** 2
                X, Y = X * (1 - long * 0.95 * f), Y * (1 + 0.9 * long * f)
            X += lean * 0.30 * (Y * Y if Y < 0 else 0)
            L.append((x + r * (X + dx), y + r * (Y + dy + 0.10 * long)))
        return [L]
    P.append((shape(1.012), ramp[0]))
    n = 12
    for i in range(n):
        f = i / (n - 1)
        P.append((shape(1 - 0.86 * f, 0.10 * f, 0.16 * f), _tone(ramp[1:4], 0.15 + 0.80 * f)))      # light gathers at its foot, as in all that is clear
    arc = lambda q0, q1, k0, k1, c: P.append(([[(x + r * 0.72 * (k0 + 0.02) * math.cos(q0 + (q1 - q0) * i / 14), y + r * (0.72 * (k0 + 0.02) * math.sin(q0 + (q1 - q0) * i / 14) + 0.06 * long)) for i in range(15)] +
                                              [(x + r * 0.72 * (k0 - (k0 - k1) * math.sin(math.pi * i / 14)) * math.cos(q1 - (q1 - q0) * i / 14), y + r * (0.72 * (k0 - (k0 - k1) * math.sin(math.pi * i / 14)) * math.sin(q1 - (q1 - q0) * i / 14) + 0.06 * long)) for i in range(15)]], c))
    arc(0.35, 1.75, 0.90, 0.78, ramp[4])
    arc(3.35, 4.45, 0.80, 0.52, ramp[5])
    arc(3.55, 4.20, 0.76, 0.60, "#FFFFFF")
    arc(5.3, 5.9, 0.86, 0.79, ramp[4])


MAKE = {"goblet": goblet, "bottle": bottle, "watch": watch, "crown3": crown3, "sack": sack, "ice": ice, "gob": gob}
