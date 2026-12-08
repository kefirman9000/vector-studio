"""Trim every shape to the artboard.

Some sites (Vecteezy) reject EPS files with objects outside the artboard, even
when a clipping mask hides them. Shapes fully inside are kept untouched (curves
and all); shapes crossing an edge are cut exactly at the edge (as fine
polylines); shapes fully outside are dropped.
"""
from .core import Path, Shape, polygon
from .export import _flatten


def _clip_poly(pts, W, H):
    """Sutherland-Hodgman against the rectangle [0,W] x [0,H]."""
    def clip(points, inside, inter):
        out = []
        if not points:
            return out
        prev = points[-1]
        for cur in points:
            if inside(cur):
                if not inside(prev):
                    out.append(inter(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(inter(prev, cur))
            prev = cur
        return out

    def ix(x0):
        return lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / ((b[0] - a[0]) or 1e-12))

    def iy(y0):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / ((b[1] - a[1]) or 1e-12), y0)

    pts = clip(pts, lambda p: p[0] >= 0, ix(0))
    pts = clip(pts, lambda p: p[0] <= W, ix(W))
    pts = clip(pts, lambda p: p[1] >= 0, iy(0))
    pts = clip(pts, lambda p: p[1] <= H, iy(H))
    return pts


def _clip_segment(a, b, W, H):
    """Liang-Barsky: the part of segment a-b inside the rectangle, or None."""
    x0, y0 = a
    dx, dy = b[0] - x0, b[1] - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0), (dx, W - x0), (-dy, y0), (dy, H - y0)):
        if p == 0:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return None
                t0 = max(t0, r)
            else:
                if r < t0:
                    return None
                t1 = min(t1, r)
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)


def _clip_polyline(pts, W, H):
    runs, cur = [], []
    for a, b in zip(pts, pts[1:]):
        seg = _clip_segment(a, b, W, H)
        if seg is None:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
            continue
        p, q = seg
        if cur and abs(cur[-1][0] - p[0]) < 1e-6 and abs(cur[-1][1] - p[1]) < 1e-6:
            cur.append(q)
        else:
            if len(cur) > 1:
                runs.append(cur)
            cur = [p, q]
    if len(cur) > 1:
        runs.append(cur)
    return runs


def trim_doc(doc):
    W, H = doc.width, doc.height
    tol = max(W, H) / 6000
    for li, (name, shapes) in enumerate(doc.layers):
        out = []
        for sh in shapes:
            x0, y0, x1, y1 = sh.path.bbox()
            if x0 >= 0 and y0 >= 0 and x1 <= W and y1 <= H:
                out.append(sh)
                continue
            if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H:
                continue
            polys = _flatten(sh.path, 1.0, tol)
            if sh.fill:
                p = Path()
                for pts, closed in polys:
                    c = _clip_poly(pts, W, H)
                    if len(c) >= 3:
                        p.M(*c[0])
                        for pt in c[1:]:
                            p.L(*pt)
                        p.Z()
                if p.cmds:
                    seam = sh.stroke and sh.stroke == sh.fill
                    out.append(Shape(p, fill=sh.fill, stroke=sh.stroke if seam else None,
                                     width=sh.width if seam else 0, cap=sh.cap, join=sh.join))
            if sh.stroke and sh.width > 0 and not (sh.fill and sh.stroke == sh.fill):
                for pts, closed in polys:
                    seq = pts + [pts[0]] if closed else pts
                    for run in _clip_polyline(seq, W, H):
                        out.append(Shape(polygon(run, closed=False), stroke=sh.stroke, width=sh.width,
                                         cap=sh.cap, join=sh.join))
        doc.layers[li] = (name, out)
    doc.clip = False
    return doc
