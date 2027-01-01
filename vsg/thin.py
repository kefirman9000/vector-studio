"""Fewer points, same picture: outlines that carry a point every pixel or so are drawn again with only the points that the eye could miss.
Large shapes cut out of many others (shaded letters above all) otherwise make files of fifty megabytes and more."""
from itertools import islice

import numpy as np

from . import params

SINCE = 37                         # params.word_set from which on designs are thinned: those made before stay as they are, to the last point
FULL = 1_500_000                   # a drawing with more points than this is heavy


def on():
    return params.get().word_set >= SINCE


def _few(P, at, tol):
    """Which points of many closed rings to keep (Douglas and Peucker, for all rings at once). at: where each begins, and the end."""
    n, lo, hi = len(P), at[:-1], at[1:] - 1
    keep = np.zeros(n, bool)
    keep[lo] = keep[hi] = True
    x, y = P[:, 0].copy(), P[:, 1].copy()
    m = hi - lo + 1
    dx, dy = x - np.repeat(x[lo], m), y - np.repeat(y[lo], m)                 # (a ring begins where it ends: cut it at the point farthest away)
    dx *= dx; dy *= dy
    dx += dy
    a, b, D, limit = lo, hi, dx, 0
    while len(a):
        m = b - a + 1
        off = np.concatenate([[0], np.cumsum(m)])
        i = np.arange(off[-1]) + np.repeat(a - off[:-1], m)
        if D is not None:
            d, D = D[i], None
        else:
            xa, ya = x[a], y[a]
            vx, vy = x[b] - xa, y[b] - ya
            L = vx * vx + vy * vy
            L = np.where(L > 0, L, 1)
            px, py, vx, vy = x[i], y[i], np.repeat(vx, m), np.repeat(vy, m)
            px -= np.repeat(xa, m); py -= np.repeat(ya, m)
            t = px * vx
            t += py * vy
            t /= np.repeat(L, m)
            np.maximum(t, 0, out=t); np.minimum(t, 1, out=t)
            vx *= t; vy *= t
            px -= vx; py -= vy
            px *= px; py *= py
            px += py
            d = px
        top = np.maximum.reduceat(d, off[:-1])
        hit = np.flatnonzero(d == np.repeat(np.where(top > limit, top, -1.0), m))
        s = np.searchsorted(off, hit, "right") - 1
        new = np.ones(len(s), bool)                                           # (of equals the first)
        new[1:] = s[1:] != s[:-1]
        s, mid = s[new], i[hit[new]]
        keep[mid] = True
        a, b = np.concatenate([a[s], mid]), np.concatenate([mid, b[s]])
        live = b - a > 1
        a, b = a[live], b[live]
        limit = tol * tol
    return keep


def paths(all_, tol, least=10):
    """Thin the outlines of these paths, where they are: rings of straight lines with at least so many points."""
    rings, X, Y, at = [], [], [], [0]
    for p in all_:
        long = (p.known() or (None,))[0]
        if long is not None and long < least:                                 # (thousands of little pieces)
            continue
        C, i, n = p.cmds, 0, len(p.cmds)
        while i < n:
            if C[i][0] != "M":
                i += 1
                continue
            j = i + 1
            while j < n and C[j][0] == "L" and len(C[j]) == 3:
                j += 1
            if j < n and C[j][0] == "Z" and j - i >= least:
                rings.append((p, i, j))
                _op, u, v = zip(*C[i:j], C[i])
                X += u
                Y += v
                at.append(len(X))
            i = max(j, i + 1)
    if not rings:
        return
    at = np.array(at)
    keep = _few(np.stack([np.array(X, float), np.array(Y, float)], 1), at, tol)
    new = {}
    for (p, i, j), a, b in zip(rings, at[:-1].tolist(), (at[1:] - 1).tolist()):
        k = np.flatnonzero(keep[a:b])
        if len(k) >= 3:
            new.setdefault(id(p), (p, []))[1].append((i, j, k.tolist()))
    for p, L in new.values():
        C, out, z = p.cmds, [], 0
        for i, j, k in L:
            out += C[z:i]
            if len(k) == j - i:
                out += C[i:j]
            else:
                out += [C[i + q] for q in k]
            z = j
        out += C[z:]
        p.cmds = out


def _tenths(cmds):
    """Every number of a path rounded to tenths, as round(v, 1) does it."""
    V = [v for c in cmds for v in c[1:]]
    a = np.array(V, float)
    b = a * 10
    near = np.rint(b)
    out = (near / 10).tolist()
    for i in np.flatnonzero((np.abs(np.abs(b - near) - 0.5) < 1e-3) | (near == 0)).tolist():      # right in the middle between two
        out[i] = round(V[i], 1)
    it = iter(out)
    return [(c[0], *islice(it, len(c) - 1)) for c in cmds]


def drawing(doc):
    """Thin a whole drawing, by no more than a quarter of a pixel on a page of 5600; a heavy one is also written in tenths of a pixel, not in hundredths."""
    if not on():
        return
    P = list({id(s.path): s.path for _n, L in doc.layers for s in L}.values())
    paths(P, 0.25 * max(doc.width, doc.height) / 5600)
    if max(doc.width, doc.height) >= 3000 and sum(len(p.cmds) for p in P) > FULL:
        for p in P:
            p.cmds = _tenths(p.cmds)
        if params.get().word_set >= 41:
            lighter(P, max(doc.width, doc.height) / 5600)


def lighter(P, unit, most=36e6):
    """The very heaviest drawings lose their finest dust: specks that are hardly larger than a point of the picture, the smallest first."""
    weigh = lambda c: {"M": 13, "L": 12.5, "C": 38, "Z": 1}.get(c[0], 13)
    have = sum(weigh(c) for p in P for c in p.cmds)
    if have <= most:
        return
    small = []                                                                # (how large, how heavy, where)
    for no, p in enumerate(P):
        C, i = p.cmds, 0
        while i < len(C):
            j = i + 1
            while j < len(C) and C[j][0] != "M":
                j += 1
            if j - i < 9:
                xs, ys = [c[-2] for c in C[i:j] if len(c) > 2], [c[-1] for c in C[i:j] if len(c) > 2]
                small.append((max(max(xs) - min(xs), max(ys) - min(ys)), sum(weigh(c) for c in C[i:j]), no, i, j))
            i = j
    small.sort()
    gone = {}
    for size, heavy, no, i, j in small:
        if have <= most or size > 7 * unit:
            break
        have -= heavy
        gone.setdefault(no, []).append((i, j))
    for no, L in gone.items():
        C, out, at = P[no].cmds, [], 0
        for i, j in sorted(L):
            out += C[at:i]
            at = j
        P[no].cmds = out + C[at:]
