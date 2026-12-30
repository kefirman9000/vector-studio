"""Fast antialiased rendering with Cairo (pycairo), used for previews and video frames when it is installed.

Cairo smooths edges itself, so a picture is drawn at its final size instead of 2-3 times larger and shrunk down: far
fewer pixels, and C code doing the work. The output matches export.render(): fills of separate subpaths add up (like
drawing them one by one), compound shapes with holes use the even-odd rule, strokes keep their caps and joins.

Shapes that touch edge to edge can show faint seams with any single-sample antialiasing, so callers that need
seam-free stills can pass ss=2 (drawn twice as large and averaged down, still much faster than the PIL path)."""
try:
    import cairo
except Exception:          # not installed: export.render falls back to the PIL renderer
    cairo = None

from PIL import Image

_CAP = {"round": 1, "butt": 0, "square": 2}
_JOIN = {"round": 1, "miter": 0, "bevel": 2}


def available():
    return cairo is not None


def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255


def _subpaths(cmds):
    """Split path commands into subpaths (each starts with M)."""
    out, cur = [], []
    for c in cmds:
        if c[0] == "M" and cur:
            out.append(cur)
            cur = []
        cur.append(c)
    if cur:
        out.append(cur)
    return out


def _trace(ctx, cmds):
    started = False
    for c in cmds:
        op = c[0]
        if op == "M":
            ctx.move_to(c[1], c[2])
            started = True
        elif op == "L":
            if started:
                ctx.line_to(c[1], c[2])
            else:
                ctx.move_to(c[1], c[2])
                started = True
        elif op == "C":
            if not started:
                ctx.move_to(c[1], c[2])
                started = True
            ctx.curve_to(*c[1:7])
        elif op == "Z":
            ctx.close_path()


def _paint(ctx, shapes, s):
    """Draw shapes at the scale s."""
    min_w = 0.45 / s                                     # hairlines stay visible, like the PIL renderer's 1 px lines
    for sh in shapes:
        if not sh.path.cmds:
            continue
        if sh.fill:
            ctx.set_source_rgb(*_rgb(sh.fill))
            if sh.evenodd:
                ctx.new_path()
                _trace(ctx, sh.path.cmds)
                ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
                ctx.fill()
                ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
            else:
                sub = _subpaths(sh.path.cmds)
                if len(sub) == 1:
                    ctx.new_path()
                    _trace(ctx, sub[0])
                    ctx.fill()
                else:                                # nonzero, like the EPS / SVG / PDF (the hole rule in core.guard_holes
                    ctx.new_path()                   # has turned the parts so holes stay open and overlaps add up)
                    _trace(ctx, sh.path.cmds)
                    ctx.fill()
        if sh.stroke and sh.width > 0:
            ctx.set_source_rgb(*_rgb(sh.stroke))
            ctx.set_line_width(max(sh.width, min_w))
            ctx.set_line_cap(_CAP.get(sh.cap, 1))
            ctx.set_line_join(_JOIN.get(sh.join, 1))
            ctx.new_path()
            _trace(ctx, sh.path.cmds)
            ctx.stroke()


def cut_out(shapes, k, x0, y0, w, h):
    """Shapes alone, on nothing, k times as large and from (x0, y0) on: an array of blue, green, red (as far as they cover) and cover."""
    import numpy as np
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    ctx.scale(k, k)
    ctx.translate(-x0, -y0)
    ctx.set_tolerance(0.2)
    _paint(ctx, shapes, k)
    surf.flush()
    return np.frombuffer(bytes(surf.get_data()), np.uint8).reshape(h, surf.get_stride() // 4, 4)[:, :w]


def render(doc, max_side=1600, base=None, ss=1):
    """The doc as an RGB PIL image with max_side pixels on the long side. base: an RGB image of the same size to
    draw over (videos reuse a picture of the layers that don't move)."""
    scale = max_side / max(doc.width, doc.height)
    W = max(1, int(round(doc.width * scale)))
    H = max(1, int(round(doc.height * scale)))
    ss = max(1, int(ss))
    SW, SH = W * ss, H * ss
    if base is not None and base.size == (SW, SH):
        data = bytearray(base.convert("RGBA").tobytes("raw", "BGRA"))
        stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_RGB24, SW)
        if stride != SW * 4:
            base = None
        else:
            surf = cairo.ImageSurface.create_for_data(data, cairo.FORMAT_RGB24, SW, SH, stride)
    if base is None or base.size != (SW, SH):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, SW, SH)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_GOOD)
    if base is None:
        ctx.set_source_rgb(*_rgb(doc.background or "#FFFFFF"))
        ctx.paint()
    s = scale * ss
    ctx.scale(s, s)
    ctx.set_tolerance(0.2)
    for _, shapes in doc.layers:
        _paint(ctx, shapes, s)
    surf.flush()
    img = Image.frombuffer("RGB", (SW, SH), bytes(surf.get_data()), "raw", "BGRX", surf.get_stride(), 1)
    if ss > 1:
        img = img.reduce(ss)
    return img
