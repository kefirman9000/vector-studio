"""Tidier vector files. The picture stays as it is; only the file changes: what can't be seen goes, long rows of tiny straight lines become a few
curves, and the shapes stand in named groups instead of one long list. Used for SVG, EPS and PDF when a design is saved."""
import numpy as np

from .core import Doc, Path, Shape

LEVELS = {"neat": "Tidy (recommended)", "few": "Fewest shapes (joins same colors)", "raw": "As drawn"}
_PLAIN = {"art": "Artwork", "tunnel": "Artwork", "pixels": "Artwork", "shapes": "Shapes", "x": "Artwork"}


# ------------------------------------------------------------------ fewer points
def _rings(path):
    """The path as [(points, closed)] where it is made of straight lines only; the others as their commands."""
    out, cur = [], None
    for c in path.cmds:
        if c[0] == "M":
            cur = [[(c[1], c[2])], False, None]
            out.append(cur)
        elif cur is None:
            return None
        elif c[0] == "L":
            if cur[1]:                                                        # goes on from where the last one closed
                cur = [[cur[0][0]], False, None]
                out.append(cur)
            (cur[2] if cur[2] is not None else cur[0]).append(c if cur[2] is not None else (c[1], c[2]))
        elif c[0] == "C":
            if cur[1]:
                cur = [[cur[0][0]], False, None]
                out.append(cur)
            if cur[2] is None:
                cur[2] = [("M", *cur[0][0])] + [("L", *p) for p in cur[0][1:]]
            cur[2].append(c)
        elif c[0] == "Z":
            cur[1] = True
    return out


def _beside(off):
    """For points that lie ring after ring in one table (ring k from off[k] to off[k + 1]): which ring each is in, the one before it and the one after."""
    size = np.diff(off)
    who = np.repeat(np.arange(len(size)), size)
    i = np.arange(off[-1])
    before, after = i - 1, i + 1
    full = size > 0
    before[off[:-1][full]] = off[1:][full] - 1
    after[off[1:][full] - 1] = off[:-1][full]
    return who, before, after


def _straight(P, off, closed, tol=0.006):
    """All rings without the points that lie on the line between their neighbours. -> (points, where each ring starts)"""
    size = np.diff(off)
    may = size > 3                                                            # the small ones stay as they are
    full = lambda off: off[:-1][np.diff(off) > 0]

    def drop(P, off, who, gone):
        off = np.concatenate([[0], np.cumsum(np.bincount(who[~gone], minlength=len(off) - 1))])
        return P[~gone], off
    who, a, b = _beside(off)
    twice = np.abs(P - P[a]).max(1) < 1e-6                                    # twice the same point
    first = np.zeros(len(P), bool)
    first[full(off)] = True
    twice &= may[who] & ~(first & ~closed[who])
    left = np.bincount(who[~twice], minlength=len(size))
    P, off = drop(P, off, who, twice & (left > 0)[who])
    for _ in range(2):
        size = np.diff(off)
        who, a, b = _beside(off)
        d, e = P[b] - P[a], P - P[a]
        long = np.hypot(d[:, 0], d[:, 1])
        far = np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]) / np.maximum(long, 1e-9)
        t = (d * e).sum(1) / np.maximum(long * long, 1e-12)
        gone = (far < tol) & (t > 0) & (t < 1) & (long > 1e-6)
        end = np.zeros(len(P), bool)
        end[full(off)] = True
        end[off[1:][size > 0] - 1] = True
        gone &= (may & (size >= 4))[who] & ~(end & ~closed[who])
        gone &= ~(gone[a] & (far > 1e-6))                                     # never two beside each other in one go, unless they are on the line to the hair
        left = np.bincount(who[~gone], minlength=len(size))
        gone &= (left >= 3)[who]
        if not gone.any():
            break
        P, off = drop(P, off, who, gone)
    return P, off


def _curves(X, Ts, Te, a, b, tol):
    """Pieces of a row of points, from a to b, with the directions they start (Ts) and end (Te) in -> (from, to, is it a curve, its two handles), in
    their order. All are fitted at once, and cut in two where that does not do. Between two points the old line counts as well, so that flat sides
    and blunt corners stay."""
    Q2 = np.empty((2 * len(X), 2))                                            # the points and the middles of the lines
    Q2[::2] = X
    Q2[1:-1:2] = (X[1:] + X[:-1]) / 2
    Q2[-1] = X[-1]
    done = []
    none = np.zeros((0, 2))
    Z = Q2[:, 0] + 1j * Q2[:, 1]                                              # (one number for x and y: a third of the work)
    X, Ts, Te = (q[:, 0] + 1j * q[:, 1] for q in (X, Ts, Te))
    dot = lambda p, q: p.real * q.real + p.imag * q.imag
    two = lambda q: np.stack([q.real, q.imag], 1)
    while len(a):
        short = b - a < 3
        if short.any():
            k = int(short.sum())
            done.append((a[short], b[short], np.zeros(k, bool), np.zeros((k, 2)), np.zeros((k, 2))))
            a, b = a[~short], b[~short]
            if not len(a):
                break
        size = 2 * (b - a) + 1
        at = np.concatenate([[0], np.cumsum(size)[:-1]])
        who = np.repeat(np.arange(len(a)), size)
        Q = Z[np.arange(len(who)) + (2 * a - at)[who]]
        step = np.zeros(len(Q))
        step[1:] = np.abs(Q[1:] - Q[:-1])
        step[at] = 0
        run = np.cumsum(step)
        run = run - run[at][who]
        total = np.maximum(run[at + size - 1], 1e-9)
        u = run / total[who]
        new = [[], []]
        for _round in range(3):
            A, D, t1, t2 = X[a], X[b], Ts[a], -Te[b]
            add = lambda v: np.add.reduceat(v, at)
            Aw = A[who]
            G, go = Q - Aw, (D - A)[who]                                      # all from its start
            v = 1 - u
            uu, vv = u * u, v * v
            b1, b2 = 3 * u * vv, 3 * uu * v
            b23 = uu * u + b2
            R = G - go * b23
            c00, c01, c11 = dot(t1, t1) * add(b1 * b1), dot(t1, t2) * add(b1 * b2), dot(t2, t2) * add(b2 * b2)
            r0, r1 = dot(t1, add(b1 * R)), dot(t2, add(b2 * R))
            det = c00 * c11 - c01 * c01
            good = np.abs(det) > 1e-9
            det = np.where(good, det, 1)
            l1, l2 = np.where(good, (r0 * c11 - r1 * c01) / det, 0), np.where(good, (c00 * r1 - c01 * r0) / det, 0)
            bad = ~good | (l1 < 1e-3 * total) | (l2 < 1e-3 * total) | (l1 > 1.5 * total) | (l2 > 1.5 * total)
            l1, l2 = np.where(bad, total / 3, l1), np.where(bad, total / 3, l2)
            h1, h2 = t1 * l1, t2 * l2
            p1, p2 = h1[who], h2[who]
            E = p1 * b1 + p2 * b2 - R
            err = np.abs(E)
            worst = np.maximum.reduceat(err, at)
            ok = worst <= tol
            if ok.any():
                done.append((a[ok], b[ok], np.ones(int(ok.sum()), bool), two((A + h1)[ok]), two((D + h2)[ok])))
            cut = ~ok & (worst > 8 * tol) if _round < 2 else ~ok              # no finer measuring helps those
            if cut.any():
                top = np.nonzero((err == worst[who]) & cut[who])[0]           # where it is off the most (the first such place)
                w, k = np.unique(who[top], return_index=True)
                j = (top[k] - at[w]) // 2
                n = b[w] - a[w]
                mid = a[w] + np.minimum(np.maximum(np.maximum(j, n // 4), 1), n - np.maximum(1, n // 4))
                new[0] += [a[w], mid]
                new[1] += [mid, b[w]]
            on = ~ok & ~cut
            if not on.any():
                break
            # the others: every point to the nearest place on the curve, and once more
            pb, pc = p1, go + p2
            d1 = 3 * (pb * vv + (pc - pb) * (2 * u * v) + (go - pc) * uu)
            d2 = 6 * ((pc - 2 * pb) * v + (go - 2 * pc + pb) * u)
            low = dot(d1, d1) + dot(E, d2)
            fine = np.abs(low) > 1e-9
            u = np.clip(u - np.where(fine, dot(E, d1) / np.where(fine, low, 1), 0), 0, 1)
            if not on.all():
                m = on[who]
                Q, u = Q[m], u[m]
                a, b, size, total = a[on], b[on], size[on], total[on]
                at = np.concatenate([[0], np.cumsum(size)[:-1]])
                who = np.repeat(np.arange(len(a)), size)
        a, b = (np.concatenate(q) if q else np.zeros(0, int) for q in new)
    if not done:
        return np.zeros(0, int), np.zeros(0, int), np.zeros(0, bool), none, none
    out = [np.concatenate(q) for q in zip(*done)]
    order = np.argsort(out[0], kind="stable")
    return tuple(q[order] for q in out)


def _fit(P, off, closed, tol):
    """Rings of points -> the commands of each, with curves where many short lines made one (tol 0: none)."""
    size, m = np.diff(off), len(off) - 1
    plan = (size >= 8) & bool(tol)
    first = np.full(m, -1)                                                    # its first piece
    if plan.any():
        who, pre, nxt = _beside(off)
        d = P[nxt] - P
        long = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)
        e = d / long[:, None]
        start, last = np.zeros(len(P), bool), np.zeros(len(P), bool)
        start[off[:-1][size > 0]] = True
        last[off[1:][size > 0] - 1] = True
        open_ = ~closed[who]
        after, la = e, long
        before, lb = e[pre], long[pre]
        k = np.nonzero(start & open_ & (size > 1)[who])[0]
        before[k], lb[k] = e[k], long[k]
        k = np.nonzero(last & open_ & (size > 1)[who])[0]
        after, la = after.copy(), la.copy()
        after[k], la[k] = e[k - 1], long[k - 1]
        corner = (before * after).sum(1) < 0.85                               # a turn of more than some 30 degrees
        T = before * la[:, None] + after * lb[:, None]                        # the nearer neighbour says more about the direction
        T = T / np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-9)[:, None]
        plan &= np.bincount(who[corner], minlength=m) <= 0.6 * size           # not: pixels, stars, zigzag
    R = np.nonzero(plan)[0]
    if len(R):
        # every ring as a row, a closed one from its first corner round to it again
        c = np.nonzero(corner)[0]
        s = np.zeros(m, int)
        w, k = np.unique(who[c], return_index=True)
        s[w] = c[k] - off[w]
        s[~closed] = 0
        n = size[R] + closed[R]
        at = np.concatenate([[0], np.cumsum(n)])
        row = np.repeat(np.arange(len(R)), n)
        i = np.arange(at[-1]) - at[row]
        J = off[R][row] + (i + s[R][row]) % size[R][row]
        lo, hi = i == 0, i == n[row] - 1
        X, co, op = P[J], corner[J], ~closed[R][row]
        Ts = np.where((co | (op & lo))[:, None], after[J], T[J])
        Te = np.where((co | (op & hi))[:, None], before[J], T[J])
        stop = np.nonzero(lo | hi | co)[0]
        a, b = stop[:-1], stop[1:]
        inside = row[a] == row[b]
        A, B, curve, C1, C2 = _curves(X, Ts, Te, a[inside], b[inside], tol)
        begin = np.searchsorted(A, at[:-1])
        first[R] = np.arange(len(R))
        end = np.append(begin[1:], len(A)).tolist()
        begin, at, XL = begin.tolist(), at.tolist(), X.tolist()
        E = np.concatenate([C1, C2, X[B]], 1).tolist()
        A, B, curve = A.tolist(), B.tolist(), curve.tolist()
    PL, off, closed, first = P.tolist(), off.tolist(), closed.tolist(), first.tolist()
    out = []
    for k in range(m):
        r = first[k]
        if r < 0:
            q = PL[off[k]:off[k + 1]]
            cmds = [("M", *q[0])] + [("L", *p) for p in q[1:]]
        else:
            cmds = [("M", *XL[at[r]])]
            for j in range(begin[r], end[r]):
                if curve[j]:
                    cmds.append(("C", *E[j]))
                else:
                    cmds += [("L", *q) for q in XL[A[j] + 1:B[j] + 1]]
            if closed[k] and cmds[-1][0] == "L" and len(cmds) > 3:            # Z draws the last line
                cmds.pop()
        if closed[k]:
            cmds.append(("Z",))
        out.append(cmds)
    return out


# ------------------------------------------------------------------ pictures made of pixels
def _flat_rect(s):
    c = s.path.cmds
    if s.stroke or not s.fill or len(c) != 5 or c[4][0] != "Z" or c[0][0] != "M" or c[1][0] != "L" or c[2][0] != "L" or c[3][0] != "L":
        return None
    (_, a, b), (_, x, y), (_, p, q), (_, u, v) = c[:4]
    if b == y and x == p and q == v and u == a or a == x and y == q and p == u and v == b:
        return min(a, p), min(b, q), max(a, p), max(b, q)
    return None


def _trace(M):
    """The outlines of the set cells of a grid, corners only, as rings of whole numbers (the inside always on the same hand)."""
    P = np.pad(M, 1).astype(np.int8)
    w = M.shape[1] + 1
    nxt = {}
    for dy, dx, sy, sx, D in ((-1, 0, 0, 0, 0), (0, 1, 0, 1, 1), (1, 0, 1, 1, 2), (0, -1, 1, 0, 3)):      # the top of a cell runs right, its right side down ..
        ys, xs = np.nonzero((P == 1) & (np.roll(P, (-dy, -dx), (0, 1)) == 0))
        for k in ((ys - 1 + sy) * w + xs - 1 + sx).tolist():
            nxt.setdefault(k, []).append(D)
    step, rings = (1, w, -1, -w), []
    while nxt:
        k0, L = next(iter(nxt.items()))
        k, d, ring = k0, L[0], []
        first = d
        while True:
            L = nxt[k]
            e = d
            if len(L) > 1:                                                    # two cells meet at a corner: stay with this one
                e = (d + 1) % 4 if ring else d
                e = e if e in L else L[0]
            else:
                e = L[0]
            L.remove(e)
            if not L:
                del nxt[k]
            if e != d or not ring:
                ring.append(k)
            d = e
            k += step[d]
            if k == k0 and (k not in nxt or first not in nxt[k]):
                break
        if len(ring) > 4 and d == first:                                      # it began in the middle of a side
            ring.pop(0)
        rings.append([(k % w, k // w) for k in ring])
    return rings


def _pixels(shapes, W, H):
    """Thousands of small rectangles on one grid -> one shape for every colour. Other shapes stay where they are."""
    out, i = [], 0
    while i < len(shapes):
        run = []
        while i + len(run) < len(shapes):
            b = _flat_rect(shapes[i + len(run)])
            if b is None:
                break
            run.append(b)
        got = _grid(shapes[i:i + len(run)], np.array(run), W, H) if len(run) >= 600 else None
        if got:
            out += got
        else:
            out += shapes[i:i + len(run)]
        i += len(run)
        if i < len(shapes):
            out.append(shapes[i])
            i += 1
    return out


def _grid(shapes, B, W, H):
    px = 0.0
    for a in (0, 1):                                                          # how far the lines of the grid are apart
        u = np.unique(np.round(B[:, a], 4))
        d = np.diff(u)
        d = d[d > 0.02]
        if len(d):
            px = min(px or 1e9, float(d.min()))
    if px < 0.4:
        return None
    k = np.round((B[:, :2].max(0) - B[:, :2].min(0)) / px)
    if not k.max():
        return None
    a = int(np.argmax(k))
    px = float((B[:, a].max() - B[:, a].min()) / k[a])                        # (over the whole length: nearer to the truth)
    x0, y0 = B[:, 0].min(), B[:, 1].min()
    at = (B[:, :2] - (x0, y0)) / px
    if np.abs(at - np.round(at)).max() > 0.03:
        return None
    at = np.round(at).astype(int)
    end = np.maximum(at + 1, np.ceil((B[:, 2:] - (x0, y0)) / px - 0.5 - 1e-6).astype(int))        # the cells whose middle it covers
    cut = B[:, 2:] >= (W - 1e-3, H - 1e-3)                                    # the last ones are cut off by the page
    n, m = end.max(0)
    if n * m > 4_000_000 or (end <= at).any():
        return None
    ends = (B[:, 2:] - (x0, y0)) / px
    off = np.abs(ends - np.round(ends))                                       # on the grid, or under the next one
    if ((np.minimum(off, np.abs(ends - end + 0.4)) > 0.05) & ~cut).mean() > 0.02:
        return None
    inks = list(dict.fromkeys(s.fill for s in shapes))
    no = {c: q + 1 for q, c in enumerate(inks)}
    I = np.zeros((m, n), np.int32)
    for (a, b), (c, d), s in zip(at.tolist(), end.tolist(), shapes):
        I[b:d, a:c] = no[s.fill]
    size = np.bincount(I.ravel(), minlength=len(inks) + 1)
    out = []
    for c in sorted(inks, key=lambda c: -size[no[c]]):
        if not size[no[c]]:
            continue
        cmds = []
        for r in _trace(I == no[c]):
            p = [(x0 + x * px, y0 + y * px) for x, y in r]
            cmds += [("M", *p[0])] + [("L", *q) for q in p[1:]] + [("Z",)]
        out.append(Shape(Path(cmds), c, c, 0.00016 * min(W, H), "butt", "miter"))      # a hair wider: no line shows between two colours
    return out


# ------------------------------------------------------------------ thousands of pieces: one shape for every colour, in as few coats of paint as it takes
def _inks(shapes, near=1):
    """Colours that nobody can tell apart (one step in 255) -> the one of them that is used most."""
    n = {}
    for s in shapes:
        for c in (s.fill, s.stroke):
            if c:
                n[c] = n.get(c, 0) + 1
    known, out = {}, {}                                                       # (red, green, blue) in one number: (how early, the colour)
    step = range(-near, near + 1)
    ways = [(r << 20) + (g << 10) + b for r in step for g in step for b in step]
    for c in sorted(n, key=lambda c: (-n[c], c)):
        if len(c) != 7:
            out[c] = c
            continue
        v = int(c[1:], 16)
        v = ((v >> 16) + 9 << 20) + ((v >> 8 & 255) + 9 << 10) + (v & 255) + 9
        like = min((known[v + w] for w in ways if v + w in known), default=None)
        if like:
            out[c] = like[1]
        else:
            known[v] = (len(known), c)
            out[c] = c
    return out


def _flat(path):
    """Its rings as points (curves in a few steps)."""
    out, cur = [], []
    for c in path.cmds:
        if c[0] == "M":
            cur = [(c[1], c[2])]
            out.append(cur)
        elif c[0] == "L":
            cur.append((c[1], c[2]))
        elif c[0] == "C":
            x, y = cur[-1]
            for t in (0.25, 0.5, 0.75, 1.0):
                u = 1 - t
                a, b, e, f = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
                cur.append((a * x + b * c[1] + e * c[3] + f * c[5], a * y + b * c[2] + e * c[4] + f * c[6]))
    return out


def _back(path):
    """The path, every ring the other way round."""
    out = []
    for r in _split(path.cmds):
        P = [r[0][1:3]]
        for c in r[1:]:
            if c[0] != "Z":
                P.append(c[-2:])
        o = [("M", *P[-1])]
        k = len(P) - 1
        for c in reversed(r[1:]):
            if c[0] == "L":
                o.append(("L", *P[k - 1]))
                k -= 1
            elif c[0] == "C":
                o.append(("C", *c[3:5], *c[1:3], *P[k - 1]))
                k -= 1
        out += o + ([("Z",)] if r[-1][0] == "Z" else [])
    return Path(out)


def _split(cmds):
    out = []
    for c in cmds:
        if c[0] == "M":
            out.append([c])
        elif out:
            out[-1].append(c)
    return out


def _coats(shapes, W, H):
    """The same picture from far fewer shapes: what has one colour and lies in the same coat of paint becomes one shape. A piece goes into the
    lowest coat in which nothing that was painted before it ends up above it."""
    from PIL import Image, ImageDraw
    ink = _inks(shapes)
    if len(set(ink.values())) > 0.5 * len(shapes):                            # soft shades, every piece another one
        return shapes
    f = 2400 / max(W, H)
    nx, ny = int(W * f) + 2, int(H * f) + 2
    deep, last = np.zeros((ny, nx), np.int32), np.zeros((ny, nx), np.int32)   # how many coats lie here, and the style of the top one
    styles, coats = {}, {}
    sheet = np.zeros((ny, nx), np.uint8)                                      # the pen draws right into this table
    page = Image.frombuffer("L", (nx, ny), sheet, "raw", "L", 0, 1)
    page.readonly = 0
    pen = ImageDraw.Draw(page)
    pen.point((0, 0), fill=1)
    shared = bool(sheet[0, 0])                                                # (else this PIL made a copy: look at that one)
    sheet[0, 0] = 0
    pen.point((0, 0), fill=0)
    over, whom = deep.ravel(), last.ravel()                                   # (the same tables in one row)

    def spots():
        """Which cells were drawn upon."""
        q = sheet[y0:y1, x0:x1] if shared else np.asarray(page.crop((x0, y0, x1, y1)))
        i = np.flatnonzero(q.astype(bool))
        return i + y0 * nx + x0 + i // (x1 - x0) * (nx - x1 + x0)
    for no, s in enumerate(shapes):
        if no % 1500 == 1499 and len(coats) > 0.93 * no:                      # hardly anything can be joined here
            return shapes
        fill, line = ink.get(s.fill, s.fill), ink.get(s.stroke, s.stroke) if s.width > 0 else None
        seal = bool(fill) and (not line or line == fill)
        key = (fill, line, round(s.width, 3) if line else 0, s.cap, s.join, False) if not s.evenodd else (fill, line, s.width, s.cap, s.join, no)
        k = styles.setdefault(key, len(styles) + 1)
        R = _flat(s.path)
        xs, ys = [p[0] for r in R for p in r], [p[1] for r in R for p in r]
        x0, y0 = max(0, int(min(xs) * f) - 2), max(0, int(min(ys) * f) - 2)
        x1, y1 = min(nx, int(max(xs) * f) + 3), min(ny, int(max(ys) * f) + 3)
        d = 1
        if x1 > x0 and y1 > y0:
            for r in R:
                q = [(x * f, y * f) for x, y in r]
                if fill and len(q) > 2:
                    pen.polygon(q, fill=1, outline=0 if seal or not line else None)      # (without its rim: neighbours only touch)
                elif len(q) > 1:
                    pen.line(q, fill=1, width=max(1, round(s.width * f)))
            on = spots()
            if not len(on):
                for r in R:
                    pen.line([(x * f, y * f) for x, y in r + r[:1]], fill=1)
                on = spots()
            below, whose = over[on], whom[on]
            if len(below):
                d = max(1, int((below + ((whose != k) | (not seal))).max()) if below.any() else 1)
                whom[on] = np.where(below < d, k, np.where(whose == k, k, -1))
                over[on] = np.maximum(below, d)
            if shared:
                w = max(2, int(s.width * f) + 2) if not fill else 1
                sheet[max(0, y0 - w):y1 + w, max(0, x0 - w):x1 + w] = 0
            else:
                pen.rectangle((0, 0, nx, ny), fill=0)
        coats.setdefault((d, k), []).append((s, R))
    out = []
    for (d, k), L in sorted(coats.items(), key=lambda q: q[0]):
        key = next(q for q in (L[0][0],))
        fill, line = ink.get(key.fill, key.fill), ink.get(key.stroke, key.stroke) if key.width > 0 else None
        seal = bool(fill) and (not line or line == fill)
        if len(L) == 1:
            out.append(Shape(L[0][0].path, fill, line, key.width, key.cap, key.join, key.evenodd))
            continue
        cmds, flat = [], []
        for s, R in L:
            path = s.path
            if fill:                                                          # all turn the same way, or two that overlap would leave a hole
                a = sum(p[0] * q[1] - p[1] * q[0] for r in R for p, q in zip(r, r[1:] + r[:1]))
                path = _back(path) if a < 0 else path
            if seal and all(c[0] != "C" for c in path.cmds):
                flat.append(path)
            else:
                cmds += path.cmds
        cmds = _melted(flat) + cmds
        out.append(Shape(Path(cmds), fill, line, key.width, key.cap, key.join, False))
    return out


def _melted(paths):
    """Pieces of one colour that touch run into one, so the lines between them are gone."""
    if len(paths) < 2:
        return [c for p in paths for c in p.cmds]
    import pyclipper as pc
    c, n = pc.Pyclipper(), 0
    for p in paths:
        for r in _split(p.cmds):
            try:
                c.AddPath([(round(q[1] * 200), round(q[2] * 200)) for q in r if len(q) > 2], pc.PT_SUBJECT, True)
                n += 1
            except pc.ClipperException:                                       # as thin as a line
                pass
    got = c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO) if n else []
    return [q for r in got for q in [("M", r[0][0] / 200, r[0][1] / 200)] + [("L", x / 200, y / 200) for x, y in r[1:]] + [("Z",)]]


def _same(a, b):
    """Do two drawings look the same? An edge may lie a hair further this way or that, but where there are hundreds of inks (soft shades made of
    strips) hardly any, or a straight edge would look nibbled at."""
    from .export import render
    A, B = [np.asarray(render(d, 1600).convert("RGB")).astype(np.int16) for d in (a, b)]
    D = np.abs(A - B)
    h, w = D.shape[0] // 4 * 4, D.shape[1] // 4 * 4
    spot = D[:h, :w].reshape(h // 4, 4, w // 4, 4, 3).mean((1, 3)).max(-1)
    many = len({s.fill for _n, q in b.layers for s in q}) > 150
    if (spot > 20).mean() > (4e-4 if many else 1e-2) or D.mean() > 0.8:
        return False
    for P, Q in ((A, B), (B, A)):                                             # nothing is gone, and nothing new is there
        near = np.full(P.shape[:2], 999, np.int16)
        for y in (-1, 0, 1):
            for x in (-1, 0, 1):
                near = np.minimum(near, np.abs(P - np.roll(Q, (y, x), (0, 1))).max(2))
        if (near > 60).mean() > 2e-4:
            return False
    return True


# ------------------------------------------------------------------ what belongs together
def _box(s):
    x0, y0, x1, y1 = s.path.bbox()
    h = s.width * (0.5 if s.join != "miter" else 2.0) if s.stroke else 0
    return x0 - h, y0 - h, x1 + h, y1 + h


def _area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def _meet(a, b):
    return (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))


def _span(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def _word(shapes):
    """A word for the colours of a group: the two that fill most of it."""
    from .palettes import color_name
    n = {}
    for s in shapes:
        c = s.fill or s.stroke
        if c:
            n[c] = n.get(c, 0.0) + _area(s.bbox()) + 1e-3
    names = []
    for c in sorted(n, key=n.get, reverse=True)[:6]:
        w = color_name(c)
        if w and w not in names:
            names.append(w)
    return " and ".join(names[:2])


def _groups(shapes, W, H):
    """[(name or "", shapes)] in the order they are painted in: what is painted one after the other in the same place is one thing."""
    page = W * H
    runs = []
    for s in shapes:
        b = _meet(_box(s), (0, 0, W, H))
        a = _area(b)
        big = a > 0.55 * page
        if runs:
            last = runs[-1]
            if big and last[2]:
                same = True
            elif big or last[2]:
                same = False
            else:
                both = _area(_meet(b, last[1]))
                same = both >= 0.5 * max(1e-6, min(a, _area(last[1]))) or (a < 1e-6 and both > 0)
                grown = _area(_span(b, last[1]))
                same = same and grown < 1.8 * max(_area(last[1]), a) and grown < 0.55 * page
            if same:
                last[0].append(s)
                last[1] = _span(b, last[1])
                continue
        runs.append([[s], b, big])
    out, loose = [], []
    for q, b, big in runs:
        if len(q) < 3 and not big:                                            # single ones: they stay together as what they are
            loose += q
            continue
        if loose:
            out.append(("Details", loose))
            loose = []
        out.append(("Backdrop" if big else "Object", q))
    if loose:
        out.append(("Details", loose))
    return out


def _named(layers, W, H):
    """Names for the layers and for the groups in them, none of them twice."""
    used, out, marks = {}, [], []

    def once(nm):
        used[nm] = used.get(nm, 0) + 1
        return nm if used[nm] == 1 else f"{nm} {used[nm]}"
    for name, shapes in layers:
        nm = once(_PLAIN.get(name.strip().lower(), name))
        G = _groups(shapes, W, H) if len(shapes) > 5 else []
        if len(G) < 2:
            G = []
        M, i = [], 0
        for what, q in G:
            M.append((once(f"{what} - {_word(q)}" if _word(q) else what), i, i + len(q)))
            i += len(q)
        out.append((nm, shapes))
        marks.append(M)
    return out, marks


def _joined(shapes):
    """Neighbours in the painting of one colour that do not touch become one shape."""
    out, boxes = [], []
    for s in shapes:
        b = _box(s)
        if out:
            p = out[-1]
            if (p.fill, p.stroke, p.width, p.cap, p.join, p.evenodd) == (s.fill, s.stroke, s.width, s.cap, s.join, s.evenodd) and len(boxes) < 400 and \
                    not any(b[0] <= q[2] and q[0] <= b[2] and b[1] <= q[3] and q[1] <= b[3] for q in boxes):
                p.path.cmds.extend(s.path.cmds)
                boxes.append(b)
                continue
        out.append(Shape(Path(list(s.path.cmds)), s.fill, s.stroke, s.width, s.cap, s.join, s.evenodd))
        boxes = [b]
    return out


def _covers(s, W, H):
    """Is it a plain rectangle over the whole page?"""
    c = s.path.cmds
    if not s.fill or len(c) > 6 or any(q[0] == "C" for q in c):
        return False
    P = [(q[1], q[2]) for q in c if len(q) > 2]
    if len(P) not in (4, 5) or len({p[0] for p in P}) != 2 or len({p[1] for p in P}) != 2 or any(a[0] != b[0] and a[1] != b[1] for a, b in zip(P, P[1:])):
        return False
    b = s.path.bbox()
    return b[0] <= 0 and b[1] <= 0 and b[2] >= W and b[3] >= H


def tidy(doc, level="neat"):
    """A copy of the design with a neater file. Nothing that can be seen changes."""
    if level not in ("neat", "few"):
        return doc
    W, H = doc.width, doc.height
    tol = 0.00006 * min(W, H)                                                 # some hundredths of a pixel on a screen
    page = (0, 0, W, H)
    back, layers = doc.background, []
    for name, shapes in doc.layers:
        keep = []
        for s in shapes:
            if not s.path.cmds or not (s.fill or s.stroke and s.width > 0):
                continue
            b = _box(s)
            m = _meet(b, page)
            if doc.clip and (m[2] < m[0] or m[3] < m[1]):                      # beside the page
                continue
            if back and _covers(s, W, H) and not (s.stroke and s.stroke != s.fill):
                keep, layers, back = [], [], s.fill                           # nothing below it can be seen
                continue
            keep.append(s)
        if keep:
            layers.append((name, _pixels(keep, W, H) if len(keep) >= 600 else keep))
    # thousands of pieces
    heavy = 2500 if level == "neat" else 40
    if any(len(q) > heavy for _n, q in layers):
        new = [(n, _coats(q, W, H) if len(q) > heavy else q) for n, q in layers]
        if sum(len(q) for _n, q in new) < 0.9 * sum(len(q) for _n, q in layers):
            a, b = Doc(W, H, back, doc.clip), Doc(W, H, back, doc.clip)
            a.layers, b.layers = layers, new
            layers = new if _same(a, b) else layers
    # fewer points
    todo, rings = [], []
    for name, shapes in layers:
        for i, s in enumerate(shapes):
            R = _rings(s.path)
            if not R:
                continue
            mine = []
            for pts, closed, cmds in R:
                if cmds is not None:
                    mine.append(cmds + ([("Z",)] if closed else []))
                    continue
                shut = closed or bool(s.fill and not s.stroke)
                if shut and len(pts) > 1 and pts[0] == pts[-1]:
                    pts = pts[:-1]
                if doc.clip and not s.stroke and shut:
                    x, y = zip(*pts)
                    if max(x) < 0 or max(y) < 0 or min(x) > W or min(y) > H:
                        continue
                mine.append(len(rings))
                rings.append((pts, shut, closed))
            todo.append((shapes, i, mine))
    got = []
    if rings:
        P = np.array([p for q, _s, _c in rings for p in q], float)
        off = np.concatenate([[0], np.cumsum([len(q) for q, _s, _c in rings])])
        shut = np.array([q[1] for q in rings])
        P, off = _straight(P, off, shut)
        shut = np.where(np.diff(off) > 2, shut, [q[2] for q in rings])
        got = _fit(P, off, shut, tol if len(P) < 2_500_000 else 0)
    for shapes, i, mine in todo:
        s = shapes[i]
        cmds = [c for q in mine for c in (got[q] if isinstance(q, int) else q)]
        shapes[i] = Shape(Path(cmds), s.fill, s.stroke, s.width, s.cap, s.join, s.evenodd) if cmds else None
    layers = [(n, [s for s in q if s is not None]) for n, q in layers]
    if level == "few":
        layers = [(n, _joined(q)) for n, q in layers]
    layers = [(n, q) for n, q in layers if q]
    out = Doc(W, H, back, doc.clip)
    out.layers, out.groups = _named(layers, W, H)
    if sum(len(q) for _n, q in out.layers) <= 1200:                           # every shape is called by its colour
        from .palettes import color_name
        known, used = {}, {}

        def call(s):
            c = s.fill or s.stroke
            if c not in known:
                known[c] = color_name(c).replace(" ", "-") or "shape"
            used[known[c]] = used.get(known[c], 0) + 1
            return f"{known[c]}-{used[known[c]]}"
        out.names = [[call(s) for s in q] for _n, q in out.layers]
    return out


def asked(formats):
    """How the files are wanted (Sites & output) -> what makes a design ready to be written. The same design is done once."""
    level, kept = (formats or {}).get("vector", "neat"), {}

    def ready(doc):
        if id(doc) not in kept or kept[id(doc)][0] is not doc:
            kept.clear()
            try:
                kept[id(doc)] = doc, tidy(doc, level)
            except Exception:                                                 # never lose a design over its tidiness
                kept[id(doc)] = doc, doc
        return kept[id(doc)][1]
    return ready


def nodes(doc):
    return sum(len(s.path.cmds) for _n, q in doc.layers for s in q)
