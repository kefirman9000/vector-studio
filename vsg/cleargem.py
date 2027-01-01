"""Cut diamonds that hover in the air and are clear: light is followed through the true shape (solids._facets), and every facet, with each facet of the back that is seen in it, becomes
one flat piece with straight edges. Some throw the lamps of the room back, some are dark, and through the others the page behind it is seen, bent and upside down. No line round it."""
import functools
import math

import numpy as np

from . import anim
from .core import hex_to_rgb, mix

F, TAU = np.float32, math.tau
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


@functools.lru_cache(maxsize=700)
def _cut(step, many, n, die=-1):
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
        if bounce < 2:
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
    for M, least in ((front, 3), (K, max(5, n * n * 0.00022))):               # the facets of its front, and in them what is seen of its back
        ids, inv, cnt = np.unique(M, return_inverse=True, return_counts=True)
        inv = inv.reshape(n, n)
        mean = [np.bincount(inv.ravel(), q.ravel(), len(ids)) / cnt for q in (val, t_, ax, ay)]
        for j in np.argsort(-cnt):
            if ids[j] < 0 or cnt[j] < least:
                continue
            f = (math.sin(float(ids[j] % 9973) * 12.9898) * 43758.5453) % 1.0
            R = rings(inv == j, 0.36, 0.55, 0.3 if die >= 0 and mean[0][j] > 1.1 else 1.0)
            if R:
                S.append((R, *(float(q[j]) for q in mean), int(f * 601) % 6 if M is K and f < (0.13 if die < 0 else 0.05) and mean[0][j] > 0.3 else -1))
    return (rings(hit.reshape(n, n), 0.42), S) if hit.any() else ([], [])


def lay(P, x, y, r, step, many, C, n, roll, page=None, live=False, die=-1):
    """One at (x, y). C: its shades, dark to light; page: (rows of the colours of the page, how many of them for a unit, ..) as orbs.about() gives them."""
    line, S = _cut(step, many, n, die)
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
