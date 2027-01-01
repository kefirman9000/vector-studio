"""Exporters: SVG, EPS (Illustrator EPS 10 compatible PostScript) and JPEG preview."""
import datetime
import math
import os
import re
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw

from .core import hex_to_rgb

APP_NAME = "Vector Studio"


def _n(v):
    s = "%.2f" % v
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _layer_id(name):
    return re.sub("_+", "_", "".join(ch if ch.isalnum() else "_" for ch in name))


# ------------------------------------------------------------------ SVG

_TIDY = [("-0.00", "0"), (".00", "")] + [(f".{k}0", f".{k}") for k in range(1, 10)]
_SVG_OPS = {"M": "M%.2f %.2f", "L": "L%.2f %.2f", "C": "C%.2f %.2f %.2f %.2f %.2f %.2f", "Z": "Z"}


def _tidy(s):
    """Text whose numbers all have two decimals -> the same numbers as _n() writes them (all at once: many times as fast)."""
    for a, b in _TIDY:
        s = s.replace(a, b)
    return s


def _paths_d(paths):
    """path_d() of many paths."""
    out, vals = [], []
    try:
        for p in paths:
            for c in p.cmds:
                out.append(_SVG_OPS[c[0]])
                vals += c[1:]
            out.append("\n")
        return _tidy("".join(out) % tuple(vals)).split("\n")[:-1]
    except (KeyError, TypeError):                         # a command of an unusual shape
        return [path_d(p) for p in paths]


class _Short(dict):
    """Hundredths as the shortest text: 5 -> ".05", -250 -> "-2.5"."""
    def __missing__(s, k):
        a, b = divmod(abs(k), 100)
        t = (str(a) if a else "") + (f".{b:02d}".rstrip("0") if b else "") or "0"
        s[k] = t = "-" + t if k < 0 else t
        return t


_SHORT = _Short()


def _near_d(paths):
    """path_d() of many paths, every point told from the one before it (the same places, in far less text)."""
    import numpy as np
    try:
        flat = [v for p in paths for c in p.cmds for v in c[1:]]
        at = np.rint(np.array(flat, float) * 100).astype(np.int64).tolist()
    except (ValueError, TypeError, OverflowError):
        return _paths_d(paths)
    if len(_SHORT) > 400_000:
        _SHORT.clear()
    T, k, out = _SHORT, 0, []
    for p in paths:
        x = y = x0 = y0 = 0
        o, was = [], ""
        for c in p.cmds:
            op = c[0]
            if op == "L":
                dx, dy = at[k] - x, at[k + 1] - y
                x, y = at[k], at[k + 1]
                k += 2
                if dx and dy:
                    b = T[dy]
                    a = T[dx]
                    o.append(("l" if was != "l" else "" if a[0] == "-" else " ") + a + (b if b[0] == "-" else " " + b))
                    was = "l"
                elif dx:
                    o.append("h" + T[dx])
                    was = "h"
                elif dy or was == "m":                                        # (a dot of no length is still a dot)
                    o.append("v" + T[dy])
                    was = "v"
            elif op == "C":
                s = "c" if was != "c" else ""
                for i in range(k, k + 6, 2):
                    a, b = T[at[i] - x], T[at[i + 1] - y]
                    s += (a if a[0] == "-" or s == "c" else " " + a) + (b if b[0] == "-" else " " + b)
                o.append(s)
                x, y = at[k + 4], at[k + 5]
                k += 6
                was = "c"
            elif op == "M":
                a, b = at[k], at[k + 1]
                if o:
                    u, v = T[a - x], T[b - y]
                    o.append("m" + u + (v if v[0] == "-" else " " + v))
                else:
                    o.append("M" + T[a] + (T[b] if b < 0 else " " + T[b]))
                x, y = x0, y0 = a, b
                k += 2
                was = "m"
            elif op == "Z":
                o.append("z")
                x, y = x0, y0
                was = "z"
            else:
                return _paths_d(paths)
        out.append("".join(o))
    return out


def path_d(path):
    out = []
    for c in path.cmds:
        if c[0] == "Z":
            out.append("Z")
        else:
            out.append(c[0] + " ".join(_n(v) for v in c[1:]))
    return "".join(out)


def to_svg_editable(doc, meta=None, font="Montserrat, 'Arial Rounded MT Bold', Arial, Helvetica, sans-serif"):
    """An SVG where the words are real, editable text (for templates people fill in themselves), or None when the
    design has no plain text lines. Letters drawn along curves stay as shapes."""
    texts = getattr(doc, "texts", None)
    if not texts:
        return None
    import copy as _copy
    d2 = _copy.copy(doc)
    ids = getattr(doc, "text_ids", set())
    d2.layers = [(n, [sh for sh in shapes if id(sh) not in ids]) for n, shapes in doc.layers]
    svg = to_svg(d2, meta)
    rows = []
    for t in texts:
        fam, weight = font, (800 if t["stroke"] >= 2.0 else 700 if t["stroke"] >= 1.5 else 600 if t["stroke"] >= 1.25 else 500)
        fs = t["h"] / 0.72                       # cap height to font size for a typical sans serif
        if t.get("font"):
            from .fonts import font as _font
            f = _font(t["font"])
            fam, weight = f"'{f.FAMILY}', {font}", f.WEIGHT
            fs = t["h"] * f.UPM / f.CAP
        rows.append(f'<text x="{t["cx"]:.2f}" y="{t["cy"] + t["h"] / 2:.2f}" font-family="{fam}" font-size="{fs:.2f}" font-weight="{weight}" '
                    f'fill="{t["col"]}" text-anchor="middle" textLength="{t["w"]:.2f}" '
                    f'lengthAdjust="spacingAndGlyphs">{escape(t["s"])}</text>')
    group = '<g id="Text" inkscape:groupmode="layer" inkscape:label="Text">' + "".join(rows) + "</g>"
    return svg.replace("</svg>", group + "</svg>")


def to_svg(doc, meta=None):
    w, h = doc.width, doc.height
    title = escape(meta.get("title", "")) if meta else ""
    desc = escape(meta.get("description", "")) if meta else ""
    kws = meta.get("keywords", []) if meta else []
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
        f'xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
        f'xmlns:dc="http://purl.org/dc/elements/1.1/" '
        f'version="1.1" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
    ]
    if meta:
        lines.append(f"<title>{title}</title>")
        lines.append(f"<desc>{desc}</desc>")
        lines.append("<metadata><rdf:RDF><rdf:Description>")
        lines.append(f'<dc:title><rdf:Alt><rdf:li xml:lang="x-default">{title}</rdf:li></rdf:Alt></dc:title>')
        lines.append(f'<dc:description><rdf:Alt><rdf:li xml:lang="x-default">{desc}</rdf:li></rdf:Alt></dc:description>')
        lines.append("<dc:subject><rdf:Bag>" + "".join(f"<rdf:li>{escape(k)}</rdf:li>" for k in kws) + "</rdf:Bag></dc:subject>")
        lines.append("</rdf:Description></rdf:RDF></metadata>")
    clip_attr = ""
    if doc.clip:
        lines.append(f'<defs><clipPath id="artboard"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath></defs>')
        clip_attr = ' clip-path="url(#artboard)"'
    if doc.background:
        lines.append('<g id="Background" inkscape:groupmode="layer" inkscape:label="Background">')
        lines.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{doc.background}"/>')
        lines.append("</g>")
    marks = getattr(doc, "groups", None) or [()] * len(doc.layers)
    calls = getattr(doc, "names", None) or [None] * len(doc.layers)
    for (name, shapes), mark, call in zip(doc.layers, marks, calls):
        if not shapes:
            continue
        lid = _layer_id(name)
        begin, stop = {a: nm for nm, a, _b in mark}, {b for _nm, _a, b in mark}
        lines.append(f'<g id="{lid}" inkscape:groupmode="layer" inkscape:label="{escape(name)}"{clip_attr}>')
        for i, (s, d) in enumerate(zip(shapes, _near_d([s.path for s in shapes]))):
            if i in begin:
                lines.append(f'<g id="{_layer_id(begin[i])}" inkscape:label="{escape(begin[i])}">')
            attrs = [f'd="{d}"', f'fill="{s.fill or "none"}"'] + (['fill-rule="evenodd"'] if s.evenodd else [])
            if s.stroke and s.width > 0:
                attrs.append(f'stroke="{s.stroke}" stroke-width="{_n(s.width)}" '
                             f'stroke-linecap="{s.cap}" stroke-linejoin="{s.join}"')
            lines.append("<path " + (f'id="{call[i]}" ' if call else "") + " ".join(attrs) + "/>")
            if i + 1 in stop:
                lines.append("</g>")
        lines.append("</g>")
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ EPS

_CAPS = {"butt": 0, "round": 1, "square": 2}
_JOINS = {"miter": 0, "round": 1, "bevel": 2}


_PS_OPS = {"M": "%.2f %.2f m", "L": "%.2f %.2f l", "C": "%.2f %.2f %.2f %.2f %.2f %.2f c"}


def _ps_parts(path, H):
    """The path as PostScript / PDF operators, one text per command (y grows upward there)."""
    out, vals = [], []
    for c in path.cmds:
        op = c[0]
        out.append(_PS_OPS.get(op, "h"))
        if op == "C":
            vals += (c[1], H - c[2], c[3], H - c[4], c[5], H - c[6])
        elif op == "M" or op == "L":
            vals += (c[1], H - c[2])
    return _tidy("\n".join(out) % tuple(vals)).split("\n") if out else []


def _ps_str(s):
    s = s.encode("ascii", "ignore").decode()
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _xmp_packet(meta):
    title = escape(meta.get("title", ""))
    desc = escape(meta.get("description", ""))
    kws = "".join(f"<rdf:li>{escape(k)}</rdf:li>" for k in meta.get("keywords", []))
    return (
        '<?xpacket begin="" id="W5M0MpCehiHzreSzNTczkc9d"?>\n'
        '<x:xmpmeta xmlns:x="adobe:ns:meta/">\n'
        '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">\n'
        '<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'<dc:title><rdf:Alt><rdf:li xml:lang="x-default">{title}</rdf:li></rdf:Alt></dc:title>\n'
        f'<dc:description><rdf:Alt><rdf:li xml:lang="x-default">{desc}</rdf:li></rdf:Alt></dc:description>\n'
        f'<dc:subject><rdf:Bag>{kws}</rdf:Bag></dc:subject>\n'
        '</rdf:Description>\n</rdf:RDF>\n</x:xmpmeta>\n'
        '<?xpacket end="w"?>'
    )


def to_eps(doc, meta=None, embed_xmp=True):
    w, h = doc.width, doc.height
    H = float(h)
    title = _ps_str(meta.get("title", "Vector artwork")) if meta else "Vector artwork"
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    o = [
        "%!PS-Adobe-3.0 EPSF-3.0",
        f"%%BoundingBox: 0 0 {w} {h}",
        f"%%HiResBoundingBox: 0 0 {w}.0000 {h}.0000",
        f"%%Creator: ({APP_NAME})",
        f"%%Title: ({title})",
        f"%%CreationDate: ({now})",
        "%%DocumentData: Clean7Bit",
        "%%LanguageLevel: 2",
        "%%Pages: 1",
        "%%EndComments",
    ]
    if meta and embed_xmp:
        packet = _xmp_packet(meta)
        o += [
            "%begin_xml_code",
            "currentfile 0 (%end_xml_packet) /SubFileDecode filter flushfile",
            f"%begin_xml_packet: {len(packet.encode('utf-8'))}",
            packet,
            "%end_xml_packet",
            "%end_xml_code",
        ]
    o += [
        "%%BeginProlog",
        "/vsgdict 20 dict def vsgdict begin",
        "/m {moveto} bind def /l {lineto} bind def /c {curveto} bind def /h {closepath} bind def",
        "/rg {setrgbcolor} bind def /w {setlinewidth} bind def",
        "/f {fill} bind def /s {stroke} bind def",
        "/b {gsave fill grestore stroke} bind def",
        "end",
        "%%EndProlog",
        "%%Page: 1 1",
        "save vsgdict begin",
        "0 setgray 1 setlinewidth 0 setlinecap 0 setlinejoin 10 setmiterlimit [] 0 setdash",
    ]

    def rgb(c):
        r, g, b = hex_to_rgb(c)
        return f"{_n(r / 255)} {_n(g / 255)} {_n(b / 255)}"

    def emit_path(path):
        # keep lines short (EPS DSC recommends < 255 chars)
        line, out, n = [], [], 0
        for p in _ps_parts(path, H):
            line.append(p)
            n += len(p) + 1
            if n > 200:
                out.append(" ".join(line)); line, n = [], 0
        if line:
            out.append(" ".join(line))
        return out

    if doc.background:
        o.append(f"{rgb(doc.background)} rg 0 0 m {w} 0 l {w} {h} l 0 {h} l h f")
    if doc.clip:
        o.append(f"0 0 {w} {h} rectclip")
    for name, shapes in doc.layers:
        if not shapes:
            continue
        o.append(f"%%Layer: {_ps_str(name)}")
        for sh in shapes:
            o.append("newpath")
            o.extend(emit_path(sh.path))
            if sh.fill and sh.stroke and sh.width > 0:
                o.append(f"{_CAPS[sh.cap]} setlinecap {_JOINS[sh.join]} setlinejoin {_n(sh.width)} w")
                o.append(f"gsave {rgb(sh.fill)} rg {'eofill' if sh.evenodd else 'f'} grestore {rgb(sh.stroke)} rg s")
            elif sh.fill:
                o.append(f"{rgb(sh.fill)} rg " + ("eofill" if sh.evenodd else "f"))
            elif sh.stroke and sh.width > 0:
                o.append(f"{_CAPS[sh.cap]} setlinecap {_JOINS[sh.join]} setlinejoin {_n(sh.width)} w")
                o.append(f"{rgb(sh.stroke)} rg s")
    o += ["end restore", "showpage", "%%Trailer", "%%EOF"]
    return "\n".join(o) + "\n"


def _pdf_ops(doc, marked=False):
    """PDF drawing operators for the doc in its own coordinates (origin bottom left, 1 unit = 1 px)."""
    w, h = doc.width, doc.height
    H = float(h)

    def rgb(c):
        r, g, b = hex_to_rgb(c)
        return f"{_n(r / 255)} {_n(g / 255)} {_n(b / 255)}"

    ops = []
    if doc.background:
        ops.append("/OC /L0 BDC " * marked + f"{rgb(doc.background)} rg 0 0 {w} {h} re f" + " EMC" * marked)
    caps = {"butt": 0, "round": 1, "square": 2}
    joins = {"miter": 0, "round": 1, "bevel": 2}
    for no, (_name, shapes) in enumerate(doc.layers):
        if marked:                                                            # (the background is layer 0)
            ops.append(f"/OC /L{no + 1} BDC")
        for sh in shapes:
            parts = _ps_parts(sh.path, H)
            if not parts:
                continue
            stroke = sh.stroke and sh.width > 0
            if stroke:
                ops.append(f"{caps.get(sh.cap, 1)} J {joins.get(sh.join, 1)} j {_n(sh.width)} w {rgb(sh.stroke)} RG")
            if sh.fill:
                ops.append(f"{rgb(sh.fill)} rg")
            ops.append(" ".join(parts))
            if sh.fill and stroke:
                ops.append("B*" if sh.evenodd else "B")
            elif sh.fill:
                ops.append("f*" if sh.evenodd else "f")
            elif stroke:
                ops.append("S")
            else:
                ops.append("n")
        if marked:
            ops.append("EMC")
    return "\n".join(ops).encode("ascii")


def to_pdf(doc, meta=None):
    """A one-page vector PDF of the artwork, same drawing model as the EPS, with its layers."""
    import zlib
    w, h = doc.width, doc.height
    content = zlib.compress(_pdf_ops(doc, True), 9)
    names = ["Background"] + [n for n, _q in doc.layers]
    ids = [(k, 6 + k) for k in range(len(names)) if k or doc.background]
    every = " ".join(f"{i} 0 R" for _k, i in ids)
    text = lambda s: "<FEFF" + str(s).encode("utf-16-be").hex().upper() + ">"
    title = (meta or {}).get("title", "Vector artwork").replace("\\", "").replace("(", "[").replace(")", "]")
    title = title.encode("latin-1", "replace").decode("latin-1")
    objs = [
        f"<< /Type /Catalog /Pages 2 0 R /OCProperties << /OCGs [{every}] /D << /Order [{every}] /ON [{every}] >> >> >>".encode(),
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w} {h}] /Contents 4 0 R /Resources << /Properties << {" ".join(f"/L{k} {i} 0 R" for k, i in ids)} >> >> >>".encode(),
        f"<< /Length {len(content)} /Filter /FlateDecode >>\nstream\n".encode() + content + b"\nendstream",
        f"<< /Title ({title}) /Creator ({APP_NAME}) /Producer ({APP_NAME}) >>".encode("latin-1"),
    ]
    objs += [f"<< /Type /OCG /Name {text(n)} >>".encode() for n in names]
    out = bytearray(b"%PDF-1.5\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R /Info 5 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def to_pdf_pages(docs, page=(612, 792), margin=36, title="Printable pack", blank_backs=False):
    """A multi-page vector PDF: each doc scaled to fit its page inside the margin (points; 72 per inch) and centred.
    blank_backs puts an empty page after each one (one-sided printing, as coloring books use)."""
    import zlib
    pw, ph = page
    contents = []
    for doc in docs:
        k = min((pw - 2 * margin) / doc.width, (ph - 2 * margin) / doc.height)
        tx, ty = (pw - doc.width * k) / 2, (ph - doc.height * k) / 2
        body = _pdf_ops(doc)
        contents.append(f"q {_n(k)} 0 0 {_n(k)} {_n(tx)} {_n(ty)} cm\n".encode() + body + b"\nQ")
        if blank_backs:
            contents.append(b"")
    title = title.replace("\\", "").replace("(", "[").replace(")", "]").encode("latin-1", "replace").decode("latin-1")
    n = len(contents)
    # objects: 1 catalog, 2 pages, 3 info, then (page, content) pairs
    page_ids = [4 + 2 * i for i in range(n)]
    objs = {1: b"<< /Type /Catalog /Pages 2 0 R >>",
            2: f"<< /Type /Pages /Kids [{' '.join(f'{i} 0 R' for i in page_ids)}] /Count {n} >>".encode(),
            3: f"<< /Title ({title}) /Creator ({APP_NAME}) /Producer ({APP_NAME}) >>".encode("latin-1")}
    for i, c in enumerate(contents):
        pid = page_ids[i]
        z = zlib.compress(c, 9)
        objs[pid] = f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {_n(pw)} {_n(ph)}] /Contents {pid + 1} 0 R /Resources << >> >>".encode()
        objs[pid + 1] = f"<< /Length {len(z)} /Filter /FlateDecode >>\nstream\n".encode() + z + b"\nendstream"
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = {}
    for i in sorted(objs):
        offsets[i] = len(out)
        out += f"{i} 0 obj\n".encode() + objs[i] + b"\nendobj\n"
    xref = len(out)
    top = max(objs)
    out += f"xref\n0 {top + 1}\n0000000000 65535 f \n".encode()
    for i in range(1, top + 1):
        out += f"{offsets[i]:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {top + 1} /Root 1 0 R /Info 3 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def to_png(doc, max_side, path, transparent=None):
    """Save a PNG at max_side pixels on the long side. Artwork with no background (icons, stickers) is saved
    with real transparency: rendered on black and on white, alpha = 1 - (white - black)."""
    ss = EXPORT_SS
    if transparent is None:
        transparent = not doc.background
    if not transparent:
        img = render(doc, max_side, supersample=ss)
        img.save(path, optimize=True)
        return img.size
    from PIL import ImageChops
    old = doc.background
    try:
        doc.background = "#000000"
        on_black = render(doc, max_side, supersample=ss)
        doc.background = "#FFFFFF"
        on_white = render(doc, max_side, supersample=ss)
    finally:
        doc.background = old
    diff = ImageChops.subtract(on_white, on_black).convert("L")          # 255 where see-through
    alpha = ImageChops.invert(diff)
    # un-premultiply the color: color = on_black / alpha
    import numpy as np
    k = np.arange(256, dtype=np.float64)
    f = np.divide(255.0, k, out=np.zeros(256), where=k > 0)
    table = np.minimum(255, (k[None, :] * f[:, None] + 0.5).astype(np.int64)).astype(np.uint8)      # [alpha, colour on black]
    a = np.asarray(alpha)
    rgba = np.empty(a.shape + (4,), np.uint8)
    rgb = np.asarray(on_black)
    for c in range(3):
        rgba[..., c] = table[a, rgb[..., c]]
    rgba[..., 3] = a
    out = Image.fromarray(rgba, "RGBA")
    out.save(path, optimize=True)
    return out.size


# ------------------------------------------------------------------ raster preview

def _flatten(path, scale, tol=0.6):
    """Return list of (points, closed) polylines in pixel space."""
    polys, cur, closed_flags = [], None, []
    x = y = 0.0
    for c in path.cmds:
        t = c[0]
        if t == "M":
            if cur and len(cur) > 1:
                polys.append((cur, False))
            x, y = c[1] * scale, c[2] * scale
            cur = [(x, y)]
        elif t == "L":
            x, y = c[1] * scale, c[2] * scale
            cur.append((x, y))
        elif t == "C":
            x1, y1, x2, y2, x3, y3 = [v * scale for v in c[1:]]
            est = math.hypot(x1 - x, y1 - y) + math.hypot(x2 - x1, y2 - y1) + math.hypot(x3 - x2, y3 - y2)
            n = max(2, min(64, int(est / (tol * 4)) + 1))
            for i in range(1, n + 1):
                tt = i / n
                mt = 1 - tt
                px = mt ** 3 * x + 3 * mt * mt * tt * x1 + 3 * mt * tt * tt * x2 + tt ** 3 * x3
                py = mt ** 3 * y + 3 * mt * mt * tt * y1 + 3 * mt * tt * tt * y2 + tt ** 3 * y3
                cur.append((px, py))
            x, y = x3, y3
        else:
            if cur and len(cur) > 1:
                polys.append((cur, True))
                x, y = cur[0]
            cur = [(x, y)]
    if cur and len(cur) > 1:
        polys.append((cur, False))
    return polys


def _stroke_polys(pts, closed, w, cap, join):
    """Outline polygons for a stroked polyline: one quad per segment, plus round joins/caps as discs."""
    quads, discs = [], []
    seq = pts + [pts[0]] if closed else pts
    hw = w / 2
    for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-9:
            continue
        nx, ny = -dy / L * hw, dx / L * hw
        quads.append([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    inner = seq[1:-1] if not closed else seq[:-1]
    if join == "round" or len(seq) > 3:          # discs hide the notches between segments of curves
        discs += inner
    if not closed and cap == "round":
        discs += [seq[0], seq[-1]]
    return quads, discs, hw


def _fill_nonzero(img, pl, col):
    """Fills polygons with the nonzero winding rule: each ring adds +1 or -1 (by the way it turns) to the pixels it
    covers, and pixels whose sum is not 0 are painted. Holes in letters and rings stay open."""
    import numpy as np
    x0 = max(0, int(min(x for p in pl for x, _ in p)) - 1)
    y0 = max(0, int(min(y for p in pl for _, y in p)) - 1)
    x1 = min(img.size[0], int(max(x for p in pl for x, _ in p)) + 2)
    y1 = min(img.size[1], int(max(y for p in pl for _, y in p)) + 2)
    if x1 <= x0 or y1 <= y0:
        return
    wind = np.zeros((y1 - y0, x1 - x0), dtype=np.int16)
    for p in pl:
        a = sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))
        if a == 0:
            continue
        m = Image.new("1", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in p], fill=1)
        wind += np.asarray(m, dtype=np.int16) * (1 if a > 0 else -1)
    mask = Image.fromarray(((wind != 0) * 255).astype(np.uint8), "L").convert("1")
    img.paste(col, (x0, y0, x1, y1), mask)


def _draw_shape(img, dr, sh, polys, s):
    if sh.fill and sh.evenodd:
        from PIL import ImageChops
        pl = [p for p, _c in polys if len(p) >= 3]
        if pl:
            x0 = max(0, int(min(x for p in pl for x, _ in p)) - 1)
            y0 = max(0, int(min(y for p in pl for _, y in p)) - 1)
            x1 = min(img.size[0], int(max(x for p in pl for x, _ in p)) + 2)
            y1 = min(img.size[1], int(max(y for p in pl for _, y in p)) + 2)
            if x1 > x0 and y1 > y0:
                mask = Image.new("1", (x1 - x0, y1 - y0), 0)
                for p in pl:
                    px0, py0 = int(min(x for x, _ in p)) - x0 - 1, int(min(y for _, y in p)) - y0 - 1
                    px1, py1 = int(max(x for x, _ in p)) - x0 + 2, int(max(y for _, y in p)) - y0 + 2
                    px0, py0 = max(0, px0), max(0, py0)
                    px1, py1 = min(px1, x1 - x0), min(py1, y1 - y0)
                    if px1 <= px0 or py1 <= py0:      # ring entirely off the canvas
                        continue
                    tmp = Image.new("1", (px1 - px0, py1 - py0), 0)
                    ImageDraw.Draw(tmp).polygon([(x - x0 - px0, y - y0 - py0) for x, y in p], fill=1)
                    region = mask.crop((px0, py0, px0 + tmp.size[0], py0 + tmp.size[1]))
                    mask.paste(ImageChops.logical_xor(region, tmp), (px0, py0))
                img.paste(hex_to_rgb(sh.fill), (x0, y0, x1, y1), mask)
    elif sh.fill:
        col = hex_to_rgb(sh.fill)
        pl = [p for p, _c in polys if len(p) >= 3]
        if len(pl) > 1:                                    # nonzero winding: a ring turning the other way is a hole
            _fill_nonzero(img, pl, col)
        else:
            for pts in pl:
                dr.polygon(pts, fill=col)
    if sh.stroke and sh.width > 0:
        col = hex_to_rgb(sh.stroke)
        lw = sh.width * s
        for pts, closed in polys:
            if len(pts) < 2:
                continue
            if lw <= 2.5:
                dr.line(pts + [pts[0]] if closed else pts, fill=col, width=max(1, int(round(lw))))
                continue
            quads, discs, hw = _stroke_polys(pts, closed, lw, sh.cap, sh.join)
            for q in quads:
                dr.polygon(q, fill=col)
            for (px, py) in discs:
                dr.ellipse([px - hw, py - hw, px + hw, py + hw], fill=col)


def _use_cairo():
    """Cairo is used when pycairo is installed (set VSG_RENDERER=pil to force the old renderer)."""
    if os.environ.get("VSG_RENDERER", "").lower() == "pil":
        return False
    from . import raster_cairo
    return raster_cairo.available()


EXPORT_SS = 4          # supersampling for saved PNG/JPG files: 16 samples per pixel for smooth edges


def render(doc, max_side=1600, supersample=3, max_pixels=40_000_000, base=None, keep_ss=False):
    """Rasterize the doc with max_side pixels on the long side. Shapes are drawn at `supersample` times the size and
    box-averaged down (a true area average: smooth edges with no halos). Big images are drawn in horizontal strips
    so memory stays under about max_pixels supersampled pixels at a time."""
    if getattr(doc, "paint", None) is not None:             # a frame of a video that is painted, not drawn (geoart93)
        from .geoart93 import painted
        z = max_side / max(doc.width, doc.height)
        if callable(doc.paint):
            return doc.paint(max(1, int(round(doc.width * z))), max(1, int(round(doc.height * z))))
        return painted(doc, max(1, int(round(doc.width * z))), max(1, int(round(doc.height * z))))
    if _use_cairo():                                        # fast antialiased renderer (same look, a fraction of the time)
        from . import raster_cairo
        scale = max_side / max(doc.width, doc.height)
        px = doc.width * scale * doc.height * scale
        ss = 2 if (supersample >= 4 and px * 4 <= max_pixels) else 1   # saved files: a little extra smoothing
        if base is not None or keep_ss:
            ss = 1
        return raster_cairo.render(doc, max_side, base=base, ss=ss)
    scale = max_side / max(doc.width, doc.height)
    W = max(1, int(round(doc.width * scale)))
    H = max(1, int(round(doc.height * scale)))
    ss = max(1, int(supersample))
    s = scale * ss
    bg = hex_to_rgb(doc.background or "#FFFFFF")
    items = []
    for _, shapes in doc.layers:
        for sh in shapes:
            if not (sh.fill or (sh.stroke and sh.width > 0)):
                continue
            polys = _flatten(sh.path, s, tol=0.35)
            ys = [y for p, _c in polys for _x, y in p]
            if not ys:
                continue
            pad = (sh.width * s if sh.stroke else 0) + 2
            items.append((sh, polys, min(ys) - pad, max(ys) + pad))
    rows = max(1, int(max_pixels // (W * ss * ss)))        # output rows per strip
    if base is not None or keep_ss:                         # videos: draw over a picture of the parts that don't move
        rows = H
    out = Image.new("RGB", (W, H), bg) if rows < H else None
    margin = 64                                             # overlap rows so strip seams render exactly like one image
    for r0 in range(0, H, rows):
        r1 = min(H, r0 + rows)
        m0, m1 = max(0, r0 - margin), min(H, r1 + margin)
        y0, y1 = m0 * ss, m1 * ss
        img = base.copy() if base is not None else Image.new("RGB", (W * ss, y1 - y0), bg)
        dr = ImageDraw.Draw(img)
        for sh, polys, ya, yb in items:
            if yb < y0 or ya > y1:
                continue
            if y0:
                polys = [([(x, y - y0) for x, y in p], c) for p, c in polys]
            _draw_shape(img, dr, sh, polys, s)
        if keep_ss:
            return img
        if ss > 1:
            img = img.reduce(ss)
        if out is None:
            return img
        out.paste(img.crop((0, r0 - m0, W, r0 - m0 + (r1 - r0))), (0, r0))
    return out
