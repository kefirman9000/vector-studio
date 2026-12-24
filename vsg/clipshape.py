"""Cut shapes to an outline as real geometry (no clipping masks in the EPS): every fill and stroke is intersected with
the outline polygon, so a heart or a cross can be the hard edge of whatever is drawn inside it."""
from .core import Shape
from .outline import _fill_polys, _stroke_polys, _to_path, SC


def poly_of(path, tol=1.0):
    """The outline as a list of clipper integer polygons."""
    return _fill_polys(path, tol)


def clip(shapes, outline, tol=1.0):
    """-> new shapes, each cut to the outline (a Path). Strokes become filled outlines of their own colour."""
    import pyclipper as pc
    cpolys = poly_of(outline, tol)
    out = []
    for sh in shapes:
        pieces = []
        if sh.fill:
            pieces.append((sh.fill, _fill_polys(sh.path, tol), getattr(sh, "evenodd", False)))
        if sh.stroke and sh.width > 0:
            pieces.append((sh.stroke, _stroke_polys(sh, tol), False))
        for col, polys, eo in pieces:
            if not polys:
                continue
            p = pc.Pyclipper()
            try:
                p.AddPaths(polys, pc.PT_SUBJECT, True)
                p.AddPaths(cpolys, pc.PT_CLIP, True)
                res = p.Execute(pc.CT_INTERSECTION, pc.PFT_EVENODD if eo else pc.PFT_NONZERO, pc.PFT_NONZERO)
            except pc.ClipperException:
                continue
            if res:
                out.append(Shape(_to_path(res), fill=col, evenodd=True))
    return out


class Cutter:
    """One filled shape that is cut many times (into the light strips of a fold): its outline is worked out only once."""

    def __init__(self, sh, tol=1.0):
        self.fill, self.evenodd = sh.fill, bool(sh.evenodd)
        self.box = []
        for p in _fill_polys(sh.path, tol):
            xs, ys = [q[0] for q in p], [q[1] for q in p]
            self.box.append((min(xs), min(ys), max(xs), max(ys), p))

    def cut(self, polys):
        """polys: from poly_of(). -> a Shape or None."""
        import pyclipper as pc
        x0, y0, x1, y1 = (f(q[i] for p in polys for q in p) for f, i in ((min, 0), (min, 1), (max, 0), (max, 1)))
        near = [b[4] for b in self.box if b[0] <= x1 and b[2] >= x0 and b[1] <= y1 and b[3] >= y0]
        if not near:
            return None
        p = pc.Pyclipper()
        try:
            p.AddPaths(near, pc.PT_SUBJECT, True)
            p.AddPaths(polys, pc.PT_CLIP, True)
            res = p.Execute(pc.CT_INTERSECTION, pc.PFT_EVENODD if self.evenodd else pc.PFT_NONZERO, pc.PFT_NONZERO)
        except pc.ClipperException:
            return None
        return Shape(_to_path(res), fill=self.fill, evenodd=True) if res else None


def points(path, tol=1.0):
    """The outline's first ring as float points (for inside tests)."""
    ps = poly_of(path, tol)
    return [(x / SC, y / SC) for x, y in ps[0]] if ps else []
