"""A logo of the user's own (SVG, PNG, JPG, WEBP, GIF, BMP) as one clean shape that the lettering styles can use in place of a word.
What a file gives is kept in the app's settings folder under a short name, so designs made with it can be drawn again."""
import hashlib
import json
import math
import os
import random
import re

import numpy as np
import pyclipper as pc
from PIL import Image, ImageFilter

from .core import Doc, Path, Shape, circle, ellipse, polygon, rect
from .overprint import SC, _union

SIDE = 1500                                                                   # the picture it is read off, in pixels
UNIT = 1000                                                                   # the long side of the finished shape
KINDS = (".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff")
_KEPT = {}


class NoLogo(ValueError):
    """Said to the user as it is."""


# ---------------------------------------------------------------- SVG: shapes, groups and fills (what logos are made of)
_NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
_NAMES = {"black": "#000000", "white": "#FFFFFF", "red": "#FF0000", "green": "#008000", "blue": "#0000FF", "yellow": "#FFFF00", "orange": "#FFA500", "purple": "#800080", "pink": "#FFC0CB", "gray": "#808080", "grey": "#808080", "gold": "#FFD700", "navy": "#000080", "teal": "#008080"}


def _home():
    from .uploader import config_dir                                          # only when it is needed: the phone page has no such thing
    return config_dir()


def _colour(c, now="#000000"):
    c = (c or "").strip().lower()
    if c in ("none", "transparent"):
        return None
    if c.startswith("#"):
        c = c[1:]
        c = "".join(q * 2 for q in c[:3]) if len(c) in (3, 4) else c[:6]
        return "#" + c.upper() if re.fullmatch(r"[0-9a-f]{6}", c) else now
    if c.startswith("rgb"):
        v = [float(q) for q in _NUM.findall(c)[:3]]
        return "#%02X%02X%02X" % tuple(int(max(0, min(255, q))) for q in v) if len(v) == 3 else now
    return _NAMES.get(c, "#444444" if c.startswith("url") else now)


def _arc(x0, y0, rx, ry, turn, large, sweep, x, y):
    """An elliptical arc as points."""
    if not rx or not ry or (x0, y0) == (x, y):
        return [(x, y)]
    rx, ry, a = abs(rx), abs(ry), math.radians(turn)
    c, s = math.cos(a), math.sin(a)
    dx, dy = (x0 - x) / 2, (y0 - y) / 2
    p, q = c * dx + s * dy, -s * dx + c * dy
    k = max(1.0, math.sqrt(p * p / rx / rx + q * q / ry / ry))
    rx, ry = rx * k, ry * k
    z = max(0.0, (rx * rx * ry * ry - rx * rx * q * q - ry * ry * p * p) / max(1e-12, rx * rx * q * q + ry * ry * p * p))
    z = math.sqrt(z) * (-1 if bool(large) == bool(sweep) else 1)
    cx, cy = z * rx * q / ry, -z * ry * p / rx
    mx, my = c * cx - s * cy + (x0 + x) / 2, s * cx + c * cy + (y0 + y) / 2
    t0, t1 = math.atan2((q - cy) / ry, (p - cx) / rx), math.atan2((-q - cy) / ry, (-p - cx) / rx)
    d = t1 - t0
    d += math.tau if sweep and d < 0 else -math.tau if not sweep and d > 0 else 0
    n = max(4, int(abs(d) * 16))
    return [(mx + rx * math.cos(t0 + d * i / n) * c - ry * math.sin(t0 + d * i / n) * s, my + rx * math.cos(t0 + d * i / n) * s + ry * math.sin(t0 + d * i / n) * c) for i in range(1, n + 1)]


def _path(d):
    P, x, y, sx, sy, last = Path(), 0.0, 0.0, 0.0, 0.0, None
    for cmd, args in re.findall(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)", d):
        low = cmd.lower()
        if low == "a":                                                        # its two flags may stand without a blank after them
            v, i = [], 0
            while i < len(args):
                m = re.compile(r"[\s,]*").match(args, i)
                i = m.end()
                if i >= len(args):
                    break
                m = re.compile(r"[01]").match(args, i) if len(v) % 7 in (3, 4) else _NUM.match(args, i)
                if not m:
                    break
                v.append(float(m.group()))
                i = m.end()
        else:
            v = [float(q) for q in _NUM.findall(args)]
        n = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}[low]
        if low == "z":
            P.Z()
            x, y, last = sx, sy, None
            continue
        for k in range(0, len(v) - n + 1, n):
            q, ox, oy = v[k:k + n], x if cmd.islower() else 0, y if cmd.islower() else 0
            if low == "m" and k == 0:
                x, y = q[0] + ox, q[1] + oy
                sx, sy = x, y
                P.M(x, y)
            elif low in ("m", "l"):
                x, y = q[0] + ox, q[1] + oy
                P.L(x, y)
            elif low == "h":
                x = q[0] + ox
                P.L(x, y)
            elif low == "v":
                y = q[0] + oy
                P.L(x, y)
            elif low in ("c", "s"):
                a = (q[0] + ox, q[1] + oy) if low == "c" else ((2 * x - last[1], 2 * y - last[2]) if last and last[0] == "c" else (x, y))
                b, e = (q[-4] + ox, q[-3] + oy), (q[-2] + ox, q[-1] + oy)
                P.C(*a, *b, *e)
                (x, y), last = e, ("c", *b)
                continue
            elif low in ("q", "t"):
                b = (q[0] + ox, q[1] + oy) if low == "q" else ((2 * x - last[1], 2 * y - last[2]) if last and last[0] == "q" else (x, y))
                e = (q[-2] + ox, q[-1] + oy)
                P.C(x + (b[0] - x) * 2 / 3, y + (b[1] - y) * 2 / 3, e[0] + (b[0] - e[0]) * 2 / 3, e[1] + (b[1] - e[1]) * 2 / 3, *e)
                (x, y), last = e, ("q", *b)
                continue
            else:
                for p in _arc(x, y, q[0], q[1], q[2], q[3], q[4], q[5] + ox, q[6] + oy):
                    P.L(*p)
                x, y = q[5] + ox, q[6] + oy
            last = None
    return P


def _moved(t):
    """transform="..." as (a, b, c, d, e, f)."""
    M = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", t or ""):
        v = [float(q) for q in _NUM.findall(args)]
        if name == "matrix" and len(v) == 6:
            N = tuple(v)
        elif name == "translate" and v:
            N = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale" and v:
            N = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "rotate" and v:
            c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            x, y = (v[1], v[2]) if len(v) > 2 else (0, 0)
            N = (c, s, -s, c, x - c * x + s * y, y - s * x - c * y)
        elif name in ("skewX", "skewY") and v:
            k = math.tan(math.radians(v[0]))
            N = (1, 0, k, 1, 0, 0) if name == "skewX" else (1, k, 0, 1, 0, 0)
        else:
            continue
        M = _mul(M, N)
    return M


def _mul(M, N):
    a, b, c, d, e, f = M
    g, h, i, j, k, m = N
    return (a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * m + e, b * k + d * m + f)


def _svg(text):
    """The shapes of an SVG as a page of the app."""
    import xml.etree.ElementTree as ET
    if "<!ENTITY" in text:
        raise NoLogo("This SVG uses definitions the app doesn't read. Save it as a plain SVG or a PNG.")
    text = re.sub(r"<!DOCTYPE[^>]*>", "", text)
    try:
        top = ET.fromstring(text)
    except ET.ParseError:
        raise NoLogo("This SVG file is damaged, or no SVG at all.") from None
    tag = lambda e: e.tag.rsplit("}", 1)[-1] if isinstance(e.tag, str) else ""
    css = {}
    for e in top.iter():
        if tag(e) == "style":
            for names, body in re.findall(r"([^{}]+)\{([^}]*)\}", e.text or ""):
                for nm in names.split(","):
                    css.setdefault(nm.strip(), {}).update(q.split(":", 1) for q in body.split(";") if ":" in q)
    ids = {e.get("id"): e for e in top.iter() if e.get("id")}
    shapes = []

    def num(e, k, d=0.0):
        m = _NUM.match((e.get(k) or "").strip())
        return float(m.group()) if m else d

    def walk(e, M, look, deep=0):
        t = tag(e)
        if t in ("defs", "clipPath", "mask", "symbol", "metadata", "style", "script", "title", "desc", "pattern", "linearGradient", "radialGradient", "div", "filter", "marker") and deep and t != "symbol" or deep > 40:
            return
        look = dict(look)
        got = {k: e.get(k) for k in ("fill", "stroke", "stroke-width", "fill-rule", "display", "visibility", "opacity", "fill-opacity", "color") if e.get(k) is not None}
        for nm in [t] + ["." + c for c in (e.get("class") or "").split()] + ["#" + (e.get("id") or "")]:
            got.update({k.strip(): v.replace("!important", "").strip() for k, v in css.get(nm, {}).items()})
        got.update({k.strip(): v.strip() for k, v in (q.split(":", 1) for q in (e.get("style") or "").split(";") if ":" in q)})
        look.update(got)
        if look.get("display") == "none" or look.get("visibility") == "hidden" or got.get("opacity") in ("0", "0.0") or got.get("fill-opacity") in ("0", "0.0"):
            return
        M = _mul(M, _moved(e.get("transform")))
        P = None
        if t == "path":
            P = _path(e.get("d") or "")
        elif t == "rect":
            P = rect(num(e, "x"), num(e, "y"), num(e, "width"), num(e, "height"))
            if num(e, "rx") or num(e, "ry"):
                from .core import rounded_rect
                P = rounded_rect(num(e, "x"), num(e, "y"), num(e, "width"), num(e, "height"), num(e, "rx") or num(e, "ry"))
        elif t == "circle":
            P = circle(num(e, "cx"), num(e, "cy"), num(e, "r"))
        elif t == "ellipse":
            P = ellipse(num(e, "cx"), num(e, "cy"), num(e, "rx"), num(e, "ry"))
        elif t in ("polygon", "polyline"):
            v = [float(q) for q in _NUM.findall(e.get("points") or "")]
            P = polygon(list(zip(v[::2], v[1::2]))) if len(v) > 5 else None
        elif t == "line":
            P = Path().M(num(e, "x1"), num(e, "y1")).L(num(e, "x2"), num(e, "y2"))
            look["fill"] = "none"
        elif t == "use":
            to = ids.get((e.get("href") or e.get("{http://www.w3.org/1999/xlink}href") or "").lstrip("#"))
            if to is not None and to is not e:
                walk(to, _mul(M, (1, 0, 0, 1, num(e, "x"), num(e, "y"))), look, deep + 1)
        if P is not None and P.cmds:
            here = _colour(look.get("color")) or "#000000"
            pick = lambda k, d: here if (look.get(k) or "").strip().lower() == "currentcolor" else _colour(look.get(k, d))
            fill, line = pick("fill", "#000000"), pick("stroke", "none")
            wide = float((_NUM.findall(look.get("stroke-width", "1")) or ["1"])[0]) * math.sqrt(abs(M[0] * M[3] - M[1] * M[2]))
            a, b, c, d, u, w = M
            shapes.append(Shape(P.map(lambda x, y: (a * x + c * y + u, b * x + d * y + w)), fill=fill, stroke=line, width=wide if line else 0, evenodd="evenodd" in look.get("fill-rule", "")))
        for q in e:
            walk(q, M, look, deep + 1)
    walk(top, (1, 0, 0, 1, 0, 0), {})
    shapes = [s for s in shapes if s.fill or s.stroke]
    if not shapes:
        raise NoLogo("There are no shapes in this SVG. If its letters are text, turn them into outlines first, or use a PNG.")
    return shapes


def _picture(path):
    """The file as a picture with a see-through ground."""
    ext = os.path.splitext(path)[1].lower()
    if ext not in KINDS:
        raise NoLogo("Use an SVG, PNG, JPG, WEBP, GIF or BMP file.")
    if os.path.getsize(path) > 60_000_000:
        raise NoLogo("That file is too large for a logo.")
    if ext == ".svg":
        from .export import render
        with open(path, encoding="utf-8", errors="replace") as fh:
            shapes = _svg(fh.read())
        B = [s.bbox() for s in shapes]
        x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)
        w, h = max(1e-6, x1 - x0), max(1e-6, y1 - y0)
        k = 1000 / max(w, h)
        e = 30
        two = []
        for bg in ("#FFFFFF", "#000000"):                                     # on white and on black: what differs is see-through
            doc = Doc(w * k + 2 * e, h * k + 2 * e, bg)
            for s in shapes:
                doc.add("Logo", Shape(s.path.map(lambda x, y: ((x - x0) * k + e, (y - y0) * k + e)), fill=s.fill, stroke=s.stroke, width=s.width * k, evenodd=s.evenodd))
            two.append(np.asarray(render(doc, SIDE).convert("RGB")).astype(int))
        a = np.clip(255 - (two[0] - two[1]).mean(2), 0, 255)
        rgb = np.where(a[..., None] > 8, np.clip(two[1] * 255 / np.maximum(a, 1)[..., None], 0, 255), 0)
        return Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), "RGBA")
    try:
        im = Image.open(path)
        im.load()
        from PIL import ImageOps
        im = ImageOps.exif_transpose(im).convert("RGBA")
    except Exception:
        raise NoLogo("The app can't open that picture.") from None
    k = SIDE / max(im.size)
    return im.resize((max(8, round(im.width * k)), max(8, round(im.height * k))), Image.LANCZOS if k < 1 else Image.BICUBIC)


def _fewer(P, tol):
    """The corners that matter of a closed outline: none of the others is further than tol from it (Douglas-Peucker)."""
    n = len(P)
    if n < 8:
        return P
    A = np.array(P, float)
    far = int(np.argmax(((A - A[0]) ** 2).sum(1)))
    keep_, todo = {0, far}, [(0, far), (far, n)]
    A = np.vstack([A, A[:1]])
    while todo:
        i, j = todo.pop()
        if j - i < 2:
            continue
        d = A[j] - A[i]
        q = A[i + 1:j] - A[i]
        L = math.hypot(*d)
        e = np.abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / L if L > 1e-9 else np.hypot(q[:, 0], q[:, 1])
        k = int(np.argmax(e))
        if e[k] > tol:
            k += i + 1
            keep_.add(k)
            todo += [(i, k), (k, j)]
    return [P[i] for i in sorted(keep_)]


def shape_of(path, inside=False):
    """The logo as rings of whole numbers, its long side UNIT * SC. inside: take what is lighter or darker within it, not its outline."""
    from .geoart69 import _areas
    im = _picture(path)
    a = np.asarray(im).astype(float)
    solid = a[..., 3] / 255
    clear = (solid < 0.4).mean()
    if clear > 0.02 and not inside:
        F = solid
    else:
        rgb = a[..., :3]
        if clear > 0.02:                                                      # the colour most of it has, against the rest
            on = solid > 0.6
            q = (rgb[on] // 24).astype(int)
            code = q[:, 0] * 400 + q[:, 1] * 20 + q[:, 2]
            top = np.bincount(code).argmax()
            ground = rgb[on][code == top].mean(0)
        else:                                                                 # the colour round the edge of the picture
            e = max(2, min(a.shape[:2]) // 60)
            ground = np.median(np.concatenate([rgb[:e].reshape(-1, 3), rgb[-e:].reshape(-1, 3), rgb[:, :e].reshape(-1, 3), rgb[:, -e:].reshape(-1, 3)]), 0)
        far = np.sqrt(((rgb - ground) ** 2).sum(2))
        hist, edges = np.histogram(far, 128)                                  # the best place to cut between ground and logo
        p, mid = hist / hist.sum(), (edges[:-1] + edges[1:]) / 2
        w = np.cumsum(p)
        mu = np.cumsum(p * mid)
        var = (mu[-1] * w - mu) ** 2 / np.maximum(1e-9, w * (1 - w))
        cut = max(22.0, float(mid[int(np.argmax(var))]))
        F = np.clip(far / cut / 2, 0, 1) * (solid > 0.5)
        if inside and clear <= 0.02:
            F = 1 - F
    F = np.asarray(Image.fromarray((F * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    if not 0.002 < (F > 0.5).mean() < 0.985:
        raise NoLogo("No logo stands out in that picture. Try one on a plain or see-through background.")
    R = _areas(F - 0.5, 0.0, 1.0)
    R = [_fewer(r, 0.06 * SC) for r in R]
    big = (F.shape[0] * F.shape[1]) * 0.00002 * SC * SC
    R = [r for r in R if len(r) > 2 and abs(pc.Area(r)) > big]
    if not R:
        raise NoLogo("No logo stands out in that picture.")
    U = pc.SimplifyPolygons(R, pc.PFT_EVENODD)
    xs, ys = [x for r in U for x, _ in r], [y for r in U for _, y in r]
    k = UNIT * SC / max(max(xs) - min(xs), max(ys) - min(ys), 1)
    return [[(int((x - min(xs)) * k), int((y - min(ys)) * k)) for x, y in r] for r in U]


# ---------------------------------------------------------------- kept for the designs that use them
def keep(path, inside=False):
    """Import a logo file; gives the name designs refer to it by."""
    U = shape_of(path, inside)
    name = re.sub(r"[^A-Za-z0-9 _-]+", " ", os.path.splitext(os.path.basename(path))[0]).strip()[:40] or "logo"
    key = hashlib.sha1(json.dumps(U).encode()).hexdigest()[:12]
    d = os.path.join(_home(), "logos")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, key + ".json"), "w", encoding="utf-8") as fh:
        json.dump({"name": name, "rings": U}, fh)
    _KEPT[key] = U
    return key, name


def rings(key):
    """The shape kept under that name, or None."""
    if not re.fullmatch(r"[0-9a-f]{12}", key or ""):
        return None
    if key not in _KEPT:
        try:
            with open(os.path.join(_home(), "logos", key + ".json"), encoding="utf-8") as fh:
                _KEPT[key] = [[(int(x), int(y)) for x, y in r] for r in json.load(fh)["rings"]]
        except (OSError, ValueError, KeyError, TypeError):
            return None
    return _KEPT[key]


def thorns(U, amount, seed=1):
    """Let thorns grow out of a shape, as in the lettering of metal bands. amount: 0 none, 1 some, 2 a thicket."""
    if amount <= 0:
        return U
    r = random.Random(seed)
    xs, ys = [x for q in U for x, _ in q], [y for q in U for _, y in q]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    m = (w * h) ** 0.5 * 0.55 + 0.12 * max(w, h)
    out = [list(q) for q in U]

    def spike(x, y, a, L, wide, bend, deep):
        n = 9
        A, B, P = [], [], []
        for i in range(n + 1):
            t = i / n
            P.append((x, y, a, wide * (1 - t) ** 1.25 / 2 + (0 if i == n else 0.0011 * m)))
            a += bend / n
            x, y = x + math.cos(a) * L / n, y + math.sin(a) * L / n
        for px, py, pa, z in P:
            A.append((int(px - math.sin(pa) * z), int(py + math.cos(pa) * z)))
            B.append((int(px + math.sin(pa) * z), int(py - math.cos(pa) * z)))
        out.append(A + B[::-1])
        if deep and L > 0.10 * m:                                             # small ones on the large
            for k in range(r.randint(2, 4)):
                q = P[r.randint(2, n - 2)]
                spike(q[0], q[1], q[2] + r.choice([-1, 1]) * r.uniform(0.5, 1.1), L * r.uniform(0.18, 0.36), q[3] * 1.9, r.uniform(-0.8, 0.8), False)
    gap = m * (0.060 if amount == 1 else 0.034)
    for q in U:
        n = len(q)
        outer = pc.Orientation(q)
        L = [math.dist(q[i], q[(i + 1) % n]) for i in range(n)]
        go, total = r.uniform(0, gap), sum(L)
        if total < gap * 3:
            continue
        at, i = 0.0, 0
        while go < total:
            while i < n - 1 and at + L[i] < go:
                at += L[i]
                i += 1
            a, b = q[i], q[(i + 1) % n]
            t = (go - at) / max(1e-9, L[i])
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            d = math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2             # away from the shape
            if outer:
                u, z = (x - cx) / max(1, w / 2), (y - cy) / max(1, h / 2)     # the further out, the longer
                rim = max(abs(u), abs(z))
                size = m * r.uniform(0.05, 0.12) * (0.6 + 0.9 * rim ** 2)
                if rim > 0.72 and r.random() < (0.16 if amount == 1 else 0.24):
                    size *= r.uniform(1.8, 3.2)
                a0 = d + r.uniform(-0.45, 0.45)
                spike(x - math.cos(d) * 0.006 * m, y - math.sin(d) * 0.006 * m, a0, size, m * r.uniform(0.016, 0.030) * (1 + 0.4 * (size > 0.2 * m)), r.uniform(-0.9, 0.9) + (0.5 if u * math.cos(d) > 0 else 0) * (1 if d % math.tau < math.pi else -1), True)
            else:
                size = min(m * r.uniform(0.02, 0.05), total * 0.10)
                spike(x, y, d + r.uniform(-0.3, 0.3), size, m * 0.014, r.uniform(-0.5, 0.5), False)
            go += gap * r.uniform(0.5, 1.6)
    return pc.SimplifyPolygons(_union(out[len(U):]) and _with(U, out[len(U):]), pc.PFT_NONZERO)


def _with(U, T):
    c = pc.Pyclipper()
    c.AddPaths(U, pc.PT_SUBJECT, True)
    c.AddPaths([t if pc.Orientation(t) else t[::-1] for t in T], pc.PT_CLIP, True)
    return c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_NONZERO)
