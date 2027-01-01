"""More things to blow up of foil (holoart.py): for Halloween, Christmas, Easter and birthdays, the sky, the twelve signs, gadgets of the year 2000 and plain shapes.
Each is a list of parts from the back to the front, in a square of about -1 to 1: (rings, "a" the foil, "b" the other foil, "ink")."""
import math

from .airscenes import circ, smooth, stroke
from .holoart import _heart, _line, _oval, _round, _turn, _u

TAU = math.tau
A, B, I = "a", "b", "ink"
box = lambda x0, y0, x1, y1, r=0.05: _round([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], r)
two = lambda R, w: [(_turn(R, flip=f), w) for f in (False, True)]
eyes = lambda x, y, a, b=None: [(_oval(s * x, y, a, b or a), I) for s in (-1, 1)]
arc = lambda x, y, r, a0, a1, n=30, sy=1.0: [(x + r * math.cos(a0 + (a1 - a0) * i / n), y + sy * r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def _tube(P, w):
    """A line of one breadth that may cross itself or close: it keeps its holes (once _u has put all of it together)."""
    R = []
    for (x, y), (u, v) in zip(P, P[1:]):
        d = math.hypot(u - x, v - y)
        if d < 1e-6:
            continue
        a, b = -(v - y) / d * w / 2, (u - x) / d * w / 2
        R += [[(x + a, y + b), (u + a, v + b), (u - a, v - b), (x - a, y - b)], circ(u, v, w / 2, 20)]
    return [*R, circ(*P[0], w / 2, 20)]


grin = lambda x, y, w, d: _line(smooth([(x - w, y), (x - 0.5 * w, y + 0.75 * d), (x, y + d), (x + 0.5 * w, y + 0.75 * d), (x + w, y)], 6, False), 0.06)
star = lambda k, x=0.0, y=0.0, n=5, q=0.5, r=0.08: _round([[(x + k * (1 if i % 2 == 0 else q) * math.sin(math.pi * i / n), y - k * (1 if i % 2 == 0 else q) * math.cos(math.pi * i / n)) for i in range(2 * n)]], r * k)


def pumpkin():
    P = [(_line(smooth([(0.02, -0.50), (0.0, -0.80), (0.16, -1.02)], 6, False), 0.17), B)]
    P += [(_oval(s * 0.60, 0.14, 0.42, 0.66), A) for s in (-1, 1)] + [(_oval(s * 0.32, 0.14, 0.42, 0.74), A) for s in (-1, 1)] + [(_oval(0, 0.14, 0.38, 0.78), A)]
    P += [(_round([[(s * 0.20, 0.02), (s * 0.58, 0.02), (s * 0.40, -0.28)]], 0.02), I) for s in (-1, 1)] + [(_round([[(-0.09, 0.20), (0.09, 0.20), (0, 0.06)]], 0.01), I)]
    return P + [([[(-0.62, 0.34), (-0.36, 0.44), (-0.28, 0.36), (-0.18, 0.47), (0.0, 0.49), (0.18, 0.47), (0.28, 0.36), (0.36, 0.44), (0.62, 0.34), (0.42, 0.62), (0.16, 0.72), (0.10, 0.60), (-0.04, 0.60), (-0.08, 0.73), (-0.42, 0.62)]], I)]


def ghost():
    b = smooth([(0, -1.0), (0.52, -0.82), (0.74, -0.34), (0.78, 0.30), (0.92, 0.92), (0.60, 0.78), (0.34, 1.0), (0.04, 0.78), (-0.28, 1.0), (-0.54, 0.78), (-0.90, 0.92), (-0.78, 0.30), (-0.74, -0.34), (-0.52, -0.82)], 8)
    return [([b], A), *eyes(0.26, -0.34, 0.10, 0.15), (_oval(0, 0.02, 0.10, 0.14), I), (_oval(-0.46, -0.06, 0.10, 0.06), B), (_oval(0.46, -0.06, 0.10, 0.06), B)]


def bat():
    w = _round([[(0.10, -0.10), (0.34, -0.34), (0.66, -0.62), (1.22, -0.46), (1.06, 0.00), (1.02, 0.34), (0.80, 0.14), (0.62, 0.46), (0.42, 0.20), (0.14, 0.42)]], 0.035)
    return two(w, A) + [(_u(circ(0, 0.06, 0.28, 40, 1.35), circ(0, -0.26, 0.25, 40), [(-0.24, -0.30), (-0.20, -0.72), (-0.02, -0.42)], [(0.24, -0.30), (0.20, -0.72), (0.02, -0.42)]), B), *eyes(0.10, -0.28, 0.045, 0.06)]


def skull():
    return [(_round([[(-0.42, 0.30), (0.42, 0.30), (0.38, 0.94), (-0.38, 0.94)]], 0.10), A), (_oval(0, -0.20, 0.86, 0.78), A), *eyes(0.34, -0.10, 0.20, 0.22), (_round([[(-0.10, 0.34), (0.10, 0.34), (0, 0.14)]], 0.01), I),
            *[(_line([(x, 0.62), (x, 0.84)], 0.035), I) for x in (-0.18, 0.0, 0.18)], (_heart(0.15, 0.50, -0.62, 0.3), B)]


def hat():
    return [(_oval(0, 0.56, 1.08, 0.30), A), (_round([[(-0.56, 0.50), (-0.34, -0.20), (-0.10, -0.80), (0.42, -1.02), (0.26, -0.70), (0.40, -0.10), (0.56, 0.50)]], 0.06), A),
            ([smooth([(-0.52, 0.26), (0.0, 0.38), (0.52, 0.26), (0.58, 0.48), (0.0, 0.62), (-0.58, 0.48)], 6)], B), (_round([[(-0.15, 0.30), (0.15, 0.30), (0.15, 0.62), (-0.15, 0.62)]], 0.04), A)]


def cauldron():
    return [(_line([(-0.46, 0.70), (-0.60, 1.0)], 0.16), B), (_line([(0.46, 0.70), (0.60, 1.0)], 0.16), B), (_oval(0, 0.24, 0.90, 0.72), A), (_oval(-0.34, -0.50, 0.20, 0.20), B), (_oval(0.12, -0.72, 0.26, 0.26), B), (_oval(0.46, -0.46, 0.15, 0.15), B), (_line([(-0.78, -0.30), (0.78, -0.30)], 0.22), A)]


def candy():
    f = _round([[(0.42, 0.0), (1.12, -0.46), (1.0, -0.12), (1.14, 0.06), (1.0, 0.20), (1.10, 0.48)]], 0.03)
    return [(_turn(q, a=-0.35), w) for q, w in [*two(f, B), (_oval(0, 0, 0.60, 0.56), A), (_line(arc(-0.50, 0, 0.62, -0.62, 0.62), 0.09), B), (_line(arc(-0.16, 0, 0.62, -0.50, 0.50), 0.09), B)]]


def spider():
    P = []
    for s in (-1, 1):
        for y, r, t in ((-0.16, -0.62, 1.0), (0.0, -0.20, 1.16), (0.14, 0.30, 1.12), (0.26, 0.86, 0.92)):
            P.append((_line(smooth([(s * 0.2, y), (s * 0.66, r - 0.20), (s * t, r + 0.18)], 8, False), 0.075), B))
    return P + [(_oval(0, 0.30, 0.52, 0.56), A), (_oval(0, -0.32, 0.32, 0.28), A), *eyes(0.11, -0.36, 0.05, 0.065), (_heart(0.17, 0, 0.34), B)]


def eye():
    return [([smooth([(-1.10, 0.0), (-0.56, -0.50), (0, -0.66), (0.56, -0.50), (1.10, 0.0), (0.56, 0.50), (0, 0.66), (-0.56, 0.50)], 8)], A), (_oval(0, 0, 0.44, 0.44), B), (_oval(0, 0, 0.20, 0.20), I), *[(_line([(1.0 * math.sin(a), -0.74 * math.cos(a) - 0.06), (1.20 * math.sin(a), -0.98 * math.cos(a) - 0.06)], 0.08), B) for a in (-0.75, -0.38, 0, 0.38, 0.75)]]


def cat():
    return [*two(_round([[(0.22, -0.52), (0.72, -1.02), (0.84, -0.20)]], 0.05), A), *two(_round([[(0.42, -0.56), (0.66, -0.78), (0.72, -0.40)]], 0.03), B), (_oval(0, 0.10, 0.90, 0.78), A), *eyes(0.36, 0.02, 0.10, 0.16), (_heart(0.10, 0, 0.27), B),
            (_line(smooth([(-0.20, 0.44), (-0.10, 0.52), (0, 0.42), (0.10, 0.52), (0.20, 0.44)], 6, False), 0.04), I), *[(_line([(s * 0.52, y), (s * 1.02, y + d)], 0.035), I) for s in (-1, 1) for y, d in ((0.26, -0.06), (0.38, 0.05))]]


def tree():
    t = lambda y, w, h: _round([[(0, y - h), (w, y), (0.5 * w, y + 0.07), (0, y + 0.02), (-0.5 * w, y + 0.07), (-w, y)]], 0.06)
    return [(box(-0.13, 0.66, 0.13, 1.04, 0.03), B), (t(0.74, 0.86, 0.80), A), (t(0.24, 0.66, 0.68), A), (t(-0.20, 0.46, 0.60), A), (star(0.26, 0, -0.84), B), *[(_oval(x, y, 0.085, 0.085), B) for x, y in ((-0.34, 0.56), (0.16, 0.50), (0.46, 0.62), (-0.10, 0.10), (0.26, 0.04), (0.02, -0.34))]]


def cane():
    L = [(0.34, 1.02)] + [(0.34, 1.02 - 0.16 * i) for i in range(1, 9)] + arc(-0.10, -0.42, 0.44, 0, -math.pi * 1.0, 24)[1:]
    L = [(x + 0.0, y) for x, y in L] + [(-0.54, -0.16)]
    P = [(_line(L, 0.34), A)]
    n = len(L)
    for i in range(1, n - 2, 4 if n < 30 else 5):
        (x, y), (u, v) = L[i], L[i + 1]
        d = math.hypot(u - x, v - y) or 1
        a, b = (u - x) / d, (v - y) / d
        P.append((_line([(x - b * 0.13 - a * 0.07, y + a * 0.13 - b * 0.07), (x + b * 0.13 + a * 0.07, y - a * 0.13 + b * 0.07)], 0.10), B))
    return P + [(q, w) for q, w in _bow(0.02, 0.30, 0.46, 0.2)]


def _bow(x, y, k, a=0.0):
    from .holoart import parts
    return [(_turn(q, x, y, k, a), {A: B, B: A, I: I}[w]) for q, w in parts("bow")]


def bauble():
    return [([circ(0, -0.86, 0.18, 40), circ(0, -0.86, 0.10, 40)], B), (box(-0.18, -0.80, 0.18, -0.56, 0.04), B), (_oval(0, 0.18, 0.80, 0.80), A), ([smooth([(-0.78, 0.02), (-0.4, 0.14), (0, 0.17), (0.4, 0.14), (0.78, 0.02), (0.78, 0.30), (0.4, 0.42), (0, 0.45), (-0.4, 0.42), (-0.78, 0.30)], 6)], B)]


def stocking():
    return [(_round([[(-0.46, -0.66), (0.34, -0.66), (0.34, 0.20), (0.86, 0.46), (0.94, 0.80), (0.66, 1.0), (0.10, 0.94), (-0.40, 0.66), (-0.46, 0.20)]], 0.12), A), (_oval(-0.34, 0.60, 0.20, 0.24, -0.5), B), (_oval(0.76, 0.74, 0.20, 0.24, 0.3), B), (box(-0.60, -1.0, 0.48, -0.58, 0.14), B), (_heart(0.20, -0.06, 0.0), B)]


def gift():
    return [(box(-0.80, -0.26, 0.80, 0.98, 0.07), A), (box(-0.15, -0.22, 0.15, 0.98, 0.02), B), (box(-0.92, -0.50, 0.92, -0.12, 0.06), A), (box(-0.17, -0.50, 0.17, -0.12, 0.02), B), *_bow(0, -0.66, 0.50)]


def bell():
    return [(_oval(0, 0.72, 0.20, 0.20), B), ([circ(0, -0.84, 0.17, 30), circ(0, -0.84, 0.08, 30)], B), ([smooth([(0, -0.78), (0.40, -0.60), (0.54, -0.10), (0.62, 0.34), (0.86, 0.62), (0, 0.66), (-0.86, 0.62), (-0.62, 0.34), (-0.54, -0.10), (-0.40, -0.60)], 8)], A), (_line([(-0.80, 0.58), (0.80, 0.58)], 0.18), B), *_bow(0, -0.58, 0.40)]


def snowflake():
    L = []
    for i in range(6):
        a = TAU * i / 6
        at = lambda r, n=0.0: (r * math.sin(a) + n * math.cos(a), -r * math.cos(a) + n * math.sin(a))
        L += [*_line([(0, 0), at(0.98)], 0.15), *_line([at(0.50), at(0.76, 0.24)], 0.13), *_line([at(0.50), at(0.76, -0.24)], 0.13)]
    return [(_u(*L), A), (star(0.26, n=6, q=0.62), B)]


def ginger():
    b = _u(circ(0, -0.60, 0.40), *_line([(0, -0.20), (0, 0.30)], 0.56), *_line([(-0.68, -0.06), (0.68, -0.06)], 0.32), *_line([(-0.10, 0.30), (-0.42, 0.84)], 0.34), *_line([(0.10, 0.30), (0.42, 0.84)], 0.34))
    return [(_round(b, 0.03), A), *eyes(0.15, -0.66, 0.05, 0.07), (grin(0, -0.52, 0.16, 0.10), I), (_heart(0.13, 0, -0.06), B), (_oval(0, 0.20, 0.07, 0.07), B), *[(_line([(s * 0.66, -0.20), (s * 0.66, 0.08)], 0.06), B) for s in (-1, 1)], *[(_line([(s * 0.30, 0.82), (s * 0.52, 0.72)], 0.06), B) for s in (-1, 1)]]


def holly():
    L = []
    for i in range(23):
        t = i / 22
        w = 0.34 * math.sin(math.pi * t) ** 0.6 * (1.0 if i % 4 == 2 else 0.66 if i % 4 == 0 else 0.84)
        L.append((1.22 * t, w))
    leaf = _round([L + [(x, -y) for x, y in L[::-1]]], 0.015)
    return [(_turn(leaf, 0.0, 0.14, 1.0, -0.42), A), (_turn(leaf, 0.0, 0.14, 1.0, math.pi + 0.42), A), (_turn(leaf, 0.0, 0.1, 0.9, -math.pi / 2), A), *[(_oval(x, y, 0.21, 0.21), B) for x, y in ((-0.18, 0.18), (0.20, 0.20), (0.0, 0.48))]]


def santa():
    return [(_round([[(-0.74, 0.50), (-0.56, -0.20), (-0.10, -0.76), (0.52, -0.84), (0.96, -0.30), (1.0, 0.10), (0.72, -0.20), (0.62, 0.06), (0.74, 0.50)]], 0.09), A), (_oval(0.98, 0.16, 0.22, 0.22), B), (_u(*[circ(-0.78 + 0.26 * i, 0.60 + 0.02 * (i % 2), 0.23, 30) for i in range(7)]), B)]


def snowman():
    return [(_oval(0, 0.50, 0.62, 0.56), A), (_oval(0, -0.26, 0.46, 0.42), A), (_line([(-0.40, -0.02), (0.0, 0.10), (0.40, -0.02)], 0.16), B), (_line([(0.22, 0.06), (0.30, 0.42)], 0.16), B), (_line([(-0.44, -0.58), (0.44, -0.58)], 0.12), B), (box(-0.29, -1.08, 0.29, -0.56, 0.05), B), *eyes(0.16, -0.32, 0.05, 0.06),
            (_round([[(0, -0.24), (0.0, -0.12), (0.34, -0.14)]], 0.015), B), *[(_oval(0, y, 0.055, 0.055), I) for y in (0.34, 0.54, 0.74)]]


def bunny():
    ear = [smooth([(0.08, -0.30), (0.10, -0.76), (0.28, -1.12), (0.50, -1.04), (0.52, -0.66), (0.40, -0.28)], 8)]
    return [*two(ear, A), *two(_turn(ear, 0.11, -0.24, 0.62), B), (_oval(0, 0.20, 0.80, 0.70), A), *eyes(0.32, 0.10, 0.09, 0.13), (_heart(0.12, 0, 0.32), B), (_line(smooth([(-0.18, 0.50), (-0.09, 0.58), (0, 0.48), (0.09, 0.58), (0.18, 0.50)], 6, False), 0.04), I), *[(_oval(s * 0.52, 0.36, 0.13, 0.08), B) for s in (-1, 1)]]


def egg():
    e = [(0.74 * math.sin(t) * (1 - 0.14 * math.cos(t)), 0.06 - 0.96 * math.cos(t)) for t in (TAU * i / 70 for i in range(70))]
    zig = [(x, 0.10 + 0.11 * (1 if i % 2 else -1)) for i, x in enumerate((-0.70 + 0.1555 * k for k in range(10)))]
    return [([e], A), (_line(zig, 0.11), B), (_line(smooth([(-0.56, -0.42), (0, -0.32), (0.56, -0.42)], 8, False), 0.11), B), (_line(smooth([(-0.60, 0.56), (0, 0.68), (0.60, 0.56)], 8, False), 0.11), B)]


def chick():
    return [*[(_line([(s * 0.22, 0.80), (s * 0.24, 1.02), (s * 0.40, 1.04)], 0.09), B) for s in (-1, 1)], (_oval(0, 0.14, 0.82, 0.78), A), (_u(*_line([(0, -0.60), (-0.10, -0.92)], 0.12), *_line([(0, -0.60), (0.12, -0.96)], 0.12)), A), *eyes(0.28, -0.06, 0.08, 0.11), (_round([[(-0.18, 0.12), (0.18, 0.12), (0, 0.34)]], 0.03), B),
            *two([smooth([(0.64, 0.10), (1.02, 0.02), (0.98, 0.36), (0.66, 0.50)], 8)], A)]


def carrot():
    P = [(_turn(_line(smooth([(0, -0.40), (x * 0.5, -0.76), (x, -1.06)], 6, False), 0.17), 0, 0), B) for x in (-0.34, 0.34, 0.0)]
    return [(_turn(q, 0.06, 0.0, 1.0, 0.45), w) for q, w in P + [(_round([[(-0.36, -0.42), (0.36, -0.42), (0.26, 0.10), (0.0, 1.10), (-0.26, 0.10)]], 0.12), A), (_line([(-0.30, -0.12), (-0.04, -0.08)], 0.05), I), (_line([(0.26, 0.10), (0.04, 0.14)], 0.05), I), (_line([(-0.18, 0.36), (-0.02, 0.39)], 0.05), I)]]


def tulip():
    leaf = [smooth([(0.02, 0.98), (0.20, 0.44), (0.62, 0.12), (0.64, 0.52), (0.36, 0.90)], 8)]
    return [(_line([(0, 0.0), (0, 1.04)], 0.13), B), *two(leaf, B), (_oval(0, -0.42, 0.30, 0.56), A), *two([smooth([(0.02, 0.10), (0.02, -0.36), (0.34, -0.94), (0.60, -0.56), (0.48, -0.06), (0.22, 0.12)], 8)], A)]


def chickegg():
    c = [(_turn(q, 0, -0.22, 0.80), w) for q, w in chick()[2:]]
    zig = [(-0.80, 0.24), (-0.56, 0.04), (-0.34, 0.26), (-0.10, 0.06), (0.12, 0.26), (0.36, 0.04), (0.58, 0.24), (0.80, 0.08)]
    return c + [(_round([zig + [(0.84, 0.44), (0.62, 0.82), (0.24, 1.02), (-0.24, 1.02), (-0.62, 0.82), (-0.84, 0.44)]], 0.03), B)]


def cake():
    drip = [(-0.84, -0.06), (0.84, -0.06), (0.84, 0.26), (0.70, 0.40), (0.56, 0.24), (0.36, 0.20), (0.22, 0.44), (0.06, 0.22), (-0.16, 0.20), (-0.30, 0.36), (-0.46, 0.22), (-0.64, 0.46), (-0.84, 0.24)]
    return [(box(-0.96, 0.84, 0.96, 1.02, 0.07), B), (box(-0.82, 0.0, 0.82, 0.90, 0.08), A), (_round([drip], 0.05), B), *[(box(x - 0.07, -0.54, x + 0.07, -0.02, 0.03), A) for x in (-0.46, 0.0, 0.46)], *[([smooth([(x, -0.98), (x + 0.11, -0.72), (x, -0.56), (x - 0.11, -0.72)], 8)], B) for x in (-0.46, 0.0, 0.46)]]


def partyhat():
    return [(_turn(q, a=0.16), w) for q, w in [(_round([[(0, -0.84), (0.70, 0.84), (0, 1.0), (-0.70, 0.84)]], 0.06), A), (_line([(-0.18, -0.20), (0.22, -0.34)], 0.12), B), (_line([(-0.34, 0.24), (0.40, 0.02)], 0.12), B), (_line([(-0.48, 0.66), (0.58, 0.38)], 0.12), B), (_u(*[circ(0.21 * math.cos(TAU * i / 7), -0.90 + 0.21 * math.sin(TAU * i / 7), 0.13, 20) for i in range(7)], circ(0, -0.90, 0.2, 20)), B)]]


def balloon():
    return [(_line(smooth([(0, 0.50), (0.10, 0.70), (-0.08, 0.90), (0.06, 1.14)], 8, False), 0.045), B), (_round([[(0, 0.34), (0.13, 0.58), (-0.13, 0.58)]], 0.02), A), ([[(0.68 * math.sin(t) * (1 + 0.10 * math.cos(t)), -0.34 - 0.78 * math.cos(t)) for t in (TAU * i / 70 for i in range(70))]], A)]


def cupcake():
    return [(_round([[(-0.62, 0.16), (0.62, 0.16), (0.44, 1.0), (-0.44, 1.0)]], 0.05), B), *[(_line([(x, 0.34), (0.74 * x, 0.90)], 0.04), I) for x in (-0.36, 0.0, 0.36)], (_oval(0, 0.10, 0.80, 0.30), A), (_oval(0.02, -0.20, 0.60, 0.28), A), (_oval(0, -0.48, 0.38, 0.24), A), (_oval(0.0, -0.78, 0.19, 0.19), B)]


def toast():
    f = [(box(-0.24, 0.96, 0.24, 1.08, 0.04), A), (_line([(0, 0.20), (0, 1.0)], 0.08), A), (_round([[(-0.24, -0.84), (0.24, -0.84), (0.27, -0.10), (0.0, 0.34), (-0.27, -0.10)]], 0.06), A), (_round([[(-0.17, -0.46), (0.17, -0.46), (0.19, -0.14), (0.0, 0.18), (-0.19, -0.14)]], 0.05), B)]
    return [(_turn(q, 0.44, 0.10, 0.94, 0.26), w) for q, w in f] + [(_turn(q, -0.44, 0.10, 0.94, -0.26), w) for q, w in f] + [(star(0.17, 0, -1.0, 4, 0.3), B)]


def disco():
    return [(_line([(0, -1.14), (0, -0.80)], 0.06), B), (box(-0.15, -0.88, 0.15, -0.68, 0.03), B), (_oval(0, 0.14, 0.86, 0.86), A), *[(_line(arc(0, 0.14, 0.86 * math.cos(b), math.pi * 0.99, math.pi * 0.01, 24, sy=0.22 * 1.0), 0.022), I) if False else (_line([(-0.84 * math.cos(b), 0.14 + 0.84 * math.sin(b)), (0.84 * math.cos(b), 0.14 + 0.84 * math.sin(b))], 0.028), I) for b in (-0.95, -0.6, -0.28, 0.02, 0.32, 0.64, 0.98)],
            *[(_line([(0.84 * k * math.cos(t), 0.14 + 0.84 * math.sin(t)) for t in (-math.pi / 2 + math.pi * i / 24 for i in range(25))], 0.028), I) for k in (-0.86, -0.56, -0.20, 0.20, 0.56, 0.86)]]


def sun():
    return [(_round([[((1.08 if i % 2 == 0 else 0.66) * math.sin(math.pi * i / 12), -(1.08 if i % 2 == 0 else 0.66) * math.cos(math.pi * i / 12)) for i in range(24)]], 0.03), B), (_oval(0, 0, 0.64, 0.64), A), *eyes(0.22, -0.08, 0.06, 0.09), (grin(0, 0.16, 0.24, 0.14), I)]


def comet():
    return [(_round([[(0.10, 0.02), (-1.10, 0.46), (-0.70, 0.52), (-1.14, 0.92), (-0.50, 0.78), (-0.56, 1.06), (0.16, 0.44)]], 0.03), B), (star(0.66, 0.36, -0.24), A)]


def rocket():
    return [(_turn(q, a=0.55), w) for q, w in [([smooth([(-0.18, 0.60), (-0.24, 0.90), (0.0, 1.24), (0.24, 0.90), (0.18, 0.60)], 8)], B), *two(_round([[(0.24, 0.16), (0.64, 0.56), (0.60, 0.86), (0.22, 0.62)]], 0.04), B), ([smooth([(0, -1.10), (0.32, -0.66), (0.42, -0.10), (0.30, 0.66), (-0.30, 0.66), (-0.42, -0.10), (-0.32, -0.66)], 8)], A), (_oval(0, -0.28, 0.20, 0.20), B)]]


def ufo():
    return [(_round([[(-0.34, 0.24), (0.34, 0.24), (0.72, 1.04), (-0.72, 1.04)]], 0.04), B), (_oval(0, -0.36, 0.46, 0.46), B), (_oval(0, 0.02, 1.08, 0.34), A), *[(_oval(x, 0.10 - 0.06 * abs(x), 0.075, 0.075), B) for x in (-0.66, -0.24, 0.24, 0.66)]]


def alien():
    return [([smooth([(0, 1.0), (-0.34, 0.68), (-0.72, 0.10), (-0.74, -0.48), (-0.38, -0.92), (0, -1.0), (0.38, -0.92), (0.74, -0.48), (0.72, 0.10), (0.34, 0.68)], 8)], A), (_oval(-0.34, 0.0, 0.15, 0.30, -0.5), I), (_oval(0.34, 0.0, 0.15, 0.30, 0.5), I), (grin(0, 0.56, 0.13, 0.07), I)]


def phone():
    return [(_turn(q, a=0.12), w) for q, w in [(_line([(0.36, -0.96), (0.36, -1.20)], 0.10), B), (box(-0.50, -1.04, 0.50, -0.06, 0.12), A), (box(-0.36, -0.88, 0.36, -0.26, 0.05), B), (box(-0.50, 0.0, 0.50, 1.06, 0.12), A), *[(box(x - 0.11, y - 0.065, x + 0.11, y + 0.065, 0.03), B) for y in (0.30, 0.50, 0.70, 0.90) for x in (-0.30, 0.0, 0.30)], (_oval(0, 0.13, 0.15, 0.08), B), (_heart(0.17, 0, -0.55), I)]]


def disc():
    return [([circ(0, 0, 1.0, 90), circ(0, 0, 0.14, 40)], A), ([circ(0, 0, 0.38, 60), circ(0, 0, 0.15, 40)], B)]


def floppy():
    return [(_round([[(-0.90, -0.92), (0.66, -0.92), (0.92, -0.66), (0.92, 0.92), (-0.90, 0.92)]], 0.06), A), (box(-0.46, -0.92, 0.46, -0.34, 0.03), B), (box(0.10, -0.82, 0.32, -0.44, 0.02), I), (box(-0.62, 0.04, 0.62, 0.92, 0.04), B), *[(_line([(-0.42, y), (0.42, y)], 0.05), I) for y in (0.34, 0.60)]]


def pad():
    b = smooth([(-0.60, -0.50), (0.0, -0.40), (0.60, -0.50), (0.94, -0.28), (1.12, 0.42), (0.96, 0.68), (0.66, 0.52), (0.42, 0.22), (-0.42, 0.22), (-0.66, 0.52), (-0.96, 0.68), (-1.12, 0.42), (-0.94, -0.28)], 8)
    return [([b], A), (_u(*box(-0.76, -0.22, -0.36, -0.08, 0.02), *box(-0.63, -0.35, -0.49, 0.05, 0.02)), B), *[(_oval(0.56 + x, -0.15 + y, 0.075, 0.075), B) for x, y in ((0, -0.15), (0.15, 0), (0, 0.15), (-0.15, 0))], *[(_oval(s * 0.20, 0.06, 0.12, 0.12), I) for s in (-1, 1)]]


def cursor():
    return [(_round([[(-0.56, -1.04), (0.74, 0.28), (0.18, 0.32), (0.50, 0.92), (0.18, 1.08), (-0.12, 0.46), (-0.56, 0.82)]], 0.07), A)]


def monitor():
    return [(box(-0.60, 0.72, 0.60, 0.94, 0.06), B), (box(-0.20, 0.50, 0.20, 0.78, 0.03), B), (box(-1.0, -0.90, 1.0, 0.56, 0.14), A), (box(-0.80, -0.70, 0.80, 0.34, 0.09), B), (_heart(0.34, 0, -0.16), A)]


def headphones():
    return [(_line(arc(0, 0.10, 0.80, math.pi, TAU, 40, 1.15), 0.17), A), *[(box(s * 0.80 - 0.20, 0.02, s * 0.80 + 0.20, 0.82, 0.16), B) for s in (-1, 1)], *[(_oval(s * 0.64, 0.42, 0.15, 0.36), A) for s in (-1, 1)]]


def camera():
    return [(box(-0.36, -0.82, 0.36, -0.36, 0.08), A), (box(-1.0, -0.58, 1.0, 0.76, 0.15), A), (_oval(0, 0.10, 0.52, 0.52), B), (_oval(0, 0.10, 0.34, 0.34), A), (_oval(0, 0.10, 0.17, 0.17), I), (box(0.56, -0.42, 0.84, -0.24, 0.03), B), (_oval(-0.72, -0.34, 0.09, 0.09), B)]


def cassette():
    return [(box(-1.06, -0.70, 1.06, 0.70, 0.11), A), (box(-0.86, -0.52, 0.86, 0.22, 0.06), B), (box(-0.54, -0.26, 0.54, 0.10, 0.17), I), *[([circ(s * 0.34, -0.08, 0.15, 40), circ(s * 0.34, -0.08, 0.06, 20)], A) for s in (-1, 1)], (_round([[(-0.54, 0.38), (0.54, 0.38), (0.66, 0.70), (-0.66, 0.70)]], 0.02), B)]


def player():
    return [(box(-0.60, -1.04, 0.60, 1.04, 0.14), A), (box(-0.44, -0.86, 0.44, -0.12, 0.06), B), ([circ(0, 0.42, 0.40, 60), circ(0, 0.42, 0.16, 40)], B), (_line([(0.0, -0.66), (0.0, -0.34)], 0.06), I), (_line([(0.0, -0.66), (0.20, -0.58)], 0.06), I), (_oval(-0.07, -0.33, 0.09, 0.07), I)]


def note():
    return [(_u(*_line([(-0.40, 0.56), (-0.40, -0.74)], 0.15), *_line([(0.62, 0.38), (0.62, -0.92)], 0.15), [(-0.47, -0.84), (0.69, -1.02), (0.69, -0.58), (-0.47, -0.40)]), A), (_oval(-0.60, 0.62, 0.30, 0.23, -0.3), A), (_oval(0.42, 0.44, 0.30, 0.23, -0.3), A)]


def fish():
    return [(_round([[(0.50, 0.0), (1.10, -0.50), (0.98, 0.0), (1.10, 0.50)]], 0.05), B), (_round([[(-0.20, -0.42), (0.16, -0.84), (0.46, -0.30)]], 0.05), B), ([smooth([(-1.06, 0.04), (-0.62, -0.46), (0.0, -0.58), (0.50, -0.26), (0.72, 0.0), (0.50, 0.26), (0.0, 0.56), (-0.62, 0.46)], 8)], A), (_oval(-0.58, -0.10, 0.09, 0.11), I), (_line(arc(-0.66, 0.02, 0.50, -0.7, 0.7), 0.06), B)]


def shell():
    P = [(_turn([smooth([(0, 0.78), (-0.17, 0.10), (-0.20, -0.72), (0.0, -0.94), (0.20, -0.72), (0.17, 0.10)], 8)], *(0.78 * math.sin(a), 0.78 - 0.78 * math.cos(a)), 1.0, a), A) for a in (-1.0, 1.0, -0.66, 0.66, -0.33, 0.33, 0.0)]
    return [(_round([[(-0.34, 0.66), (0.34, 0.66), (0.24, 1.02), (-0.24, 1.02)]], 0.05), B)] + P + [(_oval(0, 0.68, 0.15, 0.15), B)]


def clover():
    P = [(_line(smooth([(0, 0.0), (0.06, 0.60), (0.30, 1.06)], 8, False), 0.13), B)]
    return P + [(_turn(_heart(0.56, 0, -0.50), a=a + math.pi / 4), A) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]


def dice():
    return [(_turn(q, a=-0.2), w) for q, w in [(box(-0.84, -0.84, 0.84, 0.84, 0.20), A), *[(_heart(0.20, x, y + 0.02), B) for x, y in ((-0.46, -0.46), (0.46, -0.46), (0, 0), (-0.46, 0.46), (0.46, 0.46))]]]


def blossom():
    return [(_round(_u(*[circ(0.62 * math.sin(TAU * i / 8), -0.62 * math.cos(TAU * i / 8), 0.35, 40) for i in range(8)], circ(0, 0, 0.60, 40)), 0.02), A), (_oval(0, 0, 0.32, 0.32), B)]


def aster():
    return [(_u(*[r for i in range(4) for r in _line([(0.86 * math.sin(math.pi * i / 4), -0.86 * math.cos(math.pi * i / 4)), (-0.86 * math.sin(math.pi * i / 4), 0.86 * math.cos(math.pi * i / 4))], 0.30)]), A)]


def donut():
    return [([circ(0, 0, 1.0, 90), circ(0, 0, 0.42, 60)], A), (star(0.34, 0, 0, 4, 0.30, 0.05), B)]


def orbit():
    R = [[q[0] for q in (_oval(0, 0, 1.10, 0.40, a, 90), _oval(0, 0, 0.94, 0.27, a, 90))] for a in (0.0, math.pi / 3, -math.pi / 3)]
    return [(R[0], A), (R[1], B), (R[2], A), (_oval(0, 0, 0.27, 0.27), B)]


def wave():
    return [(_line([(-1.0 + 2.0 * i / 80, y + 0.24 * math.sin(3.2 * TAU * i / 80)) for i in range(81)], 0.20), w) for y, w in ((-0.56, A), (0.0, B), (0.56, A))]


def spring():
    L = [(-0.84 + 1.68 * t + 0.24 * math.sin(TAU * 5 * t), 0.56 * math.cos(TAU * 5 * t)) for t in (i / 160 for i in range(161))]
    return [(_line(L[i:i + 18], 0.15), A if i // 16 % 2 else B) for i in range(0, 145, 16)]


def globe():
    r = lambda a, b, t=0.08: [q[0] for q in (_oval(0, 0, a, b, 0, 80), _oval(0, 0, a - t, b - t, 0, 80))]
    L = [*_line([(-0.94, 0), (0.94, 0)], 0.08), *_line([(0, -0.94), (0, 0.94)], 0.08), *_line([(-0.82, -0.46), (0.82, -0.46)], 0.08), *_line([(-0.82, 0.46), (0.82, 0.46)], 0.08)]
    return [(_u(*L), A), (r(0.56, 0.98, 0.09), A), (r(1.0, 1.0, 0.10), B)]


def burst():
    return [(_round([[((1.06 if i % 2 == 0 else 0.70) * math.sin(math.pi * i / 14), -(1.06 if i % 2 == 0 else 0.70) * math.cos(math.pi * i / 14)) for i in range(28)]], 0.03), A), (_oval(0, 0, 0.44, 0.44), B)]


def infinity():
    L = [(1.0 * math.cos(t) / (1 + math.sin(t) ** 2) * 1.06, 1.25 * math.sin(t) * math.cos(t) / (1 + math.sin(t) ** 2)) for t in (TAU * i / 100 for i in range(101))]
    return [(_line(L[38:88], 0.24), B), (_line(L[88:] + L[1:38], 0.24), A)]


def quad():
    return [(_round(_u(*[circ(x * 0.46, y * 0.46, 0.52, 50) for x in (-1, 1) for y in (-1, 1)]), 0.10), A), (star(0.40, 0, 0, 4, 0.34, 0.05), B)]


def twist():
    P = []
    for i in range(3):
        a = TAU * i / 3
        P.append((_turn([smooth([(0.0, 0.10), (0.02, -0.50), (0.44, -0.96), (0.98, -0.80), (0.62, -0.62), (0.46, -0.26), (0.34, 0.10)], 8)], a=a), A if i else B))
    return P + [(_oval(0, 0, 0.25, 0.25), A)]


def links():
    o = lambda x, a: [q[0] for q in (_oval(x, 0, 0.56, 0.36, a, 70), _oval(x, 0, 0.36, 0.17, a, 70))]
    return [(o(-0.66, 0.0), A), (o(0.66, 0.0), A), ([q[0] for q in (_oval(0, 0, 0.58, 0.22, 0, 70), _oval(0, 0, 0.44, 0.08, 0, 70))], B)]


_ARC = lambda x, y, r, a0, a1: arc(x, y, r, a0 * math.pi, a1 * math.pi, 24)
SIGN = {  # the signs, as lines
    "aries": [_ARC(-0.42, -0.34, 0.42, 0.75, 2.0) + [(0, 0.9)], _ARC(0.42, -0.34, 0.42, 0.25, -1.0) + [(0, 0.9)]],
    "taurus": [_ARC(0, 0.36, 0.52, 0, 2), _ARC(0, -0.86, 0.70, 0.02, 0.98)],
    "gemini": [_ARC(0, -1.72, 1.12, 0.22, 0.78), _ARC(0, 1.72, 1.12, 1.22, 1.78), [(-0.34, -0.62), (-0.34, 0.62)], [(0.34, -0.62), (0.34, 0.62)]],
    "cancer": [_ARC(-0.52, -0.22, 0.26, 0, 2), smooth([(-0.78, -0.28), (-0.36, -0.70), (0.30, -0.72), (0.88, -0.44)], 8, False), _ARC(0.52, 0.22, 0.26, 0, 2), smooth([(0.78, 0.28), (0.36, 0.70), (-0.30, 0.72), (-0.88, 0.44)], 8, False)],
    "leo": [_ARC(-0.50, 0.24, 0.27, 0, 2), smooth([(-0.28, 0.08), (-0.52, -0.46), (-0.08, -0.90), (0.40, -0.52), (0.22, 0.10), (0.18, 0.62), (0.52, 0.86), (0.80, 0.56)], 8, False)],
    "virgo": [smooth([(-0.94, -0.62), (-0.74, -0.66), (-0.66, -0.30), (-0.66, 0.60)], 6, False), smooth([(-0.66, -0.36), (-0.44, -0.68), (-0.22, -0.36), (-0.22, 0.60)], 6, False), smooth([(-0.22, -0.36), (0.0, -0.68), (0.22, -0.36), (0.22, 0.40), (0.42, 0.80), (0.74, 0.96)], 6, False), smooth([(0.22, -0.10), (0.52, -0.36), (0.72, -0.02), (0.50, 0.46), (0.06, 0.84)], 6, False)],
    "libra": [[(-0.90, 0.74), (0.90, 0.74)], [(-0.90, 0.32), (-0.34, 0.32)] + _ARC(0, -0.22, 0.52, 0.78, 2.22)[1:-1] + [(0.34, 0.32), (0.90, 0.32)]],
    "scorpio": [smooth([(-0.98, -0.62), (-0.78, -0.66), (-0.70, -0.30), (-0.70, 0.56)], 6, False), smooth([(-0.70, -0.36), (-0.48, -0.68), (-0.26, -0.36), (-0.26, 0.56)], 6, False), smooth([(-0.26, -0.36), (-0.04, -0.68), (0.18, -0.36), (0.18, 0.40), (0.38, 0.70), (0.80, 0.56)], 6, False), [(0.62, 0.28), (0.92, 0.50), (0.70, 0.84)]],
    "sagittarius": [[(-0.78, 0.78), (0.78, -0.78)], [(0.02, -0.80), (0.80, -0.80), (0.80, -0.02)], [(-0.50, -0.02), (0.06, 0.54)]],
    "capricorn": [smooth([(-0.92, -0.66), (-0.66, -0.60), (-0.56, -0.20), (-0.50, 0.40)], 6, False), smooth([(-0.52, -0.10), (-0.34, -0.60), (-0.02, -0.66), (0.12, -0.20), (0.12, 0.36), (0.02, 0.80), (-0.34, 0.90)], 6, False), _ARC(0.44, 0.30, 0.32, 1.0, 3.0)],
    "aquarius": [[(-0.94, -0.12 + d), (-0.60, -0.46 + d), (-0.26, -0.12 + d), (0.10, -0.46 + d), (0.44, -0.12 + d), (0.78, -0.46 + d), (0.98, -0.24 + d)] for d in (0.0, 0.58)],
    "pisces": [_ARC(-1.30, 0, 0.98, -0.30, 0.30), _ARC(1.30, 0, 0.98, 0.70, 1.30), [(-0.66, 0), (0.66, 0)]]}


def sign(k):
    L = SIGN[k]
    return [(_u(*[r for q in L for r in _tube(q, 0.23)]), A)]


MORE = {**{k: f for k, f in globals().items() if k in "pumpkin ghost bat skull hat cauldron candy spider eye cat tree cane bauble stocking gift bell snowflake ginger holly santa snowman bunny egg chick carrot tulip chickegg cake partyhat balloon cupcake toast disco sun comet rocket ufo alien phone disc floppy pad cursor monitor headphones camera cassette player note fish shell clover dice blossom aster donut orbit wave spring globe burst infinity quad twist links".split()},
        **{k: (lambda k=k: sign(k)) for k in SIGN}}
NAMES = {"pumpkin": "Jack O Lantern", "ghost": "Cute Ghost", "bat": "Bat", "skull": "Skull", "hat": "Witch Hat", "cauldron": "Cauldron", "candy": "Wrapped Candy", "spider": "Spider", "eye": "Evil Eye", "cat": "Cat Face", "tree": "Christmas Tree", "cane": "Candy Cane", "bauble": "Christmas Bauble", "stocking": "Christmas Stocking",
         "gift": "Gift Box", "bell": "Christmas Bell", "snowflake": "Snowflake", "ginger": "Gingerbread Man", "holly": "Holly", "santa": "Santa Hat", "snowman": "Snowman", "bunny": "Easter Bunny", "egg": "Easter Egg", "chick": "Chick", "carrot": "Carrot", "tulip": "Tulip", "chickegg": "Chick In Egg", "cake": "Birthday Cake", "partyhat": "Party Hat",
         "balloon": "Balloon", "cupcake": "Cupcake", "toast": "Champagne Toast", "disco": "Disco Ball", "sun": "Smiling Sun", "comet": "Shooting Star", "rocket": "Rocket", "ufo": "UFO", "alien": "Alien Head", "phone": "Flip Phone", "disc": "CD Disc", "floppy": "Floppy Disk", "pad": "Game Controller", "cursor": "Mouse Cursor", "monitor": "Computer",
         "headphones": "Headphones", "camera": "Camera", "cassette": "Cassette Tape", "player": "Music Player", "note": "Music Note", "fish": "Fish", "shell": "Seashell", "clover": "Four Leaf Clover", "dice": "Heart Dice", "blossom": "Blob Flower", "aster": "Asterisk", "donut": "Ring", "orbit": "Atom Orbits", "wave": "Waves", "spring": "Spring Coil",
         "globe": "Wire Globe", "burst": "Starburst", "infinity": "Infinity Sign", "quad": "Clover Shape", "twist": "Pinwheel", "links": "Chain Links", **{k: k.capitalize() + " Sign" for k in SIGN}}
_ = lambda t: t.split()
# what a page is about: its things, the foils and pages that go with it, words for the shop, its name
SETS = {"halloween": (_("pumpkin ghost bat skull hat cauldron candy spider eye cat moon bolt spark star lolly"), ["holo", "ember", "ember", "green", "oil", "lilac", "silver"], ["night", "night", "black", "black", "pumpkin", "swirl"], ["halloween", "spooky", "october", "trick or treat"], "Halloween"),
        "xmas": (_("tree cane bauble stocking gift bell snowflake ginger holly santa snowman star candy bow heart"), ["holo", "red", "red", "green", "gold", "silver", "ice", "candy"], ["wine", "wine", "pastel", "blush", "mint", "night", "chrome"], ["christmas", "xmas", "holiday", "winter", "december"], "Christmas"),
        "easter": (_("bunny egg chick carrot tulip chickegg flower butterfly bow rose candy sun cloud heart blossom"), ["holo", "candy", "candy", "opal", "ice", "gold", "lilac"], ["pastel", "mint", "butter", "peach", "swirl"], ["easter", "spring", "bunny", "holiday"], "Easter"),
        "party": (_("cake partyhat balloon gift cupcake toast disco crown star bow candy lolly heart spark note"), ["holo", "holo", "candy", "gold", "silver", "ice", "pink"], ["pastel", "blush", "peach", "black", "hot", "swirl"], ["birthday", "party", "celebration", "balloon"], "Birthday Party"),
        "space": (_("sun moon star planet comet rocket ufo alien eye cloud bolt spark orbit globe burst"), ["holo", "holo", "ice", "oil", "silver", "gold", "lilac"], ["night", "night", "black", "pastel", "swirl"], ["space", "celestial", "galaxy", "stars"], "Celestial"),
        "zodiac": (list(SIGN), ["holo", "holo", "gold", "ice", "candy", "silver", "oil"], ["night", "night", "black", "pastel", "swirl"], ["zodiac", "astrology", "horoscope", "star signs"], "Zodiac Sign"),
        "gadgets": (_("phone disc floppy pad cursor monitor headphones camera cassette player note smiley chat globe heart"), ["holo", "holo", "ice", "silver", "silver", "candy", "lime"], ["pastel", "chrome", "mint", "black", "night", "swirl"], ["retro tech", "2000s", "90s", "nostalgia"], "Retro Tech"),
        "shapes": (_("blossom aster donut orbit wave spring globe burst infinity quad twist links star spark flower"), ["holo", "holo", "silver", "silver", "ice", "oil", "candy", "opal"], ["pastel", "chrome", "black", "night", "hot", "swirl", "butter"], ["abstract shapes", "chrome shapes", "geometric", "acid graphics"], "Abstract Y2K Shape"),
        "zoo": (_("kitten tiger puppy panda koala rabbit fox unicorn piglet frog monkey penguin owl lion leopard dino bee ladybug snail swan flamingo parrot duck"), ["holo", "holo", "neon", "neon", "candy", "ice", "silver", "gold", "ember"], ["pastel", "neon", "blush", "mint", "night", "black", "swirl"], ["animals", "cute animals", "zoo", "pets"], "Cute Animal"),
        "sea": (_("dolphin whale koi turtle octopus seahorse jelly starfish shell fish"), ["holo", "ice", "ice", "neon", "opal", "silver"], ["pastel", "mint", "night", "black", "neon", "swirl"], ["ocean", "sea life", "marine", "underwater"], "Sea Animal"),
        "lucky": (_("clover dice eye crown star fish shell key ring moon sun heart bell infinity butterfly"), ["holo", "green", "green", "gold", "opal", "ice"], ["mint", "pastel", "butter", "night", "swirl"], ["lucky charm", "good luck", "talisman", "charm"], "Lucky Charm")}
