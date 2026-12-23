"""Square grain: fades and pictures made of small squares in an ordered pattern, as plain vector shapes.
Every tone lies on the one before it, so no gaps can show between the squares."""
import math

from .geoart import AND, _clip
from .overprint import SC, _union

BAYER = [[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]


def level(i, j):
    """The threshold of a square, 0 to 1."""
    return (BAYER[j % 8][i % 8] + 0.5) / 64


def fade(how, W, H, turn=0.8):
    m = max(W, H)
    return {"down": lambda x, y: y / H, "side": lambda x, y: x / W, "up": lambda x, y: 1 - y / H, "corner": lambda x, y: 0.5 + 0.7 * ((x / W - 0.5) * math.cos(turn) + (y / H - 0.5) * math.sin(turn)),
            "glow": lambda x, y: max(0.0, 1.05 - math.hypot(x - W / 2, y - H / 2) / (0.62 * m))}[how]


def rects(cells, cell, x0=0.0, y0=0.0):
    """Shapes from squares {(i, j)}: rows are joined, then everything is."""
    rows = {}
    for i, j in cells:
        rows.setdefault(j, []).append(i)
    R = []
    px = lambda v: int(v * SC)
    for j, I in rows.items():
        I.sort()
        a = b = I[0]
        for i in I[1:] + [None]:
            if i == b + 1:
                b = i
                continue
            xa, xb, ya, yb = px(x0 + a * cell), px(x0 + (b + 1) * cell), px(y0 + j * cell), px(y0 + (j + 1) * cell)
            R.append([(xa, ya), (xb, ya), (xb, yb), (xa, yb)])
            a = b = i
    return _union(R) if R else []


def cells(P, cell, x0=0.0, y0=0.0):
    """The squares whose middle lies in P."""
    if not P:
        return set()
    ys = [y for r in P for _, y in r]
    out = set()
    E = {}
    j0 = int((min(ys) / SC - y0) / cell) - 1
    for r in P:                                                               # edges sorted into the rows they cross
        for i in range(len(r)):
            (ax, ay), (bx, by) = r[i - 1], r[i]
            if ay == by:
                continue
            lo, hi = (ay, by) if ay < by else (by, ay)
            a, b = math.ceil((lo / SC - y0) / cell - 0.5), math.ceil((hi / SC - y0) / cell - 0.5)
            for j in range(a, b):
                y = (y0 + (j + 0.5) * cell) * SC
                E.setdefault(j, []).append((ax + (bx - ax) * (y - ay) / (by - ay)) / SC)
    del j0
    for j, xs in E.items():
        xs.sort()
        for p, q in zip(xs[::2], xs[1::2]):
            for i in range(math.ceil((p - x0) / cell - 0.5), math.ceil((q - x0) / cell - 0.5)):
                out.add((i, j))
    return out


def paint(k, page, P, cols, f, cell):
    """Fill P with a fade of cols: f(x, y) from 0 to 1."""
    P = _clip(P, page, AND)
    if not P:
        return
    xs, ys = [x for r in P for x, _ in r], [y for r in P for _, y in r]
    i0, i1, j0, j1 = int(min(xs) / SC / cell) - 1, int(max(xs) / SC / cell) + 1, int(min(ys) / SC / cell) - 1, int(max(ys) / SC / cell) + 1
    n = len(cols) - 1
    lay = [set() for _ in range(n)]
    lo = 99
    for j in range(j0, j1 + 1):
        for i in range(i0, i1 + 1):
            t = f((i + 0.5) * cell, (j + 0.5) * cell) * n
            q = math.floor(t + level(i, j))
            q = 0 if q < 0 else n if q > n else q
            lo = min(lo, q)
            for z in range(q):
                lay[z].add((i, j))
    k.put(P, cols[lo])
    for z in range(lo, n):
        if lay[z]:
            k.put(_clip(rects(lay[z], cell), P, AND), cols[z + 1])
