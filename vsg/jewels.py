"""Two more ways to set letters, after the covers of the nineties: cut stones of every colour, each in its own seat of gold, and brilliants in straight rows on a polished plate.
And sides of metal that has run: amber, purple, silver."""
import math

import numpy as np

from .core import Shape, mix
from .overprint import SC

TAU = math.tau
RUN = {"amber": ["#140401", "#4A1604", "#9A3A06", "#E07A12", "#FFB444", "#FFE49A", "#FFFBEA"], "purple": ["#0C0216", "#300A4A", "#6A1E8E", "#A84AC8", "#DC8AF0", "#F6CEFF", "#FFFFFF"], "silver": ["#08090C", "#2A2E36", "#5E6672", "#9AA4B0", "#CED6DE", "#F2F6FA", "#FFFFFF"]}
SIDES = {"amber": "Liquid amber", "purple": "Liquid purple", "silver": "Liquid silver"}
FACES = {"jewels": "Cut stones of every color", "rows": "Diamonds in straight rows"}


def run(ramp):
    return any(ramp is q for q in RUN.values())


def marbled(x, y, t, h):
    """How bright metal that has run is at a place of a side; t: how far down the side."""
    u, v = x / h, y / h
    a = 5.2 * u + 3.1 * v + 1.9 * math.sin(3.3 * v - 2.1 * u) + 3.4 * t
    k = 0.5 + 0.5 * math.sin(a * 1.9 + 1.8 * math.sin(2.7 * u + 4.0 * t) + 1.1 * math.sin(7.3 * v + 2.0 * t))
    return 0.06 + 0.78 * k ** 1.5


def _plate(doc, layer, letters, M):
    from .bling import _soft, _steps, bounds
    from .geoart import _grad
    cols = _soft(_steps([M[2], M[3], M[4], M[5], M[4], M[3], M[2], M[3], M[4]], 50), 3.5, 70)
    for g in letters:
        a, b, c, d = [q / SC for q in bounds(g)]
        _grad(doc, layer, g, (a, b), ((a + c) / 2 + 0.25 * (c - a), d), cols)


def jewels(doc, layer, rng, U, letters, L, h, box):
    from .bling import BIGGER, STONE, Tones, off
    from . import realstones as R
    M, side = L.mt, BIGGER.get()
    _plate(doc, layer, letters, M)
    gem = max(0.6, min(1.8, L.gem * 1.25))
    r0 = 0.082 * h * gem
    hues = ["ruby", "emerald", "sapphire", "ruby", "emerald", "sapphire", "canary", "diamond", "diamond", "purple", "pink"]
    from . import walls
    if walls.LOVE.get():                                                      # Valentine's Day
        hues = ["ruby", "pink", "ruby", "pink", "diamond", "diamond"]
    under, T, claw, seen = Tones(), Tones(), Tones(), []
    for g in letters:
        F = off(g, -0.012 * h)
        S, gaps = R.pack(F, (r0, 0.84 * r0, 0.62 * r0, 0.44 * r0), edge=r0)
        last = None
        for i, (x, y, r) in enumerate(S):
            q = 0.90 * r
            hue = rng.choice([c for c in hues if c != last]) if r > 0.5 * r0 else "diamond"
            last = hue
            C = STONE[hue]
            ring = lambda k, dx=0.0, n=20: [(x + dx * r + k * r * math.cos(TAU * j / n), y + 1.4 * dx * r + k * r * math.sin(TAU * j / n)) for j in range(n)]
            square = r > 0.5 * r0 and i % 3 != 1
            if square:
                a = rng.choice([0.0, 0.0, 0.0, math.pi / 4]) + rng.uniform(-0.06, 0.06)
                co, si = math.cos(a), math.sin(a)
                e = 0.80 * q
                box_ = lambda k, dx=0.0: [(x + dx * r + k * e * (u * co - v * si), y + 1.4 * dx * r + k * e * (u * si + v * co)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                under.put(mix(M[0], "#000000", 0.3), box_(1.20, 0.05))
                under.put(M[4], box_(1.13))
                under.put(mix(M[0], "#000000", 0.2), box_(1.02))
                R.lay(T, "square", x, y, e * 0.99, C, a, rng.uniform(0.30, 0.98), side)
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):             # its four claws
                    cx, cy = x + e * 1.00 * (u * co - v * si), y + e * 1.00 * (u * si + v * co)
                    for k, c in ((0.17, M[1]), (0.13, M[4]), (0.06, M[6])):
                        claw.put(c, [(cx + k * r * math.cos(TAU * j / 8) - 0.02 * r, cy + k * r * math.sin(TAU * j / 8) - 0.03 * r) for j in range(8)])
            else:
                under.put(mix(M[0], "#000000", 0.3), ring(1.02, 0.04))
                under.put(M[5], ring(0.98))
                under.put(M[1], ring(0.91))
                R.lay(T, "round", x, y, 0.89 * r, C, 0.0, rng.uniform(0.35, 0.98), side)
            seen.append((x, y, q))
        R.grains(claw, [(a, b, c) for a, b, c in gaps if c > 0.05 * r0], M, 0.22 * r0)
    under.lay(doc, layer)
    T.lay(doc, layer)
    claw.lay(doc, layer, U)
    return seen


def rows(doc, layer, rng, U, letters, L, h, box):
    from .bling import BIGGER, Tones, _inside, _ramp, off
    from . import realstones as R
    M, side = L.mt, BIGGER.get()
    _plate(doc, layer, letters, M)
    gem = max(0.6, min(1.9, L.gem))
    r = max(0.040 * h * gem, 0.0060 * side)
    step = 2.36 * r
    x0, y0, x1, y1 = box
    X, Y = np.meshgrid(np.arange(x0 - step, x1 + step, step), np.arange(y0 - step, y1 + step, step))
    P = np.column_stack([X.ravel(), Y.ravel()])
    F = [q for g in letters for q in off(g, -0.94 * r)]
    P = P[_inside(P, F)] if F else P[:0]
    under, T, seen = Tones(), Tones(), []
    for x, y in P.tolist():
        ring = lambda k, dx=0.0, n=18: [(x + dx * r + k * r * math.cos(TAU * j / n), y + 1.3 * dx * r + k * r * math.sin(TAU * j / n)) for j in range(n)]
        under.put(M[5], ring(1.12, -0.05))
        under.put(mix(M[0], "#000000", 0.35), ring(1.10, 0.03))
        R.lay(T, "round", x, y, 0.97 * r, _ramp(L, x, box), 0.0, R.sheen(x, y, h, rng), side)
        seen.append((x, y, r))
    if len(P):                                                                # a bead of metal where four of them meet
        beads = Tones()
        Q = P + 0.5 * step
        Q = Q[_inside(Q, [q for g in letters for q in off(g, -0.45 * r)] or F)]
        for x, y in Q.tolist():
            for k, c, d in ((0.24, M[1], 0.03), (0.19, M[4], 0.0), (0.08, M[6], -0.06)):
                beads.put(c, [(x + d * r + k * r * math.cos(TAU * j / 8), y + d * r + k * r * math.sin(TAU * j / 8)) for j in range(8)])
        beads.lay(doc, layer)
    under.lay(doc, layer)
    T.lay(doc, layer)
    return seen


PAINTS = {"jewels": jewels, "rows": rows}
