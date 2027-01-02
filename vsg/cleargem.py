"""Cut diamonds that hover in the air and are clear: light is followed through the true shape (solids._facets), and every facet, with each facet of the back that is seen in it, becomes
one flat piece with straight edges. Some throw the lamps of the room back, some are dark, and through the others the page behind it is seen, bent and upside down. No line round it."""
import contextvars
import functools
import math

import numpy as np

from . import anim, params
from .core import hex_to_rgb, mix

F, TAU = np.float32, math.tau
CRISP = contextvars.ContextVar("vs_crisp_gems", default=None)                   # as a real one looks: black and white, and small flashes of strong colour (since 1.364)
FIRE = ("#FFB070", "#FFE78F", "#A6F7C4", "#93E6FF", "#93ABFF", "#E0B0FF")


def _room(R):
    """The lamps that it mirrors: a wide window above, two narrow ones at the sides, a bright floor, and darkness between them."""
    x, up = R[:, 0], -R[:, 1]
    s = lambda a, b, q: np.clip((q - a) / (b - a), 0, 1)
    v = 0.10 + 0.16 * s(-1, 1, up)
    v = v + 0.95 * s(0.30, 0.38, up) * (1 - s(0.78, 0.86, up)) * (np.abs(np.sin(2.3 * x + 0.5)) > 0.20)
    v = v + 0.85 * s(0.58, 0.64, np.abs(x)) * (1 - s(0.82, 0.88, np.abs(x))) * s(-0.6, -0.5, up)
    return v + 0.42 * s(0.30, 0.42, -up) * (1 - s(0.66, 0.78, -up))


PIPS = {1: [(0, 0)], 2: [(-.45, -.45), (.45, .45)], 3: [(-.48, -.48), (0, 0), (.48, .48)], 4: [(-.45, -.45), (.45, -.45), (-.45, .45), (.45, .45)], 5: [(-.48, -.48), (.48, -.48), (0, 0), (-.48, .48), (.48, .48)],
        6: [(-.45, -.52), (-.45, 0), (-.45, .52), (.45, -.52), (.45, 0), (.45, .52)]}
SIDE = 0.64                                                                   # half the edge of a die, in measures of its radius


@functools.lru_cache(maxsize=1)
def _die():
    """The sides of a die, its bevelled edges and corners: (their directions, how far off they lie); the first six bear the pips 1 6 2 5 3 4."""
    N, far = [], []
    for a in range(3):
        for s in (1, -1):
            e = [0.0, 0.0, 0.0]
            e[a] = float(s)
            N.append(e)
            far.append(SIDE)
    for a in range(3):
        for s in (1, -1):
            for u in (1, -1):
                e = [0.0, 0.0, 0.0]
                e[a], e[(a + 1) % 3] = s / math.sqrt(2), u / math.sqrt(2)
                N.append(e)
                far.append(SIDE * 1.30)
    N += [[s / math.sqrt(3), u / math.sqrt(3), w / math.sqrt(3)] for s in (1, -1) for u in (1, -1) for w in (1, -1)]
    return np.array(N, F), np.array(far + [SIDE * 1.52] * 8, F)


def _pip(P, i, M):
    """Which of the places P on the sides i of a die lie on a pip."""
    Q, got = P @ M, np.zeros(len(P), bool)                                    # (as it lies when it has not been turned)
    for side, many in enumerate((1, 6, 2, 5, 3, 4)):
        w = i == side
        if w.any():
            a = side // 2
            u, v = Q[w, (a + 1) % 3] / SIDE, Q[w, (a + 2) % 3] / SIDE
            got[w] = np.min([np.hypot(u - p, v - q) for p, q in PIPS[many]], 0) < (0.19 if many > 1 else 0.27)
    return got


def _trim(r, N, far):
    """A flat ring (2 or 3 measures to a corner), cut off at N . p = far."""
    d = r @ N - far
    if (d <= 1e-7).all():
        return r
    out = []
    for i in range(len(r)):
        j = (i + 1) % len(r)
        if d[i] <= 0:
            out.append(r[i])
        if (d[i] < 0 < d[j]) or (d[j] < 0 < d[i]):
            out.append(r[i] + (r[j] - r[i]) * (d[i] / (d[i] - d[j])))
    return np.array(out) if len(out) > 2 else r[:0]


def _true(N, far, low):
    """The facets that face us, from corner to corner: {number: its ring on the page}, and the outline of them all."""
    N, far, out = np.asarray(N, float), np.asarray(far, float), {}
    for i in np.nonzero(N[:, 2] > 1e-3)[0]:
        u = np.cross(N[i], (1.0, 0, 0) if abs(N[i][0]) < 0.8 else (0, 1.0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(N[i], u)
        r = N[i] * far[i] + np.array([a * u + b * v for a, b in ((-4, -4), (4, -4), (4, 4), (-4, 4))])
        for j in range(len(N)):
            if j != i and len(r):
                r = _trim(r, N[j], far[j])
        if len(r) > 2:
            out[int(i)] = r[:, :2] - (0, low)
    P = sorted({(round(float(a), 5), round(float(b), 5)) for r in out.values() for a, b in r})
    half = []
    for Q in (P, P[::-1]):                                                    # the outline: no corner of it turns inwards
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 1e-9:
                h.pop()
            h.append(p)
        half += h[:-1]
    return out, np.array(half, F)


def _seen(N, far, low, glass, edge, f, way):
    """Where on the page the light takes this way: in at the facet f (its ring on the page: edge), then to the facets of way, one after the other. Every border of it is straight,
    for in one such piece all the light runs side by side; so it is the ring, cut off at the borders of each facet as they are seen from there."""
    N, far = np.asarray(N, float), np.asarray(far, float)
    nn = N[f]                                                                 # a place on the page (x, y, 1) -> the place on the facet
    A = np.array([[1, 0, 0], [0, 1, low], [-nn[0] / nn[2], -nn[1] / nn[2], (far[f] - nn[1] * low) / nn[2]]])
    c = nn[2]
    d = np.array([0, 0, -1.0]) / glass + (c / glass - math.sqrt(1 - (1 - c * c) / glass ** 2)) * nn
    r = np.concatenate([edge.astype(float), np.ones((len(edge), 1))], 1)
    last = f
    for j in way:
        slope = float(N[j] @ d)
        if slope < 1e-6:
            return r[:0, :2]
        A = A + np.outer(d, (np.array([0, 0, far[j]]) - N[j] @ A) / slope)    # on to where it meets the next facet
        B, e = N @ A, far + 0.0035                                            # (a hair more, so that no gap is left between two)
        out = [m for m in range(len(N)) if m not in (j, last)]
        while out and len(r):
            over = (B[out] @ r.T - e[out][:, None]).max(1)
            m = int(over.argmax())
            if over[m] <= 1e-7:
                break
            r = _trim(r, B[out[m]], e[out[m]])
            out.pop(m)
        if not len(r):
            return r[:, :2]
        d = d - 2 * float(d @ N[j]) * N[j]
        last = j
    return r[:, :2]


def _wide(r):
    """Is it more than a splinter?"""
    if len(r) < 3:
        return False
    d = np.roll(r, -1, 0)
    area = abs(float((r[:, 0] * d[:, 1] - r[:, 1] * d[:, 0]).sum())) / 2
    return area > 0.0009 and area > 0.0055 * float(np.hypot(*(d - r).T).sum())


@functools.lru_cache(maxsize=700)
def _cut(step, many, n, die=-1, fine=False):
    """One at a step of an eighth of a turn: (its outline, [(rings, how bright, how much of the page is seen through it, where (x, y), a flash of colour or -1)])."""
    from .solids import _facets, _turn
    from .trippy import _over
    from .ugkit import gauss
    if die < 0:
        (N, far), M, glass, low = _facets(), _turn(step / many * TAU / 8, 0.40), 2.42, 0.20
    else:                                                                     # it tumbles: once round itself, and nodding, each of the four in a way of its own
        w = TAU * step / many
        (N, far), glass, low = _die(), 1.52, 0.0
        M = _turn((w if die % 2 else -w) + 1.3 * die, 0.55 + 0.25 * math.sin(w + die)) @ _turn(0.0, 0.8 * die) @ np.array([[math.cos(0.5), -math.sin(0.5), 0], [math.sin(0.5), math.cos(0.5), 0], [0, 0, 1]])
    N = (M @ N.T).T.astype(F)
    u = 2.5 / n
    g = ((np.arange(n) - (n - 1) / 2) * u).astype(F)
    X, Y = np.meshgrid(g, g)
    O = np.stack([X.ravel(), Y.ravel() + F(low), np.full(n * n, 3, F)], 1).astype(F)
    V = np.zeros_like(O)
    V[:, 2] = -1
    with np.errstate(divide="ignore", invalid="ignore"):
        dn = V @ N.T
        q = (far - O @ N.T) / dn
    a, b = np.where(dn < 0, q, -9), np.where(dn > 0, q, 99)
    enter, leave = a.max(1), b.min(1)
    hit = enter < leave
    who = a.argmax(1)[hit]
    P, V, nn = O[hit] + V[hit] * enter[hit][:, None], V[hit], N[who]
    c = -(V * nn).sum(1)
    fres = ((glass - 1) / (glass + 1)) ** 2 + (1 - ((glass - 1) / (glass + 1)) ** 2) * (1 - c) ** 5
    v = 1.5 * fres * _room(V - 2 * (V * nn).sum(1)[:, None] * nn)
    V = V / glass + (c / glass - np.sqrt(1 - (1 - c * c) / glass ** 2))[:, None] * nn
    dots = np.zeros(len(P), np.int64)                                         # 1: a pip on this side, 2: one on the far side, seen through it
    if die >= 0:
        dots[_pip(P, who, M)] = 1
    power, thru, at, key = 1 - fres, np.zeros(len(P), F), np.zeros((len(P), 2), F), who.astype(np.int64)
    for bounce in range(6):
        dn = V @ N.T
        with np.errstate(divide="ignore", invalid="ignore"):
            q = np.where(dn > 1e-4, (far - P @ N.T) / dn, 99)
        i = q.argmin(1)
        if bounce < (3 if fine else 2):
            key = key * 97 + i
        P = P + V * np.maximum(q[np.arange(len(q)), i], 0)[:, None]
        if die >= 0 and bounce == 0:
            dots[(dots == 0) & _pip(P, i, M)] = 2
        nn = N[i]
        c = (V * nn).sum(1)
        s2 = glass ** 2 * (1 - c * c)
        T = glass * V - (glass * c - np.sqrt(np.maximum(1 - s2, 0)))[:, None] * nn
        out = s2 < 1
        back = out & (T[:, 2] < -0.05)                                        # it leaves at the back: there is the page
        if bounce == 0:                                                       # (and a little of it is always seen through the back, or nobody would believe that it is clear)
            soft = V.copy()
            at, thru = P[:, :2] - (0, low) + soft[:, :2] * 2.6, np.full(len(P), 0.30, F)
        go = np.where(back, power * 0.9, 0)
        at = np.where((go > thru)[:, None], P[:, :2] - (0, low) + T[:, :2] * 1.1, at)
        thru = np.maximum(thru, go)
        v = v + np.where(out & ~back, power * (0.10 + 1.35 * _room(T)) * np.where(T[:, 2] > 0.95, 0.15, 1.0), 0)
        power = np.where(out, power * 0.12, power * 0.97)
        V = V - 2 * c[:, None] * nn
        P = P - nn * 1e-4
    if die >= 0:
        key = key * 3 + dots
        v = np.where(who < 6, 0.58 * v, v)                                    # (its broad sides stay calm, or the pips are lost in the lamps)
        v, thru = np.where(dots > 0, np.where(dots == 1, 2.0, 1.2), v), np.where(dots > 0, 0, thru)
        who = who * 3 + np.where(dots == 1, 1, 0)
    full = lambda q, none: (lambda A: (A.__setitem__(np.nonzero(hit)[0], q), A.reshape(n, n))[1])(np.full(n * n, none, q.dtype))
    cv = anim.opencv()

    def rings(W, grow, k=0.55, near=1.0):
        J, I = np.nonzero(W.any(1))[0], np.nonzero(W.any(0))[0]
        y0, y1, x0, x1 = max(0, J[0] - 4), min(n, J[-1] + 5), max(0, I[0] - 4), min(n, I[-1] + 5)
        out = []
        for r in _over(gauss(W[y0:y1, x0:x1].astype(float), k) - grow, 0.0):
            if len(r) < 4:
                continue
            r = np.array(r, F)
            if cv is not None:
                r = cv.approxPolyDP(r.reshape(-1, 1, 2), near * max(0.5, n / 400), True)[:, 0]
            if len(r) > 2:
                out.append((r + (x0 - (n - 1) / 2, y0 - (n - 1) / 2)) * F(u))
        return out
    K, front, val, t_ = full(key, -1), full(who.astype(np.int64), -1), full(v.astype(F), 0), full(thru.astype(F), 0)
    ax, ay, S = full(at[:, 0].astype(F), 0), full(at[:, 1].astype(F), 0), []
    for M, least in ((front, 3), (K, max(5, n * n * (0.00012 if fine else 0.00022)))):               # the facets of its front, and in them what is seen of its back
        if fine and M is front:
            true, line = _true(N, far, low)
        ids, inv, cnt = np.unique(M, return_inverse=True, return_counts=True)
        inv = inv.reshape(n, n)
        mean = [np.bincount(inv.ravel(), q.ravel(), len(ids)) / cnt for q in (val, t_, ax, ay)]
        for j in np.argsort(-cnt):
            if ids[j] < 0 or cnt[j] < least:
                continue
            f = (math.sin(float(ids[j] % 9973) * 12.9898) * 43758.5453) % 1.0
            R = rings(inv == j, 0.36, 0.55, 0.3 if die >= 0 and mean[0][j] > 1.1 else 1.0)
            if fine:                                                          # every edge of a facet is straight, from corner to corner
                if M is front:
                    R = [true[int(ids[j])].astype(F)] if int(ids[j]) in true else []
                else:
                    w = int(ids[j])                                           # (front, then the facets inside, one after the other: as they were counted in key)
                    f_, way = w // 97 ** 3, (w // 97 ** 2 % 97, w // 97 % 97, w % 97)
                    edge = true.get(f_)
                    R = [_seen(N, far, low, glass, edge, f_, way)] if edge is not None else []
                    R = [q.astype(F) for q in R if _wide(q)]
            if R:
                S.append((R, *(float(q[j]) for q in mean), int(f * 601) % 6 if M is K and f < (0.20 if fine else 0.13 if die < 0 else 0.05) and mean[0][j] > 0.3 else -1))
    return ([line] if fine else rings(hit.reshape(n, n), 0.42), S) if hit.any() else ([], [])


SPLIT = (2.407, 2.425, 2.449)                                                # red, green and blue light are not bent alike: that is where the colours of a diamond come from


def _lamps(R):
    """The room a diamond is photographed in: soft boxes with bright middles, some small hard lamps between, a dim wall, and the dark shape of whoever looks."""
    x, up, z = R[:, 0], -R[:, 1], R[:, 2]
    s = lambda a, b, q: (lambda w: w * w * (3 - 2 * w))(np.clip((q - a) / (b - a), 0, 1))
    v = 0.10 + 0.17 * s(-0.9, 0.9, up) + 0.07 * np.sin(4.1 * x + 2.2 * up + 0.5)
    v = v + 1.75 * s(0.16, 0.42, up) * (1 - s(0.74, 0.98, up)) * (0.55 + 0.45 * np.cos(3.4 * x + 0.6))
    v = v + 1.60 * s(0.46, 0.62, np.abs(x)) * (1 - s(0.78, 0.94, np.abs(x))) * s(-0.7, -0.2, up)
    v = v + 0.85 * s(0.22, 0.45, -up) * (1 - s(0.60, 0.85, -up))
    a = np.arctan2(up, x)
    v = v + 3.2 * np.clip(np.cos(9 * a + 0.8), 0, 1) ** 10 * s(0.35, 0.55, np.hypot(x, up)) * (1 - s(0.75, 0.95, np.hypot(x, up)))
    return np.maximum(0.02, v * (1 - 0.72 * s(0.90, 0.985, z)))


def _light(N, far, low, glass, X, Y, turns=3):
    """One colour of light through a cut stone: (which of the places X, Y lie on it, how bright, its way through the facets as one number, how much of the page is seen and where)."""
    O = np.stack([X, Y + F(low), np.full(len(X), 3, F)], 1).astype(F)
    V = np.zeros_like(O)
    V[:, 2] = -1
    with np.errstate(divide="ignore", invalid="ignore"):
        dn = V @ N.T
        q = (far - O @ N.T) / dn
    a, b = np.where(dn < 0, q, -9), np.where(dn > 0, q, 99)
    enter, leave = a.max(1), b.min(1)
    hit = enter < leave
    who = a.argmax(1)[hit]
    P, V, nn = O[hit] + V[hit] * enter[hit][:, None], V[hit], N[who]
    c = -(V * nn).sum(1)
    f0 = ((glass - 1) / (glass + 1)) ** 2
    fres = f0 + (1 - f0) * (1 - c) ** 5
    v = fres * _lamps(V - 2 * (V * nn).sum(1)[:, None] * nn)
    V = V / glass + (c / glass - np.sqrt(1 - (1 - c * c) / glass ** 2))[:, None] * nn
    power, thru, at, key = 1 - fres, np.zeros(len(P), F), np.zeros((len(P), 2), F), who.astype(np.int64)
    for bounce in range(9):
        dn = V @ N.T
        with np.errstate(divide="ignore", invalid="ignore"):
            q = np.where(dn > 1e-4, (far - P @ N.T) / dn, 99)
        i = q.argmin(1)
        if bounce < turns:
            key = key * 97 + i
        P = P + V * np.maximum(q[np.arange(len(q)), i], 0)[:, None]
        nn = N[i]
        c = (V * nn).sum(1)
        s2 = glass ** 2 * (1 - c * c)
        k = np.sqrt(np.maximum(1 - s2, 0))
        T = glass * V - (glass * c - k)[:, None] * nn
        out = s2 < 1
        rs, rp = ((glass * c - k) / (glass * c + k + 1e-6)) ** 2, ((glass * k - c) / (glass * k + c + 1e-6)) ** 2
        back = np.where(out, 0.5 * (rs + rp), 1.0)                            # what is thrown back inside
        gone = power * (1 - back)
        behind = T[:, 2] < -0.05
        v = v + np.where(out & ~behind, gone * _lamps(T), 0)
        go = np.where(out & behind, gone, 0)
        at = np.where((go > thru)[:, None], P[:, :2] - (0, low) + T[:, :2] * 1.1, at)
        thru = np.maximum(thru, go)
        power = power * back * 0.985
        V = V - 2 * c[:, None] * nn
        P = P - nn * 1e-4
    v = v + 0.16 * power                                                      # (what still runs about in it)
    return hit, v, key, thru, at


@functools.lru_cache(maxsize=700)
def _gem(step, many, n):
    """A diamond at a step of an eighth of a turn: (its outline, [(ring, (red, green, blue), how much of the page is seen through it, where)]). Each piece is where all three colours
    take one way each, so its borders are exact, and along them the colours part."""
    from .solids import _facets, _turn
    (N, far), M, low = _facets(), _turn(step / many * TAU / 8, 0.40), 0.20
    N, far = (M @ N.T).T.astype(F), np.asarray(far, F)
    g = ((np.arange(n) - (n - 1) / 2) * 2.5 / n).astype(F)
    X, Y = (q.ravel() for q in np.meshgrid(g, g))
    near = X * X + Y * Y < 1.30
    L = [_light(N, far, low, q, X[near], Y[near]) for q in SPLIT]
    true, line = _true(N, far, low)
    K, V = [q[2] for q in L], np.stack([q[1] for q in L], 1)
    thru, at, S = L[1][3], L[1][4], []
    big = [q // 97 ** 2 for q in K]                                           # first broad pieces, then the fine ones over them: where one is too small to be cut, something like it is there
    for keys, turns, least in (([big[1]], 1, n * n * 0.00010), (K, 3, n * n * 0.000045)):
        ids, inv, cnt = np.unique(np.stack(keys, 1), axis=0, return_inverse=True, return_counts=True)
        inv = inv.ravel()
        mean = [np.bincount(inv, q, len(ids)) / cnt for q in (*V.T, thru, at[:, 0], at[:, 1])]
        for j in np.argsort(-cnt):
            if cnt[j] < least:
                break
            r = None
            for k, glass in zip(ids[j], SPLIT if turns == 3 else SPLIT[1:2]):
                k, way = int(k), []
                for _ in range(turns):
                    way.append(k % 97)
                    k //= 97
                r = true.get(k) if r is None else r
                if r is None or len(r) < 3:
                    break
                r = _seen(N, far, low, glass, r, k, way[::-1])
            if r is not None and _wide(r):
                S.append((r.astype(F), tuple(float(q[j]) for q in mean[:3]), *(float(q[j]) for q in mean[3:])))
    return line, S


def lay(P, x, y, r, step, many, C, n, roll, page=None, live=False, die=-1):
    """One at (x, y). C: its shades, dark to light; page: (rows of the colours of the page, how many of them for a unit, ..) as orbs.about() gives them."""
    crisp = CRISP.get()
    crisp = die < 0 and (params.get().word_set >= 48 if crisp is None else crisp)
    line, S = _gem(step, many, 420 if n > 300 else 300) if crisp else _cut(step, many, n, die)
    co, si = r * math.cos(roll), r * math.sin(roll)
    A = np.array([[co, si], [-si, co]], F)
    place = lambda R: [q @ A + (F(x), F(y)) for q in R] if live else [(q @ A + (F(x), F(y))).tolist() for q in R]
    clear = C[0] == "#39424F"                                                 # (without a colour of its own)
    ramp = ("#05080B", "#1F2C35", "#5A707B", "#A9C0C8", "#E6F2F5", "#FFFFFF", "#FFFFFF") if clear else (mix(C[0], "#000000", 0.55), C[0], C[1], C[2], C[3], C[4], "#FFFFFF")
    own = np.array((244, 252, 255) if clear else hex_to_rgb(mix(C[3], C[4], 0.5)), float) / 255
    rows = page[0] if page else None

    def behind(a, b):
        if rows is None:
            return np.array([0.34, 0.38, 0.42])
        px, py = x + a * co - b * si, y + a * si + b * co
        h, w = len(rows), len(rows[0])
        j, i = int(abs(py * page[1])), int(abs(px * page[1]))                 # (past its edge it goes on as in a mirror)
        return np.array(rows[h - 1 - abs(h - 1 - j % (2 * h - 1))][w - 1 - abs(w - 1 - i % (2 * w - 1))])
    hexed = lambda q: "#%02X%02X%02X" % tuple(int(255 * max(0.0, min(1.0, v)) + 0.5) for v in q)
    if crisp:
        tint = np.ones(3) if clear else np.array(hex_to_rgb(C[2]), float) / 255
        P.append((place([line]), hexed(0.10 * (0.4 + 0.6 * tint))))
        for r_, V_, t, a, b in S:
            q = np.array(V_)
            g = float(q.mean())
            q = np.maximum(g + (q - g) * 1.4 / (1 + 0.8 * abs(q - g).max()), 0.0)                            # (a little more of the colours than there is)
            q = 1 - np.exp(-1.75 * q)                                         # as film takes it: soft in the lights, clear in the darks
            q = q ** 1.9 * (2.15 - 1.12 * q)
            if clear:
                q = q * (0.965, 0.985, 1.0) + (0.006, 0.010, 0.016)
            else:
                w = float(q.mean())
                q = q * (tint ** (1.5 - 1.2 * w)) * 1.15 + max(0.0, w - 0.72) * 1.6
            t = min(0.8, t) * (1 - min(1.0, g))
            q = q + t * behind(a, b) * (0.30 if clear else 0.35 * tint)
            P.append((place([r_]), hexed(q)))
        return
    P.append((place(line), ramp[1]))
    for R, v, t, a, b, fire in S:
        if die >= 0 and v > 1.1:                                              # the pips: on this side, and on the far side
            P.append((place(R), ("#0B0E12" if clear else "#FFFFFF") if v > 1.6 else mix(C[1], "#0B0E12", 0.3) if clear else mix(C[4], "#FFFFFF", 0.35)))
            continue
        v = max(0.0, min(0.999, 1.15 * v - 0.03))
        k = v * (len(ramp) - 1)
        q = np.array(hex_to_rgb(mix(ramp[int(k)], ramp[int(k) + 1], k - int(k))), float) / 255
        t = min(0.85, t) * (1 - v ** 1.5)
        q = q * (1 - t) + t * (behind(a, b) * (0.25 + 0.95 * own) + 0.06 * own)
        if die >= 0 and not clear:
            q = q * 0.86 + 0.24 * np.array(hex_to_rgb(C[2]), float) / 255     # (there is more of its colour in so much of it)
        if fire >= 0 and clear:
            q = 0.35 * q + 0.65 * np.array(hex_to_rgb(FIRE[fire]), float) / 255
        P.append((place(R), hexed(q)))


def die(P, x, y, r, t, own, C, turns, page=None, live=0):
    """A die of clear resin that tumbles in the air. live: for a frame of a video, the short side of the page."""
    cv, many = anim.opencv() is not None, 110 if live else 24
    w = (turns * (t or 0.0) + (own % 997) / 997) % 1.0
    lay(P, x, y, 1.12 * r, int(w * many + 0.5) % many, many, C, ((170 if r > 0.055 * live else 120) if live else 360) if cv else 120, 0.0, page, bool(live), own % 4)


def ball(x, y, r, kind, glass, no, t, page, live=False):
    was = CRISP.set(getattr(glass, "crisp", None))
    try:
        return _ball(x, y, r, kind, glass, no, t, page, live)
    finally:
        CRISP.reset(was)


def _ball(x, y, r, kind, glass, no, t, page, live):
    """One of the things round a metal logo: a diamond or a die."""
    from . import bling
    a, b, P = glass.turn[0][0], glass.turn[no % 64][1], []
    tints = getattr(glass, "tints", None)
    hue = ("ruby", "sapphire", "emerald", "purple", "canary", "pink")
    if tints:
        c = "#%02X%02X%02X" % tuple(int(q) for q in tints[no % 64])
        C = [mix(c, "#000000", 0.75), mix(c, "#000000", 0.45), c, mix(c, "#FFFFFF", 0.25), mix(c, "#FFFFFF", 0.6), "#FFFFFF"]
    else:
        C = bling.STONE["diamond" if (b < 0.65 or a < 0.4) and kind == "diamond" else hue[int((b if a > 0.45 else a / 0.45) * 5.99)]]
    m, own = glass.m if live else 0, int(glass.turn[no % 64][0] * 99991)
    if kind == "iced":                                                        # a dollar bill (icedbill.py)
        from . import things
        from .icedbill import iced
        tok = things.LIVE.set(m)
        try:
            iced(P, x, y, r, t, own, bling.STONE["diamond" if b < 0.7 else "emerald"], anim.per_loop(7.0), "stones" if a < 0.5 else "gold" if a < 0.75 else ("stones", "gold", "chrome")[own % 3])
        finally:
            things.LIVE.reset(tok)
        return P
    if kind == "dice":
        die(P, x, y, r, t, own, C, anim.per_loop(7.0), page, m)
        return P
    many = 90 if live else 12
    w = (2 * anim.per_loop(7.0) * t + own % 997 / 997) % 1.0
    cv = anim.opencv() is not None
    lay(P, x, y, 1.12 * r, int(w * many + 0.5) % many, many, C, (190 if r > 0.055 * m else 130) if live and cv else 360 if cv else 130, 0.3 * (2 * b - 1) + 0.07 * math.sin(TAU * w / 2), page, live)
    return P
