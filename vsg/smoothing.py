"""Rounds off curves that were drawn with too few points: a wavy band made of short straight pieces shows little corners
when it is seen large. Runs of points that bend gently and steadily become real curves through the same points;
true corners, straight edges, pixels and hand-cut zigzags stay exactly as they are."""
import math
from operator import add, sub

from .core import Path

TURN = math.radians(34)          # a sharper bend than this is a corner that belongs there
SKIP = {"gems", "subway"}        # cut stones and transit maps: their angles are meant


def _runs(P, closed, lim):
    """For every point: does the outline pass through it as one steady curve?"""
    n = len(P)
    hypot, atan2 = math.hypot, math.atan2
    dx = [q[0] - p[0] for p, q in zip(P, P[1:])] + [P[0][0] - P[-1][0]]       # side i goes from point i to the next one
    dy = [q[1] - p[1] for p, q in zip(P, P[1:])] + [P[0][1] - P[-1][1]]
    L = [hypot(x, y) for x, y in zip(dx, dy)]
    T = [0.0] * n
    ok = [False] * n
    some = 0
    for i in range(0 if closed else 1, n if closed else n - 1):
        a, b = L[i - 1], L[i]
        if a < 1e-6 or b < 1e-6 or a > 4.5 * b or b > 4.5 * a:
            continue
        ux, uy, vx, vy = dx[i - 1], dy[i - 1], dx[i], dy[i]
        t = T[i] = atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        if -TURN < t < TURN:
            ok[i] = True
            some += 1
    if some < 4:                                                              # too few for a curve
        return [False] * n, L
    good = [False] * n
    for i in range(n):                                                        # the bend changes little from point to point
        j = i - 1
        if ok[i] and ok[j]:
            t, u = T[i], T[j]
            if abs(t - u) <= 0.6 * max(abs(t), abs(u)) + 0.055:
                good[i] = good[j] = True
    # runs of at least four such points, one of them bent enough to be seen as a corner
    keep = [False] * n
    start = next((i for i in range(n) if not good[i]), None)
    if start is None:
        idx = [list(range(n))]
    else:
        idx, cur = [], []
        for q in range(n + 1):
            i = (start + q) % n
            if good[i] and q < n:
                cur.append(i)
            else:
                if cur:
                    idx.append(cur)
                cur = []
    for R in idx:
        if len(R) >= 4 and max(min(L[i - 1], L[i]) * abs(T[i]) / 8 for i in R) > lim:
            for i in R:
                keep[i] = True
    return keep, L


def _fix(sub, closed, lim, eps):
    """sub: [(kind, end point, handles)], the first entry is the start. Returns new commands or None."""
    P = [q[1] for q in sub]
    wrap = closed and len(P) > 2 and math.hypot(P[0][0] - P[-1][0], P[0][1] - P[-1][1]) < eps
    pts = P[:-1] if wrap else P
    n = len(pts)
    if n < 6:
        return None
    keep, L = _runs(pts, closed, lim)
    if not any(keep):
        return None

    def tangent(i):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[(i + 1) % n]
        a, b = L[i - 1], L[i]
        x, y = (x1 - x0) / a * b + (x2 - x1) / b * a, (y1 - y0) / a * b + (y2 - y1) / b * a
        d = math.hypot(x, y) or 1.0
        return x / d, y / d
    tan = {i: tangent(i) for i in range(n) if keep[i]}
    out = [("M", *pts[0])]
    for i in range(1, n + (1 if closed else 0)):
        a, b = i - 1, i % n
        q = sub[i] if i < len(sub) else None
        if (a in tan or b in tan) and L[a] > eps and (q is None or _flat(sub[i - 1], q)):
            (x1, y1), (x2, y2) = pts[a], pts[b]
            d = L[a]
            cx, cy = (x2 - x1) / d, (y2 - y1) / d
            mirror = lambda t: (2 * (cx * t[0] + cy * t[1]) * cx - t[0], 2 * (cx * t[0] + cy * t[1]) * cy - t[1])
            t1 = tan.get(a) or mirror(tan[b])
            t2 = tan.get(b) or mirror(tan[a])
            out.append(("C", x1 + t1[0] * d / 3, y1 + t1[1] * d / 3, x2 - t2[0] * d / 3, y2 - t2[1] * d / 3, x2, y2))
        elif q is None:                                                       # the closing side
            pass
        elif q[0] == "C":
            out.append(("C", *q[2], *q[1]))
        else:
            out.append(("L", *q[1]))
    if closed:
        out.append(("Z",))
    return out


def _flat(a, b):
    """A straight side, or a curve piece whose handles are so short that it looks like one."""
    if b[0] != "C":
        return True
    (x0, y0), (x1, y1), h = a[1], b[1], b[2]
    d = math.hypot(x1 - x0, y1 - y0) * 0.19
    return math.hypot(h[0] - x0, h[1] - y0) < d and math.hypot(h[2] - x1, h[3] - y1) < d


def _some_flat(sub):
    """Is one of these sides straight, or as good as straight? (_flat for them all)"""
    hypot, (x0, y0) = math.hypot, sub[0][1]
    for op, (x1, y1), h in sub[1:]:
        if op != "C":
            return True
        d = hypot(x1 - x0, y1 - y0) * 0.19
        if hypot(h[0] - x0, h[1] - y0) < d and hypot(h[2] - x1, h[3] - y1) < d:
            return True
        x0, y0 = x1, y1
    return False


def _long(cmds):
    """Has the path a part with six points or more? (the others are never touched)"""
    n = 0
    for c in cmds:
        op = c[0]
        if op == "L" or op == "C":
            n += 1
            if n >= 6:
                return True
        else:
            n = 1 if op == "M" else 0
    return False


def refine(doc, style=""):
    """Smooth every outline of a finished design that needs it."""
    if style in SKIP or getattr(doc, "fine", False):                          # (fine: shading in many thin steps, one frame of a video)
        return
    m = min(doc.width, doc.height)
    lim, eps, least = m * 0.00022, m * 1e-5, m * 0.0035
    done = {}
    for _name, shapes in doc.layers:
        for sh in shapes:
            c = sh.path.cmds
            if len(c) < 6:
                continue
            key = id(sh.path)
            if key in done:
                sh.path = done[key][1]
                continue
            if (sh.path.known() or (None,))[0] == 4 or not _long(c):
                done[key] = (sh.path, sh.path)
                continue
            new, touched, at, n = [], False, 0, len(c)                        # new: everything up to here as it was, and what was made smooth
            i = 0
            while i < n:
                j = i + 1
                while j < n and c[j][0] in "LC":
                    j += 1
                closed = j < n and c[j][0] == "Z"
                if j - i >= 6:
                    part = c[i:j]
                    # nothing to do where the points already lie close together
                    x = [q[-2] for q in part]
                    y = [q[-1] for q in part]
                    if max(map(add, map(abs, map(sub, x[1:], x)), map(abs, map(sub, y[1:], y)))) > least:
                        line = [("M", (x[0], y[0]), None)] + [("C", q[5:], q[1:5]) if q[0] == "C" else ("L", q[1:], None) for q in part[1:]]
                        if _some_flat(line):
                            r = _fix(line, closed, lim, eps)
                            if r:
                                new += c[at:i]
                                new += r
                                touched, at = True, j + closed
                i = j + closed
            new += c[at:]
            p = Path(new) if touched else sh.path
            done[key] = (sh.path, p)
            sh.path = p
