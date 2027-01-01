"""Fewer points, same picture: outlines that carry a point every pixel or so are drawn again with only the points that the eye could miss.
Large shapes cut out of many others (shaded letters above all) otherwise make files of fifty megabytes and more."""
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
    who = np.repeat(np.arange(len(lo)), hi - lo + 1)
    D = ((P - P[lo][who]) ** 2).sum(1)                                        # (a ring begins where it ends: cut it at the point farthest away)
    a, b = lo, hi
    live = np.ones(len(a), bool)
    first = True
    while len(a):
        m = b - a + 1
        off = np.concatenate([[0], np.cumsum(m)])
        seg = np.repeat(np.arange(len(a)), m)
        i = np.arange(off[-1]) - off[:-1][seg] + a[seg]
        if first:
            d = D[i]
        else:
            A, V = P[a][seg], (P[b] - P[a])[seg]
            L = (V * V).sum(1)
            t = np.clip(((P[i] - A) * V).sum(1) / np.where(L > 0, L, 1), 0, 1)
            d = ((P[i] - A - V * t[:, None]) ** 2).sum(1)
        top = np.maximum.reduceat(d, off[:-1])
        hit = np.flatnonzero((d == top[seg]) & (top[seg] > (0 if first else tol * tol)))
        s, k = np.unique(seg[hit], return_index=True)
        mid = i[hit[k]]
        keep[mid] = True
        a, b = np.concatenate([a[s], mid]), np.concatenate([mid, b[s]])
        live = b - a > 1
        a, b = a[live], b[live]
        first = False
    return keep


def paths(all_, tol, least=10):
    """Thin the outlines of these paths, where they are: rings of straight lines with at least so many points."""
    rings, pts, at = [], [], [0]
    for p in all_:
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
                pts += [c[1:] for c in C[i:j]]
                pts.append(C[i][1:])
                at.append(len(pts))
            i = max(j, i + 1)
    if not rings:
        return
    at = np.array(at)
    keep = _few(np.array(pts, float), at, tol)
    new = {}
    for (p, i, j), a, b in zip(rings, at[:-1], at[1:] - 1):
        k = np.flatnonzero(keep[a:b])
        if len(k) >= 3:
            new.setdefault(id(p), (p, []))[1].append((i, j, k))
    for p, L in new.values():
        C, out, z = p.cmds, [], 0
        for i, j, k in L:
            out += C[z:i]
            out += [C[i + q] for q in k]
            z = j
        p.cmds = out + C[z:]


def drawing(doc):
    """Thin a whole drawing, by no more than a quarter of a pixel on a page of 5600; a heavy one is also written in tenths of a pixel, not in hundredths."""
    if not on():
        return
    P = list({id(s.path): s.path for _n, L in doc.layers for s in L}.values())
    paths(P, 0.25 * max(doc.width, doc.height) / 5600)
    if max(doc.width, doc.height) >= 3000 and sum(len(p.cmds) for p in P) > FULL:
        for p in P:
            p.cmds = [(c[0], *[round(v, 1) for v in c[1:]]) for c in p.cmds]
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
