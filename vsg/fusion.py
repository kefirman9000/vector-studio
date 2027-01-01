"""Two genres in one picture.

The setting `blend` names the genres that may join in ("Textures;Seamless patterns"); each design picks one of them, and
a style of it, from its own number, so it comes out the same every time. `blend_way` says how they meet:
  window  - the main design runs in the windows of an old computer, the other genre is the page behind
  sticker - the main design is cut out with a white edge and stuck on the other one
  shape   - the main design seen through large shapes that lie on the other one
  patch   - squares of both, like a quilt
  poster  - a loud poster: the main design large, a piece of the other one, a word in heavy type
  dither  - the main design drawn again in coarse pixels, in the colours of the other one
Everything stays flat shapes, so it exports like any other design."""
import math
import random
import re
import zlib

from . import params
from .core import Doc, Path, Shape, luminance, mix, rect, smooth_closed

WAYS = {"auto": "Surprise me", "window": "In computer windows", "sticker": "As a cut-out sticker", "shape": "Seen through big shapes", "patch": "Patchwork of both", "poster": "Brutalist poster", "dither": "Dithered pixels in its colors"}
#         genres that make a good page behind something else
BACK = ["Abstract backgrounds", "Modern abstract backgrounds", "Textures", "Seamless patterns", "Mandalas & geometric", "Retro & love"]
#         full pictures and figures
SCENE = ["Retro 3D & dither", "Isometric", "Tech & digital", "Graffiti writing", "Bling lettering", "Underground", "Metal band logos", "Logo symbols", "Valentine's Day", "Holiday scenes", "Christmas", "Spring holidays", "Pop graffiti figures", "Abstract face art",
         "Character styles", "People & concept scenes", "Trending element sets", "Kawaii", "Kids", "Video games", "Music", "Food & drink", "Botanical", "Travel & summer", "Sports & fitness", "Retro posters", "Cybersecurity",
         "AI & futuristic", "Medical & science", "Finance & business", "Eco & green energy", "Tools & construction", "Beauty & spa", "Casino & games", "Family & baby", "Hobbies & lifestyle", "Zodiac & astrology", "3D icons & shapes"]
#         styles that are lost behind something, or full of small print
SKIP = {"brick_free", "festive", "calendar", "city_poster", "type_poster"}
SHORT = {"Retro 3D & dither": "Retro 3D", "Valentine's Day": "Valentine", "People & concept scenes": "People", "Trending element sets": "Element", "Abstract backgrounds": "Abstract", "Modern abstract backgrounds": "Modern Abstract", "Seamless patterns": "Pattern", "Textures": "Texture",
         "Mandalas & geometric": "Mandala", "Retro & love": "Retro", "Logo symbols": "Symbol", "Tech & digital": "Tech", "Graffiti writing": "Graffiti", "Bling lettering": "Bling", "Glitter graphics (2000s)": "Glitter", "Gangster glitter": "Gangster Glitter", "Metal band logos": "Metal Logo", "Holiday scenes": "Holiday", "Spring holidays": "Spring", "Pop graffiti figures": "Pop Art",
         "Abstract face art": "Abstract Face", "Character styles": "Character", "Video games": "Gaming", "Food & drink": "Food", "Travel & summer": "Summer", "Sports & fitness": "Sports", "Retro posters": "Retro Poster", "AI & futuristic": "Futuristic", "Medical & science": "Science",
         "Finance & business": "Finance", "Eco & green energy": "Eco", "Tools & construction": "Tools", "Beauty & spa": "Beauty", "Casino & games": "Casino", "Family & baby": "Family", "Hobbies & lifestyle": "Hobby", "Zodiac & astrology": "Zodiac", "3D icons & shapes": "3D Shapes"}


def eligible(cat):
    return cat in BACK or cat in SCENE


def partners(cat):
    """The genres that go with this one, the ones that make good pages first."""
    return [c for c in BACK + SCENE if c != cat] if eligible(cat) else []


def ways(cat, other):
    if other in BACK:
        return ["window", "sticker", "sticker", "shape", "shape", "poster", "dither"]
    if cat in BACK:                                                           # a pattern or texture as the main thing: shapes and squares of it
        return ["window", "shape", "patch", "poster"]
    return ["window", "window", "shape", "patch", "poster", "dither"]


def _choose(names, seed, salt):
    """One of the names, from the design's number: it stays the same when names are added to the list."""
    return max(names, key=lambda n: zlib.crc32(f"{salt}|{seed}|{n}".encode()))


# ---------------------------------------------------------------- tools
def _polys(sh, tol):
    """A shape as clean clipper polygons: (fill, stroke)."""
    import pyclipper as pc

    from .outline import _fill_polys, _stroke_polys
    f = s = None
    if sh.fill:
        P = [q for q in _fill_polys(sh.path, tol) if len(q) > 2]
        if P:
            f = pc.SimplifyPolygons(P, pc.PFT_EVENODD if sh.evenodd else pc.PFT_NONZERO)
    if sh.stroke and sh.width > 0:
        s = _stroke_polys(sh, tol)
    return f, s


def _and(P, Q):
    import pyclipper as pc
    c = pc.Pyclipper()
    try:
        c.AddPaths(P, pc.PT_SUBJECT, True)
        c.AddPaths(Q, pc.PT_CLIP, True)
        return c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO)
    except pc.ClipperException:
        return []


def _path(P):
    q = Path()
    for r in P:
        q.M(r[0][0] / 100, r[0][1] / 100)
        for x, y in r[1:]:
            q.L(x / 100, y / 100)
        q.Z()
    return q


def flat(doc):
    """All shapes of a design in order, its page colour first."""
    out = [Shape(rect(0, 0, doc.width, doc.height), fill=doc.background)] if doc.background else []
    for _n, L in doc.layers:
        out += L
    return out


def paste(doc, layer, shapes, dx, dy, region):
    """Put shapes on doc, moved by (dx, dy), only inside region: ("rect", x, y, w, h) or polygons in page units."""
    L = doc.layer(layer)
    if region[0] == "rect":
        _r, x, y, w, h = region
        Q = [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
        whole = lambda b: b[0] >= x and b[1] >= y and b[2] <= x + w and b[3] <= y + h
    else:
        Q = region
        whole = _within(Q)
    xs, ys = [p[0] for r in Q for p in r], [p[1] for r in Q for p in r]
    X0, Y0, X1, Y1 = min(xs), min(ys), max(xs), max(ys)
    C = [[(int(a * 100), int(b * 100)) for a, b in r] for r in Q]
    tol = max(doc.width, doc.height) / 7000
    for sh in shapes:
        s = sh.moved(dx, dy) if dx or dy else sh
        b = s.bbox()
        if b[2] <= X0 or b[3] <= Y0 or b[0] >= X1 or b[1] >= Y1:
            continue
        if whole(b):
            L.append(s)
            continue
        f, st = _polys(s, tol)
        for P, c in ((f, s.fill), (st, s.stroke)):
            if P:
                R = _and(P, C)
                if R:
                    L.append(Shape(_path(R), fill=c, evenodd=True))


def _within(Q):
    """A quick test for boxes that lie completely inside the polygons: those shapes stay as they are."""
    import cv2
    import numpy as np
    xs, ys = [p[0] for r in Q for p in r], [p[1] for r in Q for p in r]
    X0, Y0 = min(xs), min(ys)
    k = 700 / max(max(xs) - X0, max(ys) - Y0)
    M = np.zeros((702, 702), np.uint8)
    cv2.fillPoly(M, [np.array([((a - X0) * k, (b - Y0) * k) for a, b in r], np.int32) for r in Q], 1)
    M = cv2.erode(M, np.ones((3, 3), np.uint8))
    I = cv2.integral(M)

    def whole(b):
        x0, y0, x1, y1 = int((b[0] - X0) * k) - 1, int((b[1] - Y0) * k) - 1, int((b[2] - X0) * k) + 2, int((b[3] - Y0) * k) + 2
        if x0 < 0 or y0 < 0 or x1 > 702 or y1 > 702:
            return False
        return I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0] == (x1 - x0) * (y1 - y0)
    return whole


def _tile(polys, x, y, s):
    return [[(x + a * s, y + b * s) for a, b in r] for r in polys]


def _shape(kind, rng):
    """A large simple shape in a box 1 x 1."""
    T = math.tau
    if kind == "circle":
        return [[(0.5 + 0.5 * math.cos(T * i / 160), 0.5 + 0.5 * math.sin(T * i / 160)) for i in range(160)]]
    if kind == "arch":
        return [[(0.12, 1.0), (0.12, 0.38)] + [(0.5 - 0.38 * math.cos(math.pi * i / 80), 0.38 - 0.38 * math.sin(math.pi * i / 80)) for i in range(1, 80)] + [(0.88, 0.38), (0.88, 1.0)]]
    if kind == "flower":
        n = rng.choice([8, 10, 12])                                           # round petals
        r = lambda i: 0.4 + 0.1 * abs(math.sin(n * T * i / 960)) ** 0.7
        return [[(0.5 + r(i) * math.cos(T * i / 480), 0.5 + r(i) * math.sin(T * i / 480)) for i in range(480)]]
    if kind == "pill":
        a = [(0.5 + 0.28 * math.cos(math.pi * (1 + i / 60)), 0.28 + 0.28 * math.sin(math.pi * (1 + i / 60))) for i in range(61)]
        return [a + [(1 - x, 1 - y) for x, y in a]]
    if kind == "blob":
        p = [(rng.uniform(0.03, 0.055), rng.uniform(0, T)) for _ in range(4)]
        q = [(0.5 + (0.41 + sum(a * math.sin((k + 2) * T * i / 260 + f) for k, (a, f) in enumerate(p)) * 0.6) * math.cos(T * i / 260), 0.5 + (0.41 + sum(a * math.sin((k + 2) * T * i / 260 + f) for k, (a, f) in enumerate(p)) * 0.6) * math.sin(T * i / 260)) for i in range(260)]
        return [q]
    if kind == "heart":
        q = [(16 * math.sin(t) ** 3, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (T * i / 240 for i in range(240))]
        return [[(0.5 + a / 34, 0.47 + b / 34) for a, b in q]]
    return [[(0.5, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5)]]


def _closer(doc):
    """Step closer when a design leaves a lot of room around its subject."""
    W, H = doc.width, doc.height
    B = [s.bbox() for _n, L in doc.layers for s in L]
    B = [b for b in B if (b[2] - b[0]) * (b[3] - b[1]) < 0.8 * W * H and b[2] > 0 and b[3] > 0 and b[0] < W and b[1] < H]
    if not B:
        return doc
    x0, y0, x1, y1 = max(0, min(b[0] for b in B)), max(0, min(b[1] for b in B)), min(W, max(b[2] for b in B)), min(H, max(b[3] for b in B))
    z = min(W * 0.92 / max(1, x1 - x0), H * 0.92 / max(1, y1 - y0), 2.4)
    if z < 1.1:
        return doc
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    fn = lambda x, y: (W / 2 + (x - cx) * z, H / 2 + (y - cy) * z)
    for _n, L in doc.layers:
        for i, s in enumerate(L):
            b = s.path.bbox()
            if b[0] <= 0 and b[1] <= 0 and b[2] >= W and b[3] >= H:           # a full page stays one
                continue
            L[i] = Shape(s.path.map(fn), s.fill, s.stroke, s.width * z, s.cap, s.join, s.evenodd)
    return doc


# ---------------------------------------------------------------- the two designs
class Pair:
    """The main design and the other one, each at whatever size is asked for."""

    def __init__(o, mod, cat, style, seed, mood, season, rp, other):
        from . import batch
        o.b, o.mod, o.style, o.seed, o.mood, o.season, o.other = batch, mod, style, seed, mood, season, other
        o.cat = cat
        o.rp = params.RenderParams.from_dict(dict(rp.to_dict(), blend="", copy_space="none", mix_style=""))
        o.mod2 = batch.CATEGORIES[other][1]
        names = [k for k in o.mod2.STYLES if k not in SKIP and not k.startswith(("os_", "city_", "flag_"))]
        o.style2 = _choose(names, seed, "style")
        o.info = None

    def main(o, w, h, k=0):
        doc, info, _m = o.b.make_one(o.mod, o.style, o.seed + k * 7919, round(w), round(h), o.mood, o.season, o.rp)
        if o.info is None:
            o.info = info
        return _closer(doc)

    def side(o, w, h, k=0):
        rp = params.RenderParams.from_dict(dict(o.rp.to_dict(), word="", countries="", theme="", place="", outline=False))
        doc, info, _m = o.b.make_one(o.mod2, o.style2, o.seed * 3 + 11 + k * 7919, round(w), round(h), o.mood, o.season, rp)
        o.info2 = info
        return doc


def _pic(doc, side):
    import numpy as np

    from .export import render
    return np.asarray(render(doc, side).convert("RGB")).astype(np.float32)


def _colours(doc, n=5):
    """The main colours of a design, darkest first."""
    from PIL import Image
    im = Image.fromarray(_pic(doc, 160).astype("uint8")).quantize(12, kmeans=1)
    pal, cnt = im.getpalette(), sorted(im.getcolors(), reverse=True)
    cols = ["#%02X%02X%02X" % tuple(pal[3 * i:3 * i + 3]) for _c, i in cnt]
    out = []
    for c in cols:
        if all(math.dist(_rgb(c), _rgb(q)) > 60 for q in out):
            out.append(c)
    return sorted(out[:n], key=luminance)


def _rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def _loud(cols, page):
    """The most colourful of the colours, away from the page's own."""
    sat = lambda c: max(_rgb(c)) - min(_rgb(c))
    ok = [c for c in cols if math.dist(_rgb(c), _rgb(page)) > 110] or ["#FFD23A", "#FF5A8A", "#2A8AF0"]
    return max(ok, key=sat)


# ---------------------------------------------------------------- the ways
def w_window(p, rng, W, H):
    from .retro_os2 import SKINS, Desk, pointer
    from .retro_os3 import put
    m, A = min(W, H), W / H
    back = p.side(W, H)
    skin = rng.choice([s for s in ("classic", "classic", "bubblegum", "mint", "night", "butter", "sky") if s in SKINS])
    o = Desk(rng, W, H, skin)
    o.doc.background = back.background or "#FFFFFF"
    o.bg = o.doc.background
    paste(o.doc, "Behind", flat(back), 0, 0, ("rect", 0, 0, W, H))
    o.doc.layers.insert(0, o.doc.layers.pop())
    lay = rng.choice(["one", "one", "trail", "trail", "two"]) if A > 0.8 else rng.choice(["one", "trail", "two"])
    title = f"{SHORT.get(p.cat, p.cat).upper().split()[0]}.{rng.choice(['EXE', 'BMP', 'GIF'])}"
    t = o.t

    def window(x, y, w, h, k):
        ix, iy, iw, ih = o.win(x, y, w, h, title, shadow=m * 0.012)
        o.bevel(ix + t, iy + t, iw - 2 * t, ih - 2 * t, False)
        r = ix + 4 * t, iy + 4 * t, iw - 8 * t, ih - 8 * t
        d = p.main(r[2], r[3], k)
        paste(o.doc, "Windows", flat(d), r[0], r[1], ("rect", *r))
    if lay == "two":
        if A > 1.2:
            w, h = W * 0.5, H * 0.62
            P = [(W * 0.05, H * 0.07, w, h), (W * 0.45, H * 0.3, w, h)]
        else:
            w, h = W * 0.8, H * 0.42
            P = [(W * 0.05, H * 0.06, w, h), (W * 0.15, H * 0.5, w, h)]
        for k, q in enumerate(P):
            window(*q, k)
        x, y, w, h = P[-1]
    else:
        w, h = (W * (0.7 if A < 1.5 else 0.62), H * 0.74) if A > 0.8 else (W * 0.84, H * 0.6)
        x, y = (W - w) / 2, (H - h) * 0.45
        if lay == "trail":                                                    # it hung while it was dragged here
            w, h = w * 0.8, h * 0.8
            n, k, ph = 34, rng.uniform(0.6, 1.3), rng.uniform(0, math.tau)
            x1, y1 = rng.choice([(W * 0.04, None), (W - w - W * 0.04, None)])[0], H * rng.uniform(0.12, 0.2)
            x0 = W - w - x1
            m0, t0 = o.m, o.t
            o.m, o.t = m0 * 0.92, t0 * 0.92
            for i in range(n):
                f = i / n
                o.win(x0 + (x1 - x0) * f, y1 + (H - h - y1 * 1.3) * (0.5 + 0.5 * math.sin(k * math.tau * f + ph)) * (1 - f) , w, h, "")
            o.m, o.t = m0, t0
            x, y = x1, y1
        window(x, y, w, h, 0)
    say = rng.choice([("MESSAGE", "Two programs are mixing.", "info", ["LET THEM", "OK"]), ("WARNING", "These do not go together.", "warn", ["YES THEY DO"]), ("SYSTEM", "Now blending.", "info", ["OK", "MORE"]), ("ERROR", "Too much style.", "stop", ["KEEP IT", "OK"])])
    sw = m * 0.36
    sx, sy = min(W - sw - m * 0.03, x + w - sw * 0.7), min(H - sw * 0.46 - m * 0.03, y + h - sw * 0.2)
    pointer(o, *put(o, "say", sx, sy, sw, sw * 0.46, rng.getstate(), say))
    for bx, by, bw, bh, label, cap, _mk in o.keys:                            # the buttons of the message
        L = o.L
        o.L = "Buttons"
        o.bevel(bx, by, bw, bh)
        o.text(label, bx + bw / 2, by + bh / 2, cap or bh * 0.4, bw * 0.86, o.ink, True)
        o.L = L
    return o.doc, "In Retro Computer Windows", ["retro computer", "window", "pop up", "90s", "y2k", "desktop"]


def w_sticker(p, rng, W, H):
    import cv2
    import numpy as np
    m = min(W, H)
    k = 0.86
    d = p.main(W * k, H * k)
    big = d.width * d.height
    shapes = [s for s in flat(d) if not (s.fill and len(s.path.cmds) <= 6 and (lambda b: (b[2] - b[0]) * (b[3] - b[1]) > 0.93 * big)(s.path.bbox()))]
    if not shapes:
        return None
    side = 900
    A = []
    for bg in ("#FF00FF", "#00FF00"):                                         # what covers both pages is part of the design
        t = Doc(d.width, d.height, bg)
        t.layers = [("a", shapes)]
        A.append(_pic(t, side))
    M = (np.abs(A[0] - A[1]).max(2) < 90).astype(np.uint8)
    cover = M.mean()
    rim = (M[0].mean() + M[-1].mean() + M[:, 0].mean() + M[:, -1].mean()) / 4
    if not 0.05 < cover < 0.72 or rim > 0.12:                                 # nothing to cut out, or a full page
        return None
    pad = 70
    M = np.pad(M, pad)
    r = 11
    ker = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * q + 1, 2 * q + 1))
    M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, ker(16))
    M = cv2.dilate(M, ker(r))
    M = (cv2.GaussianBlur(M.astype(np.float32), (0, 0), 5) > 0.5).astype(np.uint8)
    C, _h = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    C = [c[:, 0, :] for c in C if cv2.contourArea(c) > 500]
    if not C or len(C) > 24:
        return None
    back = p.side(W, H)
    doc = Doc(W, H, back.background or "#FFFFFF")
    paste(doc, "Behind", flat(back), 0, 0, ("rect", 0, 0, W, H))
    s = d.width / (A[0].shape[1])
    x0, y0 = min(c[:, 0].min() for c in C), min(c[:, 1].min() for c in C)
    x1, y1 = max(c[:, 0].max() for c in C), max(c[:, 1].max() for c in C)
    z = min(W * 0.92 / ((x1 - x0) * s), H * 0.9 / ((y1 - y0) * s), 1.5)       # as large as the page allows
    ox, oy = W / 2 - z * s * ((x0 + x1) / 2 - pad), H / 2 - z * s * ((y0 + y1) / 2 - pad)
    rim_ = Path()
    for c in C:
        n = max(12, len(c) // 9)
        P = [(ox + (float(c[int(i * len(c) / n)][0]) - pad) * s * z, oy + (float(c[int(i * len(c) / n)][1]) - pad) * s * z) for i in range(n)]
        rim_.extend(smooth_closed(P))
    pg = _colours(back, 4)
    doc.add("Sticker", Shape(rim_.translate(m * 0.013, m * 0.016), fill=mix(pg[0], "#000000", 0.45)))
    doc.add("Sticker", Shape(rim_, fill="#FFFFFF"))
    move = lambda x, y: (ox + x * z, oy + y * z)
    L = doc.layer("Design")
    for q in shapes:
        L.append(Shape(q.path.map(move), q.fill, q.stroke, q.width * z, q.cap, q.join, q.evenodd))
    return doc, "Sticker", ["sticker", "cut out", "collage", "pop art"]


def w_shape(p, rng, W, H):
    m, A = min(W, H), W / H
    back = p.side(W, H)
    doc = Doc(W, H, back.background or "#FFFFFF")
    paste(doc, "Behind", flat(back), 0, 0, ("rect", 0, 0, W, H))
    cols = _colours(back)
    edge = rng.choice(["#FFFFFF", "#FFFFFF", mix(cols[0], "#000000", 0.5)])
    kind = rng.choice(["circle", "circle", "arch", "flower", "blob", "blob", "arch"] + (["pill"] if p.other in BACK and rng.random() < 0.4 else []) + (["heart"] * 3 if "Valentine" in p.cat + p.other else []))
    n = rng.choice([1, 1, 2, 3]) if A > 1.25 else rng.choice([1, 1, 2]) if A < 0.8 else 1
    if kind == "pill":
        n = 3 if A > 1.25 else 2 if A > 0.8 else 1
    along = A > 1
    step = (W if along else H) / n
    s = min(step * (0.94 if kind != "pill" else 1.35), (H if along else W) * 0.88)
    for i in range(n):
        cx, cy = (step * (i + 0.5), H / 2) if along else (W / 2, step * (i + 0.5))
        x, y = cx - s / 2, cy - s / 2
        P = _tile(_shape(kind, rng), x, y, s)
        e = m * 0.014
        grow = [[(cx + (a - cx) * (1 + 2 * e / s), cy + (b - cy) * (1 + 2 * e / s)) for a, b in r] for r in P]
        ring = Path()
        for r in grow:
            ring.M(*r[0])
            for q in r[1:]:
                ring.L(*q)
            ring.Z()
        doc.add("Frames", Shape(ring.translate(m * 0.014, m * 0.018), fill=mix(cols[0], "#000000", 0.45)))
        doc.add("Frames", Shape(ring, fill=edge))
        xs, ys = [q[0] for r in P for q in r], [q[1] for r in P for q in r]
        bx, by, bw, bh = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
        paste(doc, f"Picture {i + 1}", flat(p.main(bw, bh, i)), bx, by, P)
    if p.rp.blend_way == "auto" and re.search(r"\b(set|sheet|alphabet|letters|icons|avatars|screens|collection|marks|badges)\b", str(p.info["subject"]), re.I):
        return None                                                           # a sheet of things would be cut through
    name = {"circle": "Circle", "arch": "Arch", "flower": "Flower Shape", "blob": "Organic Shape", "pill": "Rounded", "heart": "Heart"}[kind]
    return doc, f"In {name} Frame" + ("s" if n > 1 else ""), ["frame", kind, "collage", "layered"]


def w_patch(p, rng, W, H):
    m = min(W, H)
    nx = rng.choice([3, 4]) if W > H * 1.2 else 2 if W < H * 0.8 else 3
    ny = max(2, round(nx * H / W))
    g = m * rng.choice([0.0, 0.0, 0.018])
    tw, th = (W - g * (nx + 1)) / nx, (H - g * (ny + 1)) / ny
    page = rng.choice(["#FFFFFF", "#141316", "#F1EADB"])
    doc = Doc(W, H, page)
    a = b = 0
    for j in range(ny):
        for i in range(nx):
            x, y = g + i * (tw + g), g + j * (th + g)
            if (i + j) % 2 == 0:
                d, a = p.main(tw, th, a), a + 1
            else:
                d, b = p.side(tw, th, b), b + 1
            paste(doc, f"Square {j * nx + i + 1}", flat(d), x, y, ("rect", x, y, tw, th))
    return doc, "Patchwork", ["patchwork", "grid", "mosaic", "tiles", "collage", "quilt"]


def w_poster(p, rng, W, H):
    from . import geoart51 as g
    m, A = min(W, H), W / H
    side_ = p.side(W * 0.4, H * 0.4)
    cols = _colours(side_)
    paper, ink = rng.choice([("#F1EADB", "#141316"), ("#FFFFFF", "#141316"), ("#141316", "#F1EADB"), (_loud(cols, "#141316"), "#141316")])
    if luminance(paper) < 0.12 and ink == "#141316":
        ink = "#F1EADB"
    hot = _loud(cols, paper)
    pg = g.Page(W, H, paper, ink)
    doc = pg.doc
    M, gap = m * 0.035, m * 0.018
    word = rng.choice({"Isometric": ["CITY", "BLOCKS", "BUILD"], "Valentine's Day": ["LOVE", "AMOUR", "CRUSH"], "Music": ["LOUD", "SOUND", "BASS"], "Christmas": ["WINTER", "JOLLY", "SNOW"], "Food & drink": ["TASTY", "FRESH", "EAT"], "Video games": ["PLAY", "LEVEL UP"],
                       "Botanical": ["GROW", "BLOOM", "WILD"], "Kids": ["PLAY", "FUN"], "Travel & summer": ["SUMMER", "AWAY"], "Sports & fitness": ["MOVE", "GAME ON"], "Holiday scenes": ["PARTY", "JOY"], "Character styles": ["HELLO", "MOOD"], "Tech & digital": ["DATA", "ONLINE", "SYSTEM"],
                       "Retro 3D & dither": ["ODDITY", "STRANGE", "SURREAL", "WILD"]}.get(p.cat, ["REMIX", "FUSION", "MIXED", "STRANGE", "TOGETHER", "BOLD"]))
    panels = []
    if A > 1.15:
        th = H * rng.choice([0.2, 0.26])
        top = rng.random() < 0.5
        ty = M if top else H - M - th
        y0 = M + (th + gap if top else 0)
        h = H - 2 * M - th - gap
        bw = (W - 2 * M - gap) * rng.choice([0.62, 0.68])
        left = rng.random() < 0.5
        bx = M if left else W - M - bw
        sx, sw = (M + bw + gap, W - 2 * M - bw - gap) if left else (M, W - 2 * M - bw - gap)
        panels = [("main", bx, y0, bw, h), ("side", sx, y0, sw, h * 0.58), ("block", sx, y0 + h * 0.58 + gap, sw, h * 0.42 - gap)]
        pg.put(pg.word(word, M, ty, W - M, ty + th))
    else:
        th = H * rng.choice([0.13, 0.17])
        pg.put(pg.word(word, M, M, W - M, M + th))
        y0 = M + th + gap
        h = H - M - y0
        bh = h * 0.68
        w2 = (W - 2 * M - gap) * 0.6
        panels = [("main", M, y0, W - 2 * M, bh), ("side", M, y0 + bh + gap, w2, h - bh - gap), ("block", M + w2 + gap, y0 + bh + gap, W - 2 * M - w2 - gap, h - bh - gap)]
    for what, x, y, w, h in panels:
        if what == "block":                                                   # a plain block of colour with one large sign
            doc.add("Blocks", Shape(rect(x, y, w, h), fill=hot))
            s = min(w, h) * 0.74
            k = rng.choice(["circle", "flower", "blob"])
            q = Path()
            for r in _tile(_shape(k, rng), x + w / 2 - s / 2, y + h / 2 - s / 2, s):
                q.M(*r[0])
                for a in r[1:]:
                    q.L(*a)
                q.Z()
            doc.add("Blocks", Shape(q, fill="#141316" if luminance(hot) > 0.2 else "#F1EADB"))
            continue
        paste(doc, what.title(), flat(p.main(w, h) if what == "main" else p.side(w, h)), x, y, ("rect", x, y, w, h))
    return doc, "Brutalist Poster", ["brutalist", "poster", "typography", "bold", "graphic design", word.lower()]


def w_dither(p, rng, W, H):
    import cv2
    import numpy as np

    from .retro_os2 import B8, blit
    m = min(W, H)
    d = p.main(W, H)
    cols = _colours(p.side(W * 0.5, H * 0.5), 5)
    if luminance(cols[0]) > 0.05:                                             # a real dark and a real light end, or nothing can be made out
        cols[0] = mix(cols[0], "#0A0618", 0.72)
    if luminance(cols[-1]) < 0.7:
        cols = cols[-4:] + [mix(cols[-1], "#FFF8E8", 0.82)]
    n = rng.choice([190, 230])
    px = m / n
    gw, gh = math.ceil(W / px), math.ceil(H / px)
    a = _pic(d, 900)
    a = cv2.resize(a, (gw, gh), interpolation=cv2.INTER_AREA)
    L = a @ np.array([0.299, 0.587, 0.114], np.float32) / 255
    lo, hi = np.percentile(L, 1.5), np.percentile(L, 98.5)
    L = np.clip((L - lo) / max(0.08, hi - lo), 0, 1)
    b = cv2.GaussianBlur(L, (0, 0), 1.6)
    L = np.clip(L + 0.7 * (L - b), 0, 1)                                      # edges stay readable
    jj, ii = np.mgrid[0:gh, 0:gw]
    k = len(cols) - 1
    I = np.clip(np.floor(L * k + B8[jj % 8, ii % 8] * 0.998), 0, k).astype(int)
    doc = Doc(W, H, cols[-1])
    doc.layer("Pixels")
    blit(doc, "Pixels", I, 0, 0, px, cols)
    from .retro3d import seal
    seal(doc, W, H)
    return doc, "Dithered Pixel Art", ["dither", "pixel art", "bitmap", "retro", "8 bit", "lo fi"]


_WAY = {}           # which way a design was combined, for its video
DO = {"window": w_window, "sticker": w_sticker, "shape": w_shape, "patch": w_patch, "poster": w_poster, "dither": w_dither}


def make(mod, style, seed, W, H, mood, season, rp):
    """The combined design: (doc, info, meta) like batch.make_one."""
    from . import batch, metadata
    cat = next((c for c, (_k, m) in batch.CATEGORIES.items() if m is mod and style in m.GENERATORS), "")
    names = [c for c in rp.blend.split(";") if c in batch.CATEGORIES and eligible(c)]
    names = [c for c in names if c != cat] or names
    if not names or not eligible(cat) or style in SKIP:
        return None
    p = Pair(mod, cat, style, seed, mood, season, rp, _choose(names, seed, "genre"))
    rng = random.Random(seed ^ 0xB1E4D)
    from . import anim
    if anim.t() is not None:                                                  # a video keeps to what the still picture is
        key = (cat, style, seed, W, H, mood, season, repr(rp))
        if key not in _WAY:
            with anim.still():
                got = make(mod, style, seed, W, H, mood, season, rp)
            _WAY[key] = got[1]["blend"].split("|")[2]
        order = [_WAY[key]]
        if order[0] == "sticker":                                             # what is cut out stands still, the page behind it moves
            whole = p.main

            def main(w, h, k=0):
                with anim.still():
                    return whole(w, h, k)
            p.main = main
    elif rp.blend_way in DO:
        order = [rp.blend_way]
    else:
        order = ways(cat, p.other)
        rng.shuffle(order)
        order = list(dict.fromkeys(order))
    if not mod_ok(cat, style):
        order = [w for w in order if w != "window"] or ["poster"]
    res = None
    for w in order + ["poster"]:
        res = DO[w](p, rng, W, H)
        if res:
            break
    doc, how, tags = res
    a, b = p.info, getattr(p, "info2", {})
    s1, s2 = str(a["subject"]).strip(), SHORT.get(p.other, p.other)
    s1 = s1.replace(" Background", "").replace(" Pattern", "") if len(s1) < 60 else SHORT.get(cat, cat)
    title = {"In Retro Computer Windows": f"{s1} In Retro Computer Windows Over A {s2} Background, Mixed Style Collage, Y2K Desktop Art", "Sticker": f"{s1} Sticker On A {s2} Background, Cut Out Collage With White Border, Bold Mixed Style Art",
             "Patchwork": f"{s1} And {s2} Patchwork, Grid Collage Of Two Art Styles, Colorful Mosaic Design", "Brutalist Poster": f"{s1} Brutalist Poster With {s2} Panel And Heavy Type, Bold Modern Graphic Design Layout",
             "Dithered Pixel Art": f"{s1} As Dithered Pixel Art, Limited Color Bitmap Shading, Retro Lo Fi Poster"}.get(how, f"{s1} {how} Over A {s2} Background, Layered Collage Of Two Art Styles, Modern Design")
    title = re.sub(r"\bA (?=[AEIOU])", "An ", title)
    cols = _colours(doc, 4)
    base = list(a.get("tags", []))
    info = {"kind": "background", "style": style, "subject": f"{s1} {how}", "motifs": list(a.get("motifs", []))[:5], "tags": list(dict.fromkeys(tags + base[:14] + [s2.lower(), "mixed media", "collage"] + list(b.get("tags", []))[:8])),
            "colors": [c for c in cols][:3], "bg": doc.background or "#FFFFFF", "size_class": "large_digital", "tech": False, "adobe_category": a.get("adobe_category", 8), "ss_categories": a.get("ss_categories", ["Abstract", "Backgrounds/Textures"]),
            "noun": "", "must": list(a.get("must") or [])[:2], "themed": True, "own_page": True, "season": a.get("season"), "palette": a.get("palette", ""),
            "title_parts": (title, [f"{s1} {how}", f"{s1} And {s2} Collage", f"{SHORT.get(cat, cat)} And {s2} Art"], f"{s1} combined with a {s2.lower()} design: {how.lower()}."), "blend": f"{p.other}|{p.style2}|{w}"}
    if rp.outline:
        from .outline import outline_doc
        outline_doc(doc)
    if rp.trim:
        from .trim import trim_doc
        trim_doc(doc)
    doc.guard_all()
    return doc, info, metadata.build(info, rng)


def mod_ok(cat, style):
    """Designs that are windows already don't go into windows."""
    return not style.startswith("os_")
