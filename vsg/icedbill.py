"""Bank notes of no country, blinged out: a sheet that bends in the air, in a frame of gold with a row of stones in it, stones round the head in the middle and a dollar sign set
with them on each side. Gold finish: printed on gold leaf; chrome: on platinum; stones: green as money is. Used in the way of things.MAKE."""
import functools
import math

import numpy as np

from . import anim
from .core import hex_to_rgb, mix

TAU, LONG = math.tau, 2.35
GOLD = ["#3E1F04", "#7A4508", "#B87412", "#E8A820", "#FFD95A", "#FFF3B8", "#FFFFFF"]
STEEL = ["#14181F", "#39424F", "#6E7A8A", "#A4B0BE", "#D3DBE4", "#F3F7FA", "#FFFFFF"]
FOIL = {"gold": ("#2B1302", "#8A520A", "#D99A1C", "#FFD64F", "#FFF0A8"), "chrome": ("#10151D", "#48566A", "#93A3B6", "#CBD6E2", "#F4F9FF"), "holo": ("#2A1448", "#8A48B0", "#F08AD0", "#FFE0A0", "#D8FFF4"), "stones": ("#04190E", "#0E5A34", "#2FA266", "#8FDCAE", "#E4FBEA")}


@functools.lru_cache(maxsize=6)
def _art(who):
    """The print of things.bill() inside the frame, as (rows of corners, how light its ink is)."""
    from .things import loose
    from .core import luminance
    return [([np.array(q, float) * (0.86, 0.80) for q in R], luminance(c)) for R, c in loose(False, who)[3:]]


@functools.lru_cache(maxsize=4)
def _set(big):
    """Where the stones are: [(x, y, radius)] in the measures of the note (x: -1..1, y: -1/LONG..1/LONG)."""
    out, h, e = [], 1 / LONG, 0.062
    a, b, r = 1 - e, h - e, 0.030 if big else 0.040
    way = [(-a, -b), (a, -b), (a, b), (-a, b), (-a, -b)]
    for (p, q), (u, v) in zip(way, way[1:]):
        n = round(math.dist((p, q), (u, v)) / (2.12 * r))
        out += [(p + (u - p) * i / n, q + (v - q) * i / n, r) for i in range(n)]
    n = 26 if big else 20
    out += [(0.315 * 0.86 * math.cos(TAU * i / n), 0.345 * 0.80 * math.sin(TAU * i / n) * 0.98, r * 0.92) for i in range(n)]
    for x in (-0.565, 0.565):                                                 # the dollar signs
        k = 9 if big else 6
        S = [(math.cos(t), -1 + math.sin(t)) for t in np.linspace(-0.45, -4.55, k)] + [(math.cos(t), 1 + math.sin(t)) for t in np.linspace(-1.40, 2.69, k)]
        out += [(x + 0.082 * u, 0.072 * v, r * 0.72) for u, v in S] + [(x, s_ * q, r * 0.72) for s_ in (-1, 1) for q in ((0.187, 0.228) if big else (0.20,))]
    return out


def iced(P, x, y, r, t, own, C, turns, finish=None):
    from . import clearcuts, realstones, things
    from .bling import STONE, Tones
    live, cv = things.LIVE.get(), anim.opencv() is not None
    big = not live or r > 0.075 * live and cv
    t = t or 0.0
    a = TAU * turns * t + own % 997
    yaw, pitch, roll = 0.62 * math.sin(a), 0.24 * math.sin(a + 1.3) - 0.10, 0.34 * ((own // 7 % 101) / 50 - 1) + 0.10 * math.sin(a + 0.6)
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    bow, ph, size = 0.13, TAU * turns * t + own % 89, 0.94 * r
    metal = STEEL if finish in ("chrome", "holo") else GOLD
    foil = FOIL.get(finish or "stones", FOIL["stones"])
    st = C if finish == "stones" and own % 2 else STONE["diamond"]

    def at(Q, z=0.0):
        Q = np.asarray(Q, float)
        u, v = Q[..., 0], Q[..., 1]
        w = bow * np.sin(2.4 * u + ph) + z
        X, Z = u * cy + w * sy, -u * sy + w * cy
        Y, Z = v * cp - Z * sp, v * sp + Z * cp
        k = size * 3.4 / (3.4 - Z)
        return np.stack([x + k * (X * cr - Y * sr), y + k * (X * sr + Y * cr)], -1)

    def put(rings, c, z=0.0):
        R = [at(q, z) for q in rings]
        P.append((R if live else [q.tolist() for q in R], c))

    def light(u):                                                             # how the sheet lies there: it mirrors a lamp where it looks at it
        n = math.atan2(2.4 * bow * math.cos(2.4 * u + ph), 1.0) + yaw
        return 0.50 + 0.42 * math.cos(3.1 * n + 0.7) + 0.10 * math.sin(9 * u + ph)
    tone = lambda M, v: (lambda q: mix(M[int(q)], M[int(q) + 1], q - int(q)))(max(0.0, min(0.999, v)) * (len(M) - 1))
    h, N = 1 / LONG, 30 if big else 20
    edge = [(-1 + 2 * i / N, -h) for i in range(N + 1)] + [(1 - 2 * i / N, h) for i in range(N + 1)]
    for z, c in ((-0.045, metal[0]), (-0.030, metal[1]), (-0.015, metal[2])):  # its thickness
        put([edge], c, z)
    put([edge], metal[3])
    cell = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    e, over = 0.124, 0.006
    for i in range(N):
        u0, u1 = -1 + 2 * i / N, min(1.0, -1 + 2 * (i + 1) / N + over)
        v = light((u0 + u1) / 2)
        put([cell(u0, u1, -h, h)], tone(metal[1:], v))                        # the frame
        for s in (-1, 1):                                                     # a bright lip outside and inside, and the channel where the stones sit
            put([cell(u0, u1, s * h, s * (h - 0.016))], tone(metal[3:], v + 0.15))
            put([cell(u0, u1, s * (h - 0.022), s * (h - e + 0.020))], tone(metal[:3], 0.2 + 0.4 * v))
    for s in (-1, 1):
        v = light(s)
        put([cell(s * (1 - 0.022), s * (1 - e + 0.020), -h + 0.022, h - 0.022)], tone(metal[:3], 0.2 + 0.4 * v))
        put([cell(s, s * (1 - 0.016), -h, h)], tone(metal[3:], v + 0.15))
    a_, b_, n = 1 - e, h - e, N - 4
    for i in range(n):                                                        # the sheet itself
        u0, u1 = -a_ + 2 * a_ * i / n, min(a_, -a_ + 2 * a_ * (i + 1) / n + over)
        put([cell(u0, u1, -b_, b_)], tone(foil[2:], 0.15 + 0.85 * light((u0 + u1) / 2)))
    for R, lum in _art(things.HEADS[own // 4 % len(things.HEADS)]):
        small = 0.055 if not big else 0.0
        R = [q * (1, 1 / LONG) for q in R if not small or np.ptp(q[:, 0]) > small or np.ptp(q[:, 1]) > small * LONG]
        R = [q for q in R if (np.abs(q[:, 0]) < a_ + 0.01).all() and (np.abs(q[:, 1]) < b_ + 0.01).all()]
        if R:
            put(R, tone(foil, min(0.96, max(0.0, (lum - 0.02) * 1.15))))
    ring = lambda q, m=34: [(0.315 * 0.86 * q * math.cos(TAU * i / m), 0.345 * 0.784 * q * math.sin(TAU * i / m)) for i in range(m)]
    put([ring(1.15), ring(0.85)[::-1]], metal[4])
    put([ring(1.11), ring(0.89)[::-1]], metal[1])
    for s in (-0.565, 0.565):                                                 # plates for the dollar signs
        for q, c in ((1.0, metal[1]), (0.97, metal[4]), (0.88, metal[1]), (0.85, tone(foil, 0.20))):
            put([[(s + 0.165 * q * math.cos(TAU * i / 32), 0.262 * q * math.sin(TAU * i / 32)) for i in range(32)]], c)
    T = Tones()
    side = live or max(1.0, 9.0 * r)
    tok = realstones.TURN.set(int(clearcuts.PHASES * (2 * turns * t % 1.0)))
    try:
        for u, v, q in _set(big):
            X, Y = at((u, v), 0.012).tolist()
            put([[(u + 1.22 * q * math.cos(TAU * i / 10), v + 1.22 * q * math.sin(TAU * i / 10)) for i in range(10)]], metal[4] if abs(abs(u) - 0.565) < 0.14 and abs(v) < 0.25 else metal[1])
            realstones.lay(T, "round", X, Y, 1.0 * q * size, st, 0.0, 0.5, side, max(0.5, cy))
    finally:
        realstones.TURN.reset(tok)
    for c, L in T.items():
        if L:
            for i in range(0, len(L), 400):
                P.append(([np.array(q) for q in L[i:i + 400]] if live else L[i:i + 400], c))
