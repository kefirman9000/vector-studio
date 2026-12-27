"""How wax moves in a lava lamp.

The wax is made of drops that hold on to one another. They are gathered in lumps, and every lump has a round of its own: slowly up,
through the wax at the top, down again somewhere else, through the wax at the bottom. The rounds are crooked, now slower and now
faster, and run into one another. What happens on the way is reckoned out, not drawn beforehand: lumps that meet push, squash,
stick and flow together, and are pulled apart again into necks that break. A lump only turns round where it is out of sight.

In a video every lump goes on to the place of the next one of its round, which is as large: so the end is the beginning."""
import math
from functools import lru_cache

import numpy as np

from . import anim

TAU = math.tau
SOFT = 0.0026                                                                 # how readily wax melts together (geoart62._melt), at scale 1
DT, STEPS = 0.07, 12                                                          # a step of the reckoning; steps in a second of video
SPEED = 0.045                                                                 # heights a second
#       stiffness, stiffness close by; how much is a full neighbourhood; the skin, how far it reaches; how well strangers hold together
WAX = (0.10, 0.16, 1.9, 0.12, 3.9, 0.45)
STEM, PULL = 0.52, 2.2                                                       # how long the stem gets that a lump draws out of the wax it leaves, how firmly
DAMP, KEEP, DRAG = 0.72, 0.9, 0.35                                            # how heavy the wax is; how closely a lump keeps to its round; how much those who touch take each other along


def _rounds(R, bw, bh, a, n, secs, pace):
    """The rounds: [(drops in a lump, lumps, places it moves on in one video, way(u) -> x, y)]."""
    want = max(1, round(bw / 0.50))
    big = [int(R.choice(z)) for z in ([13, 16, 20], [5, 6, 7], [8, 9, 11], [4, 5], [12, 15], [6, 8])][:max(2, min(6, want))]
    if n < 45:
        big = [max(3, round(k * max(0.45, n / 55))) for k in big[:2]]
    round_ = 2 * (bh + 0.36)
    go = secs * SPEED * pace / round_                                         # what part of its round a lump gets through
    out, left, legs = [], n, 2 * len(big)
    cells = R.permutation(legs)
    for c, k in enumerate(big):
        g = go * R.uniform(0.80, 1.25) * (1.12 if k < 8 else 0.92)            # small ones are a little quicker
        most = max(2, min(9, round(left / (len(big) - c) / k)))
        # how many lumps, and how many places on, so that it comes nearest to that
        m, s = min(((m, s) for m in range(max(2, most - 1), most + 3) for s in range(1, m + 3)), key=lambda q: abs(math.log(q[1] / q[0] / g)) + 0.07 * abs(q[0] - most))
        left -= m * k
        r = a * math.sqrt(k * 0.30) + a
        room = max(0.0, bw - 1.1 * r)
        X = [0.55 * r + room * (cells[2 * c + e] + R.uniform(0.15, 0.85)) / legs for e in (0, 1)]
        W = [(R.uniform(0.03, 0.12) * min(1.0, bw), R.uniform(0, TAU), R.uniform(0.02, 0.05) * min(1.0, bw), R.uniform(0, TAU)) for _ in (0, 1)]
        warp = [(R.uniform(0.12, 0.34) / q, q, R.uniform(0, TAU)) for q in (1, 2, 3)]
        deep = 1.55 * r + 0.10                                                # so far out of sight that nothing of it shows when it changes sides

        def way(u, X=X, W=W, warp=warp, deep=deep, r=r):
            u = (u + sum(b / TAU * np.sin(TAU * q * u + p) for b, q, p in warp)) % 1.0
            f = np.abs(2 * u - 1)                                             # 1 below, 0 above: up in the first half, down in the second
            y = np.clip((bh + 2 * deep) * f - deep, -deep * 0.94, bh + deep * 0.94)
            up, down = (X[z] + W[z][0] * np.sin(4.2 * y / bh + W[z][1]) + W[z][2] * np.sin(9.5 * y / bh + W[z][3]) for z in (0, 1))
            t = np.where(u < 0.5, 0.0, 1.0)                                   # it goes down where it did not come up: it is set down there, not dragged across
            return np.clip(up * (1 - t) + down * t, 0.5 * r, max(0.5 * r, bw - 0.5 * r)), y
        out.append((k, m, s, way))
    return out


def _run(R, bw, bh, a, n, secs, pace, loops):
    """-> places of the drops at every step of the last loops, the lump of each drop, the lump whose place each lump takes, its round."""
    K = _rounds(R, bw, bh, a, n, secs, pace)
    N = max(12, round(secs * STEPS))
    size = np.array([k for k, m, s, w in K for _ in range(m)])
    line = np.array([c for c, (k, m, s, w) in enumerate(K) for _ in range(m)])
    base = np.cumsum([0] + [m for k, m, s, w in K])
    nxt = np.array([base[c] + (j + s) % m for c, (k, m, s, w) in enumerate(K) for j in range(m)])
    L = len(size)
    G = np.repeat(np.arange(L), size)
    n = len(G)
    off = [R.uniform(0, 1) for _ in K]

    def goals(t):                                                             # t in loops
        x, y = zip(*(w((np.arange(m) + s * t) / m + o) for (k, m, s, w), o in zip(K, off)))
        return np.stack([np.concatenate(x), np.concatenate(y)], 1)
    Z = goals(0.0)
    # a lump comes out of the pool like a column, gets a head and a stem that grows thin, and lets go: most of the drops are in the
    # head, a few hang back, one behind the other
    rank = np.concatenate([(np.arange(k) + 0.5) / k for k in size])
    tail = np.clip((rank - 0.50) / 0.50, 0, 1) ** 1.25
    tail = tail - (np.bincount(G, tail, L) / size)[G]
    long = STEM * R.uniform(0.35, 1.15, L) * np.clip(0.45 + size / 16.0, 0.6, 1.25)
    long = np.array([long[base[c]] for c in line])                            # the same for all of one round
    half = a * np.sqrt(size * 0.30) + a

    def stem(Z, up):
        d = np.where(up > 0, bh - 0.12 - Z[:, 1], Z[:, 1] - 0.10) + half      # how far it has come out
        q = np.clip(d / (0.30 + 2 * half), 0, 1) - np.clip((d - 2.2 * half - 0.30) / 0.22, 0, 1)
        return np.clip(q, 0, 1) * long * np.where(up > 0, 1.0, 0.75)
    P = Z[G] + R.normal(0, 1, (n, 2)) * (0.62 * a * np.sqrt(size[G] * 0.5))[:, None] * 0.7
    V = np.zeros_like(P)
    kin = np.where(G[:, None] == G[None], 1.0, WAX[5])
    rc, own, reach = 2.7 * a, np.diag_indices(n), (WAX[4] * a) ** 2
    out = []
    late = np.zeros(n)                                                        # drops that can still be seen when their lump changes sides follow by themselves, once they are out of sight
    warm = round(1.5 * STEPS / 0.4)
    for st in range(-warm, loops * N + 1):
        D0 = P[:, None] - P[None]
        dx, dy = D0[..., 0], D0[..., 1]
        d2 = dx * dx + dy * dy
        d2[own] = 9e9
        at = np.flatnonzero(d2.ravel() < reach)
        I, J = at // n, at % n
        d = np.sqrt(d2.ravel()[at]) + 1e-6
        dx, dy, kn = dx.ravel()[at], dy.ravel()[at], kin.ravel()[at]
        add = lambda z: np.bincount(I, z, n)
        # wax keeps its volume and its skin is taut: too close pushes apart, too thinly pulls together (double density relaxation)
        q = np.maximum(1 - d / rc, 0.0)
        q2 = q * q
        p1, p2 = WAX[0] * (add(q2) - WAX[2]), WAX[1] * add(q2 * q)
        f = (p1[I] + p1[J]) * q + (p2[I] + p2[J]) * q2
        f = f - WAX[3] * kn * np.sin(math.pi * np.clip((d - 1.5 * a) / (WAX[4] * a - 1.5 * a), 0, 1))              # the skin: draws a lump round, and lumps that touch into one
        f /= d
        F = np.stack([add(f * dx), add(f * dy)], 1)
        w = q * kn
        k = add(w)[:, None]
        mean = np.stack([add(w * V[J, 0]), add(w * V[J, 1])], 1) / np.maximum(k, 1e-6)
        Z1 = goals(max(0, st + 1) / N)                                        # every lump as a whole is on its way; its shape is left to itself
        mid = np.stack([np.bincount(G, P[:, 0] + late, L), np.bincount(G, P[:, 1], L)], 1) / size[:, None]
        jump = (np.abs(Z1 - Z)[:, 0] > 0.05) | (np.abs(Z1 - Z)[:, 1] > 0.2)
        if jump.any():
            late = late + np.where(jump, (Z1 - Z)[:, 0], 0)[G]
            mid = mid + np.where(jump[:, None], Z1 - Z, 0)
        hid = (late != 0) & ((P[:, 1] < -1.1 * a) | (P[:, 1] > bh + 1.1 * a))
        P[hid, 0] += late[hid]
        V[hid] = 0
        late[hid] = 0
        go = np.where(jump[:, None], 0, (Z1 - Z) / DT) + KEEP * np.clip(Z1 - mid, -0.25, 0.25)
        up = np.where(jump, 0, np.sign(Z[:, 1] - Z1[:, 1]))
        ln = stem(Z1, up) * np.abs(up)
        Z = Z1
        pull = PULL * np.clip(tail * (up * ln)[G] - (P[:, 1] - mid[G, 1]), -0.2, 0.2) * np.clip(ln[G] / 0.08, 0, 1)
        want = go[G] + F
        want[:, 1] += pull
        left = late != 0
        want[left] = F[left] + np.stack([np.zeros(n), np.where(P[:, 1] < bh / 2, -0.24, 0.24)], 1)[left]
        # a lump that has gone out takes its last drops along, well before it changes sides
        gone = np.maximum(-Z1[:, 1], Z1[:, 1] - bh) / half
        inside = np.where(Z[:, 1] < bh / 2, 1, -1)[G] * (P[:, 1] - np.where(Z[:, 1] < bh / 2, -1.6 * a, bh + 1.6 * a)[G])
        want[:, 1] -= np.where(Z[:, 1] < bh / 2, 1, -1)[G] * np.clip(4.0 * inside, 0, 0.22) * (np.clip(gone / 0.42, 0, 1) * (up == np.where(Z[:, 1] < bh / 2, 1, -1)))[G]
        want = want * (1 - DRAG) + np.where(k > 0.15, mean, want) * DRAG
        V = V * DAMP + (1 - DAMP) * want
        P = P + V * DT
        P[:, 0] = np.clip(P[:, 0], 0, bw)
        if st >= 0:
            out.append(P.copy())
    return np.array(out), G, nxt, line, N


def _pairs(C):
    """Which of the others stands for which of these, so that all together cost least (the Hungarian method). C: what each pair costs."""
    n = len(C)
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
    return out


@lru_cache(maxsize=80)
def _film(seed, bw, bh, a, n, secs, pace, kinds=1):
    """The run for one loop: where the drops are, at equal steps in time, with the picture before the first and after the last.
    -> (places, the colour of every drop: whole lumps have one)."""
    R = np.random.default_rng(seed)
    if secs is None:
        S, G, _n, line, _N = _run(R, bw, bh, a, n, 10.0, pace, 1)
        return S[60:61], line[G] % kinds
    S, G, nxt, line, N = _run(R, bw, bh, a, n, secs, pace, 3)
    n = S.shape[1]
    best = None
    for i in (N, 2 * N):                                                      # by then it has settled into its round
        to = np.zeros(n, int)
        A, B = S[i], S[i - N]                                                 # at the end of a loop a lump stands where the next one stood at its beginning
        for g in range(len(nxt)):
            I, J = np.flatnonzero(G == g), np.flatnonzero(G == nxt[g])
            to[I] = J[_pairs(((A[I][:, None] - B[J][None]) ** 2).sum(2))]
        rest = B[to] - A
        if best is None or np.abs(rest).max() < np.abs(best[2]).max():
            best = i, to, rest
    i, to, rest = best
    L = S[i - N:i + 1] + rest * np.linspace(0, 1, N + 1)[:, None, None]
    L = np.concatenate([L[-2:-1][:, np.argsort(to)], L, L[1:2][:, to]])
    return L, line[G] % kinds


def lamp(rng, w, h, m, size=1.0, busy=1.0, top=0.0, low=None, pace=1.0, kinds=1):
    """The free wax in a box w x h at the present moment -> [(x, y, radius)], or with more than one
    colour (kinds) [(x, y, radius, colour)]. m: the scale; top, low: where the wax of the pools begins."""
    low = h if low is None else low
    seed = rng.getrandbits(31)
    bw, bh = w / m, (low - top) / m + 0.10
    a = 0.055 * size * rng.uniform(0.92, 1.12)
    n = 0.162 * busy * bw * bh / (a * a)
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
