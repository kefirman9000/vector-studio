"""How wax moves in a lava lamp: a small simulation, no paths laid out beforehand.

The wax is made of drops that hold on to one another. Below it is warm: drops there take up heat, get lighter, bulge out of the
pool and tear off as lumps. On the way up and at the top they cool and sink again. Whatever meets, sticks, flows together and is
torn apart by the parts that are warmer or colder. So no two lumps are alike and nothing keeps to a lane.

A video has to end as it began: of a long run the two moments are taken that lie one loop apart and look most alike (all drops are
the same, so only the places count), and what is left between them is made up for little by little on the way."""
import math
from functools import lru_cache

import numpy as np

from . import anim

TAU = math.tau
SOFT = 0.0026                                                                 # how readily wax melts together (geoart62._melt), at scale 1
# warming everywhere below, at the hot places; cooling, more higher up, at the top; lift; stiffness, stiffness close by; how much is a
# full neighbourhood; the skin, how far it reaches; how fast warmth spreads in a lump; how well strangers hold together
HEAT = (0.05, 1.8, 0.004, 0.010, 0.80, 1.2, 0.10, 0.16, 1.9, 0.12, 3.9, 1.5, 0.19)
RATE = 0.45                                                                   # seconds of the lamp's own time in a second of video: slow and heavy
DT, EVERY = 0.07, 1                                                           # seconds a step; every so many steps are kept


def _start(R, bw, bh, a, n):
    """Drops in lumps of all sizes, at any height; -> places, and which lump each was born in."""
    P, G, g = [], [], 0
    while len(P) < n:
        k = min(int(R.choice([2, 3, 5, 7, 9, 12, 16, 20], p=[.08, .12, .19, .21, .20, .13, .05, .02])), n - len(P))
        x, y = R.uniform(a, max(a * 1.01, bw - a)), R.uniform(0, bh)
        for _ in range(k):
            P.append((x + R.normal(0, 0.8 * a * math.sqrt(k)), y + R.normal(0, 0.8 * a * math.sqrt(k))))
            G.append(g)
        g += 1
    return np.clip(np.array(P), [0, 0], [bw, bh]), np.array(G)


def _run(R, bw, bh, a, n, secs, keep, onto=None):
    """Simulate; -> (places of the drops, their warmth, the lumps), one picture every EVERY steps for the last `keep` seconds.

    onto: (places, warmth, lumps, spots and rates, time) to go on from, and the run to slip into by the end: (its places, its lumps)."""
    if onto is None:
        P, G = _start(R, bw, bh, a, n)
        T = np.clip(0.5 + R.normal(0, 0.35, n)[G], 0, 1)
        own = R.uniform(0.6, 1.5, n)[G]                                       # some take up heat faster than others
        spots = [(R.uniform(0, bw), R.uniform(0.05, 0.13), R.uniform(0, TAU), R.uniform(0.10, 0.22)) for _ in range(max(2, round(bw / 0.45)))]
        V, at, goal = np.zeros_like(P), 0, None
    else:
        (P, V, T, G, own, spots, at), goal, G2 = onto
        kin2 = np.where(G2[:, None] == G2[None], 1.0, HEAT[12])
    kin = np.where(G[:, None] == G[None], 1.0, HEAT[12])                      # what was one lump holds together best: after a meeting it may come apart again
    rc = 2.7 * a
    out, warm, steps = [], [], round(secs / DT)
    first = steps - round(keep / DT)
    kin1 = kin
    eye = np.eye(n, dtype=bool)
    lift, damp = HEAT[5], 0.72
    for s in range(steps):
        t = (s + at) * DT
        if goal is not None:                                                  # little by little into the other run, still as wax
            e = min(1.0, s / steps)
            e = e * e * (3 - 2 * e)
            kin = kin1 * (1 - e) + kin2 * e
        D = P[:, None] - P[None]
        d = np.sqrt((D ** 2).sum(2)) + 1e-6
        near = (d < rc) & ~eye
        # wax keeps its volume and its skin is taut: too close pushes apart, too thinly pulls together (double density relaxation)
        q = np.where(near, 1 - d / rc, 0.0)
        dens, tight = (q * q).sum(1), (q * q * q).sum(1)
        p1, p2 = HEAT[6] * (dens - HEAT[8]), HEAT[7] * tight
        f = (p1[:, None] + p1[None]) * q + (p2[:, None] + p2[None]) * q * q
        z = np.clip((d - 1.5 * a) / (HEAT[10] * a - 1.5 * a), 0, 1)
        f = f - HEAT[9] * kin * np.sin(math.pi * z)                                 # the skin: draws a lump round, and lumps that touch into one
        F = (f[..., None] * D / d[..., None]).sum(1)
        w = q
        w = w * kin
        k = w.sum(1, keepdims=True)
        mean = (w @ V) / np.maximum(k, 1e-6)
        # heat: from below, in places that wander; lost on the way up; shared by neighbours
        heat = sum(np.exp(-((P[:, 0] - x - 0.18 * math.sin(t * q + p)) / b) ** 2) * (0.55 + 0.45 * math.sin(t * q * 2.3 + p * 3)) for x, q, p, b in spots)
        low = np.clip((P[:, 1] - (bh - 0.30)) / 0.20, 0, 1)
        high = 1 - P[:, 1] / bh
        T = T + DT * (own * low * (HEAT[0] + HEAT[1] * heat) * (1.25 - T) - (HEAT[2] + HEAT[3] * high + HEAT[4] * np.clip((0.16 - P[:, 1]) / 0.16, 0, 1)) * T)
        T = T + HEAT[11] * DT * ((w @ T) / np.maximum(k[:, 0], 1e-6) - T) * (k[:, 0] > 0)
        T = np.clip(T, 0, 1.2)
        want = F
        want[:, 1] -= lift * (T - 0.50)
        want += 0.012 * np.stack([np.sin(P[:, 1] * 5.1 + t * 0.31 + 1.3 * np.sin(P[:, 0] * 3)), np.sin(P[:, 0] * 4.3 - t * 0.23)], 1)      # the liquid round it is never quite still
        if goal is not None:
            to = goal[min(len(goal) - 1, s // EVERY)] - P
            all_ = (w @ to + to) / (k + 1)                                    # neighbours go together as long as they can
            want = want + e * 1.6 * (all_ + (to - all_) * e)
        V = V * damp + (1 - damp) * (want * 0.55 + np.where(k > 0.15, mean, want) * 0.45 + 0.0)
        lies = 1 - 0.55 * np.clip(1 - np.minimum(P[:, 1], bh - P[:, 1]) / 0.14, 0, 1)       # it clings a little to the bottom and to the top
        P = P + V * DT * lies[:, None]
        for ax, hi in ((0, bw), (1, bh)):                                     # the glass
            P[:, ax] = np.clip(P[:, ax], 0, hi)
        if s >= first and (s - first) % EVERY == 0:
            out.append(P.copy())
            warm.append(T.copy())
    return np.array(out), np.array(warm), G, own, spots, first


def _pairs(A, B, ka, kb):
    """Which drop of B stands for which of A, so that all together have the shortest way (the Hungarian method)."""
    C = ((A[:, None] - B[None]) ** 2).sum(2) + 25.0 * (ka[:, None] != kb[None])          # a colour stays with its colour
    n = len(A)
    u, v, p, way = np.zeros(n + 1), np.zeros(n + 1), np.zeros(n + 1, int), np.zeros(n + 1, int)
    for i in range(1, n + 1):
        p[0], j0 = i, 0
        least, used = np.full(n + 1, np.inf), np.zeros(n + 1, bool)
        while True:
            used[j0] = True
            i0 = p[j0]
            cur = np.append(np.inf, C[i0 - 1] - u[i0] - v[1:])
            better = ~used & (cur < least)
            least[better], way[better] = cur[better], j0
            j1 = int(np.argmin(np.where(used, np.inf, least)))
            e = least[j1]
            u[p[used]] += e
            v[used] -= e
            least[~used] -= e
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0], j0 = p[j1], j1
    out = np.zeros(n, int)
    out[p[1:] - 1] = np.arange(n)
    return out, float(np.sqrt(np.take_along_axis(C, out[:, None], 1).mean()))


@lru_cache(maxsize=80)
def _film(seed, bw, bh, a, n, secs, pace, kinds=1):
    """The run for one loop: where the drops are, at equal steps in time; the last picture is the first one again.
    -> (places, the colour of every drop: whole lumps have one)."""
    R = np.random.default_rng(seed)
    if secs is None:
        S, _w, G = _run(R, bw, bh, a, n, 11.0, DT * EVERY)[:3]
        return S[-1:], G % kinds
    gap = max(16, round(secs * RATE * pace / (DT * EVERY)))
    S, W, G, own, spots, first = _run(R, bw, bh, a, n, 130 + 2 * gap * DT, 118 + 2 * gap * DT)
    # how full each part of the glass is, coarsely: to find moments that look alike
    c = 0.11
    gx, gy = np.arange(0, bw + c, c), np.arange(0, bh + c, c)
    near = lambda q, g: np.exp(-((S[:, :, q, None] - g) / c) ** 2)
    full = np.einsum("tnx,tny->txy", near(0, gx)[::2], near(1, gy)[::2])
    free = np.clip((bh - gy) / 0.2, 0.15, 1)                                  # what lies in the pool is hardly seen
    e = gap // 2
    far = (((full[e:] - full[:-e]) * free) ** 2).sum((1, 2))
    # the loop: the run from i on, slipping into what went before i, so that it ends where it began
    best = None
    half = gap // 2
    far = far[:max(1, (len(S) - 2 * gap) // 2)]
    goes = np.sqrt(((S[half:] - S[:-half]) ** 2).sum(2)).mean(1)              # and where a good deal happens
    goes = goes[gap:gap + 2 * len(far):2][:len(far)]
    far = np.where(goes >= np.quantile(goes, 0.4), far, np.inf)
    for q in np.argsort(far)[:36]:
        q = int(q) * 2                                                        # one loop earlier than i
        to, cost = _pairs(S[min(len(S) - 1, q + gap + half)], S[q + half], G % kinds, G % kinds)
        cost = cost - 0.25 * goes[q // 2]
        if best is None or cost < best[0]:
            best = cost, q, to
    _c, q, to = best
    i = q + gap
    V = (S[i + 1] - S[i - 1]) / (2 * DT * EVERY)
    L = _run(R, bw, bh, a, n, gap * DT * EVERY, gap * DT * EVERY, ((S[i], V, W[i], G, own, spots, first + i * EVERY), S[q:i + 1][:, to], G[to]))[0]
    rest = S[i][to] - L[-1]                                                   # hardly anything
    L = L + rest * (np.linspace(0, 1, len(L)) ** 3)[:, None, None]
    return np.concatenate([L[-2:-1][:, np.argsort(to)], S[i:i + 1], L, L[:1][:, to]]), G % kinds        # with the picture before the first and after the last


def lamp(rng, w, h, m, size=1.0, busy=1.0, top=0.0, low=None, pace=1.0, kinds=1):
    """The free wax in a box w x h at the present moment -> [(x, y, radius)], or with more than one
    colour (kinds) [(x, y, radius, colour)]. m: the scale; top, low: where the wax of the pools begins."""
    low = h if low is None else low
    seed = rng.getrandbits(31)
    bw, bh = w / m, (low - top) / m + 0.10
    a = 0.055 * size * rng.uniform(0.92, 1.12)
    n = 0.144 * busy * bw * bh / (a * a)
    if n > 110:                                                               # never too many to reckon with
        a, n = a * math.sqrt(n / 110), 110
    n = max(9, round(n))
    t = anim.t()
    secs = None if t is None else round(anim._SECS.get(), 2)
    S, K = _film(seed, round(bw, 3), round(bh, 3), round(a, 4), n, secs, round(pace, 3), kinds)
    if t is None:
        P = S[0]
    else:
        f = t * (len(S) - 3)
        i = min(len(S) - 4, int(f))
        f -= i
        A, B, C, D = S[i:i + 4]                                               # a smooth way through the pictures
        P = B + 0.5 * f * (C - A + f * (2 * A - 5 * B + 4 * C - D + f * (3 * (B - C) + D - A)))
    if kinds > 1:
        return [(x * m, y * m + top - 0.03 * m, a * m, c) for (x, y), c in zip(P.tolist(), K.tolist())]
    return [(x * m, y * m + top - 0.03 * m, a * m) for x, y in P.tolist()]
