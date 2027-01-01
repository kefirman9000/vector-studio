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


def _straight(P, closed, tol=0.006):
    """Without the points that lie on the line between their neighbours."""
    step = np.abs(P - np.roll(P, 1, 0)).max(1) < 1e-6                         # twice the same point
    if not closed:
        step[0] = False
    if step.any() and not step.all():
        P = P[~step]
    for _ in range(2):
        n = len(P)
        if n < 4:
            return P
        a, b = np.roll(P, 1, 0), np.roll(P, -1, 0)
        d, e = b - a, P - a
        long = np.hypot(d[:, 0], d[:, 1])
        off = np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]) / np.maximum(long, 1e-9)
        t = (d * e).sum(1) / np.maximum(long * long, 1e-12)
        gone = (off < tol) & (t > 0) & (t < 1) & (long > 1e-6)
        if not closed:
            gone[0] = gone[-1] = False
        keep = ~gone
        if tol and gone.any():                                                # never two beside each other in one go, unless they are on the line to the hair
            twice = gone & np.roll(gone, 1) & (off > 1e-6)
            keep |= twice
        if keep.all() or keep.sum() < 3:
            return P
        P = P[keep]
    return P


def _curves(runs, tol):
    """Rows of points, each with the directions it starts and ends in -> for every row a list of pieces (curve or None: leave as it is, from, to).
    All rows are fitted at once. Between two points the old line counts as well, so that flat sides and blunt corners stay."""
    done = [[] for _ in runs]
    todo = [(k, 0, len(P) - 1) for k, (P, _T) in enumerate(runs)]
    while todo:
        out = []
        for k, a, b in todo:
            if b - a < 3:
                done[k].append((a, b, None))
            else:
                out.append((k, a, b))
        todo = []
        if not out:
            break
        pts, at, ends = [], [0], []
        for k, a, b in out:
            P = runs[k][0][a:b + 1]
            q = np.empty((2 * (b - a) + 1, 2))
            q[::2], q[1::2] = P, (P[1:] + P[:-1]) / 2                         # the middles of the lines, too
            pts.append(q)
            at.append(at[-1] + len(q))
            T = runs[k][1]
            ends.append((P[0], P[-1], T[a], -T[b]))
        Q = np.concatenate(pts)
        at, size = np.array(at[:-1]), np.diff(at)
        who = np.repeat(np.arange(len(out)), size)
        A, D, t1, t2 = (np.array([e[i] for e in ends]) for i in range(4))
        step = np.hypot(*(Q - np.roll(Q, 1, 0)).T)
        step[at] = 0
        run = np.cumsum(step)
        run = run - run[at][who]
        total = np.maximum(run[at + size - 1], 1e-9)
        u = run / total[who]
        add = lambda v: np.add.reduceat(v, at)
        for _round in range(3):
            v = 1 - u
            b0, b1, b2, b3 = v ** 3, 3 * u * v * v, 3 * u * u * v, u ** 3
            R = Q - A[who] * (b0 + b1)[:, None] - D[who] * (b2 + b3)[:, None]
            x, y = t1[who] * b1[:, None], t2[who] * b2[:, None]
            c00, c01, c11 = add((x * x).sum(1)), add((x * y).sum(1)), add((y * y).sum(1))
            r0, r1 = add((x * R).sum(1)), add((y * R).sum(1))
            det = c00 * c11 - c01 * c01
            good = np.abs(det) > 1e-9
            det = np.where(good, det, 1)
            l1, l2 = np.where(good, (r0 * c11 - r1 * c01) / det, 0), np.where(good, (c00 * r1 - c01 * r0) / det, 0)
            bad = ~good | (l1 < 1e-3 * total) | (l2 < 1e-3 * total) | (l1 > 1.5 * total) | (l2 > 1.5 * total)
            l1, l2 = np.where(bad, total / 3, l1), np.where(bad, total / 3, l2)
            B, C = A + t1 * l1[:, None], D + t2 * l2[:, None]
            Z = A[who] * b0[:, None] + B[who] * b1[:, None] + C[who] * b2[:, None] + D[who] * b3[:, None]
            E = Z - Q
            if _round == 2:
                break
            d1 = 3 * ((B - A)[who] * (v * v)[:, None] + (C - B)[who] * (2 * u * v)[:, None] + (D - C)[who] * (u * u)[:, None])
            d2 = 6 * ((C - 2 * B + A)[who] * v[:, None] + (D - 2 * C + B)[who] * u[:, None])
            low = (d1 * d1).sum(1) + (E * d2).sum(1)
            u = np.clip(u - np.where(np.abs(low) > 1e-9, (E * d1).sum(1) / np.where(np.abs(low) > 1e-9, low, 1), 0), 0, 1)
        err = np.hypot(E[:, 0], E[:, 1])
        worst = np.maximum.reduceat(err, at)
        for i, (k, a, b) in enumerate(out):
            if worst[i] <= tol:
                done[k].append((a, b, (B[i], C[i])))
            else:
                j = int(np.argmax(err[at[i]:at[i] + size[i]])) // 2
                mid = a + min(max(j, (b - a) // 4, 1), (b - a) - max(1, (b - a) // 4))
                todo += [(k, a, mid), (k, mid, b)]
    return [sorted(q, key=lambda p: p[0]) for q in done]


def _fit(rings, tol):
    """[(points, closed)] -> their commands, with curves where many short lines made one (tol 0: a giant file, none)."""
    runs, plan = [], []
    for P, closed in rings:
        n = len(P)
        if n < 8 or not tol:
            plan.append(None)
            continue
        d = np.roll(P, -1, 0) - P if closed else np.diff(P, axis=0)
        long = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)
        e = d / long[:, None]
        if closed:
            before, after, lb, la = np.roll(e, 1, 0), e, np.roll(long, 1), long
        else:
            before, after = np.concatenate([e[:1], e]), np.concatenate([e, e[-1:]])
            lb, la = np.concatenate([long[:1], long]), np.concatenate([long, long[-1:]])
        corner = (before * after).sum(1) < 0.85                               # a turn of more than some 30 degrees
        T = before * la[:, None] + after * lb[:, None]                        # the nearer neighbour says more about the direction
        T = T / np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-9)[:, None]
        if corner.mean() > 0.6:                                               # pixels, stars, zigzag
            plan.append(None)
            continue
        if closed:
            s = int(np.argmax(corner)) if corner.any() else 0
            idx = (np.arange(n + 1) + s) % n
        else:
            idx = np.arange(n)
        cut = [0] + [i for i in range(1, len(idx) - 1) if corner[idx[i]]] + [len(idx) - 1]
        mine = []
        for a, b in zip(cut, cut[1:]):
            q = idx[a:b + 1]
            t = T[q].copy()
            if corner[q[0]] or (not closed and a == 0):
                t[0] = after[q[0]]
            if corner[q[-1]] or (not closed and b == len(idx) - 1):
                t[-1] = before[q[-1]]
            mine.append(len(runs))
            runs.append((P[q], t))
        plan.append(mine)
    got = _curves(runs, tol)
    out = []
    for (P, closed), mine in zip(rings, plan):
        if mine is None:
            cmds = [("M", *map(float, P[0]))] + [("L", *q) for q in P[1:].tolist()]
        else:
            cmds = [("M", *map(float, runs[mine[0]][0][0]))]
            for k in mine:
                R = runs[k][0]
                for a, b, c in got[k]:
                    if c is None:
                        cmds += [("L", *q) for q in R[a + 1:b + 1].tolist()]
                    else:
                        cmds.append(("C", *map(float, c[0]), *map(float, c[1]), *map(float, R[b])))
            if closed and cmds[-1][0] == "L" and len(cmds) > 3:               # Z draws the last line
                cmds.pop()
        out.append(cmds + ([("Z",)] if closed else []))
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
    known, out = np.zeros((0, 3), int), {}
    names = []
    for c in sorted(n, key=lambda c: (-n[c], c)):
        if len(c) != 7:
            out[c] = c
            continue
        v = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)])
        d = np.abs(known - v).max(1) if len(known) else np.array([9])
        k = int(d.argmin())
        if d[k] <= near:
            out[c] = names[k]
        else:
            known = np.vstack([known, v])
            names.append(c)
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
    f = 2400 / max(W, H)
    nx, ny = int(W * f) + 2, int(H * f) + 2
    deep, last = np.zeros((ny, nx), np.int32), np.zeros((ny, nx), np.int32)   # how many coats lie here, and the style of the top one
    styles, coats = {}, {}
    for no, s in enumerate(shapes):
        fill, line = ink.get(s.fill, s.fill), ink.get(s.stroke, s.stroke) if s.width > 0 else None
        seal = bool(fill) and (not line or line == fill)
        key = (fill, line, round(s.width, 3) if line else 0, s.cap, s.join, False) if not s.evenodd else (fill, line, s.width, s.cap, s.join, no)
        k = styles.setdefault(key, len(styles) + 1)
        R = _flat(s.path)
        P = np.array([p for r in R for p in r]) * f
        x0, y0 = np.floor(P.min(0) - 1).astype(int)
        x1, y1 = np.ceil(P.max(0) + 2).astype(int)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(nx, x1), min(ny, y1)
        d = 1
        if x1 > x0 and y1 > y0:
            im = Image.new("1", (int(x1 - x0), int(y1 - y0)))
            pen = ImageDraw.Draw(im)
            for r in R:
                q = [(x * f - x0, y * f - y0) for x, y in r]
                if fill and len(q) > 2:
                    pen.polygon(q, fill=1, outline=0 if seal or not line else None)      # (without its rim: neighbours only touch)
                elif len(q) > 1:
                    pen.line(q, fill=1, width=max(1, round(s.width * f)))
            on = np.asarray(im)
            if not on.any():
                for r in R:
                    pen.line([(x * f - x0, y * f - y0) for x, y in r + r[:1]], fill=1)
                on = np.asarray(im)
            D, K = deep[y0:y1, x0:x1], last[y0:y1, x0:x1]
            below, whose = D[on], K[on]
            if len(below):
                d = max(1, int((below + ((whose != k) | (not seal))).max()) if below.any() else 1)
                K[on] = np.where(below < d, k, np.where(whose == k, k, -1))
                D[on] = np.maximum(below, d)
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
                P = np.asarray(pts, float)
                if doc.clip and not s.stroke and shut and (P[:, 0].max() < 0 or P[:, 1].max() < 0 or P[:, 0].min() > W or P[:, 1].min() > H):
                    continue
                if len(P) > 3:
                    P = _straight(P, shut)
                mine.append(len(rings))
                rings.append((P, shut if len(P) > 2 else closed))
            todo.append((shapes, i, mine))
    got = _fit(rings, tol if sum(len(P) for P, _c in rings) < 600_000 else 0) if rings else []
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
