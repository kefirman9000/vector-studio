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


def points(path, tol=1.0):
    """The outline's first ring as float points (for inside tests)."""
    ps = poly_of(path, tol)
    return [(x / SC, y / SC) for x, y in ps[0]] if ps else []
