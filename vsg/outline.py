"""Outline strokes and merge shapes into compound paths (pyclipper).

Adobe asks for icons as "single merged or compound shapes with strokes ... outlined as paths" on a
transparent background. outline_doc() turns every stroke into a filled outline and unions consecutive
shapes of the same color into one compound path, keeping the stacking order."""
from .core import Path, Shape
from .export import _flatten

SC = 100.0   # clipper works in integers


def _available():
    try:
        import pyclipper  # noqa: F401
        return True
    except ImportError:
        return False


def _fill_polys(path, tol):
    return [[(int(x * SC), int(y * SC)) for x, y in pts] for pts, _c in _flatten(path, 1.0, tol) if len(pts) >= 3]


def _stroke_polys(sh, tol):
    import pyclipper as pc
    co = pc.PyclipperOffset(miter_limit=4.0, arc_tolerance=max(1.0, tol * SC * 0.25))
    jt = {"round": pc.JT_ROUND, "miter": pc.JT_MITER, "bevel": pc.JT_SQUARE}.get(sh.join, pc.JT_ROUND)
    et_open = {"round": pc.ET_OPENROUND, "butt": pc.ET_OPENBUTT, "square": pc.ET_OPENSQUARE}.get(sh.cap, pc.ET_OPENROUND)
    for pts, closed in _flatten(sh.path, 1.0, tol):
        ip = [(int(x * SC), int(y * SC)) for x, y in pts]
        if len(ip) >= 2:
            co.AddPath(ip, jt, pc.ET_CLOSEDLINE if closed else et_open)
    return co.Execute(sh.width / 2 * SC)


def _union(polys):
    import pyclipper as pc
    if not polys:
        return []
    p = pc.Pyclipper()
    try:
        p.AddPaths(polys, pc.PT_SUBJECT, True)
    except pc.ClipperException:
        return polys
    return p.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


def _to_path(polys):
    out = []
    for poly in polys:
        if len(poly) < 3:
            continue
        out.append(("M", poly[0][0] / SC, poly[0][1] / SC))
        out += [("L", x / SC, y / SC) for x, y in poly[1:]]
        out.append(("Z",))
    return Path(out)


def outline_doc(doc, tol=None):
    """In place: strokes become outlines; consecutive same-color pieces are merged."""
    if not _available():
        return doc
    tol = tol or max(doc.width, doc.height) / 8000
    for li, (name, shapes) in enumerate(doc.layers):
        pieces = []                         # (color, polys) in drawing order
        for sh in shapes:
            if sh.fill:
                pieces.append((sh.fill, _fill_polys(sh.path, tol)))
            if sh.stroke and sh.width > 0 and not (sh.fill and sh.fill == sh.stroke):
                pieces.append((sh.stroke, _stroke_polys(sh, tol)))
        merged = []
        for col, polys in pieces:
            if merged and merged[-1][0] == col:
                merged[-1][1].extend(polys)
            else:
                merged.append((col, list(polys)))
        out = []
        for col, polys in merged:
            u = _union(polys)
            if u:
                out.append(Shape(_to_path(u), fill=col, evenodd=True))
        doc.layers[li] = (name, out)
    return doc
