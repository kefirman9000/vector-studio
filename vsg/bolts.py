"""Lightning on a logo: bolts that strike its letters, arcs that crawl along them, bolts that shoot out of it.

It looks at the finished picture to see where the letters are, so it goes on every logo, also on one that turns in a video. A picture gets shapes; the
frames of a video get light. Big strikes come at least a second apart, and only their surroundings light up: a page that flashes quickly is
dangerous for some people, and video sites turn it down."""
import math
import random

import numpy as np
from PIL import Image

from . import anim, press

TAU = math.tau
KINDS = {"none": "None", "auto": "Random", "storm": "A whole storm", "strike": "Bolts that strike it", "arcs": "Arcs along the letters", "burst": "Bolts that shoot out of it"}
COLORS = {"auto": "Random", "ice": "Ice blue", "purple": "Purple", "white": "White", "green": "Green", "orange": "Orange", "pink": "Pink", "red": "Red"}
MANY = {"auto": "Random", "few": "A little", "some": "Some", "many": "A lot"}
#        the light far out, the light near by, the bolt itself; on a light page: the bolt, the light
LIGHT = {"ice": ("#1470E8", "#58C8FF", "#EAF9FF"), "purple": ("#6A1FE0", "#B070FF", "#F6ECFF"), "white": ("#7C8CB0", "#DCE6FF", "#FFFFFF"), "green": ("#12A040", "#6CFF6A", "#F2FFE4"), "orange": ("#E85A08", "#FFB040", "#FFF6DC"),
         "pink": ("#D81B8C", "#FF7AC8", "#FFEDF8"), "red": ("#C80A18", "#FF5A48", "#FFE9E0")}
ON = ("metal", "graffiti")


def asked(p, module):
    """What was asked for with these settings ("storm~ice~some"), or None."""
    get = (lambda k, z: p.get(k, z)) if isinstance(p, dict) else (lambda k, z: getattr(p, k, z))
    top = get("bolt_top", "none") if p is not None else "none"
    if top in (None, "none") or top not in KINDS or str(module).rsplit(".", 1)[-1] not in ON:
        return None
    return f"{top}~{get('bolt_color', 'auto')}~{get('bolt_many', 'auto')}"


def split(p, module, more=None):
    """(the settings without it, what a video lays on its frames: this, and what else there was)."""
    spec = asked(p, module)
    if not spec:
        return p, more
    return press._with(p, {"bolt_top": "none"}), "bolt:" + spec + (f"+{more}" if more else "")


def _chosen(spec, seed):
    kind, col, many = spec.split("~")
    g = random.Random(f"bolt{seed}")
    a, b, c = g.choice(["storm", "storm", "strike", "arcs", "burst"]), g.choice(["ice", "ice", "ice", "purple", "purple", *LIGHT]), g.choice(["few", "some", "some", "many"])
    return a if kind == "auto" else kind, b if col not in LIGHT else col, c if many == "auto" else many


class Logo:
    """Where the letters are in a picture. Places are in heights of the picture."""

    def __init__(s, a):
        h, w = a.shape[:2]
        s.w, rows = w / h, 220
        q = np.asarray(Image.fromarray(np.ascontiguousarray(a)).resize((max(8, round(rows * w / h)), rows), Image.BOX, reducing_gap=2.0)).astype(np.int16)
        rim = np.concatenate([q[:6].reshape(-1, 3), q[-6:].reshape(-1, 3), q[:, :6].reshape(-1, 3), q[:, -6:].reshape(-1, 3)])
        s.page = np.median(rim, 0)
        s.calm = float(np.abs(rim - s.page).max(1).mean()) < 22               # one colour behind it, not a scene
        M = (np.abs(q - s.page).max(2) > 70)
        B = np.pad(M[1:, 1:] & M[:-1, 1:] & M[1:, :-1] & M[:-1, :-1], 1)       # specks are not letters
        M = (B[1:, 1:] | B[:-1, 1:] | B[1:, :-1] | B[:-1, :-1]).astype(np.uint8)
        part = M.mean()
        if not s.calm or part < 0.006 or part > 0.7:                          # no telling: about where a logo stands
            y, x = np.mgrid[0:rows, 0:M.shape[1]]
            M = ((np.abs(x / rows - s.w / 2) < 0.36 * s.w) & (np.abs(y / rows - 0.5) < 0.17)).astype(np.uint8)
        s.M, s.k = M, 1 / rows
        N = np.pad(M, 1, mode="edge")
        edge = M & ~(N[1:-1, 2:] & N[1:-1, :-2] & N[2:, 1:-1] & N[:-2, 1:-1])
        y, x = np.nonzero(edge)
        s.P = np.stack([x + 0.5, y + 0.5], 1) * s.k
        x0, x1, y0, y1 = (*np.percentile(s.P[:, 0], (2, 98)), *np.percentile(s.P[:, 1], (3, 97)))
        s.box = x0, y0, x1, y1
        s.light = float(s.page @ (0.299, 0.587, 0.114)) > 150

    def near(s, u, v):
        """The place on an edge of the letters that is nearest to (u, v), 0..1 of the box round them: it stays there while the logo moves."""
        x0, y0, x1, y1 = s.box
        p = x0 + u * (x1 - x0), y0 + v * (y1 - y0)
        return tuple(s.P[np.argmin(((s.P - p) ** 2).sum(1))])

    def top(s, u, low=False):
        """The highest (lowest) place of the letters at u of their width."""
        x = s.box[0] + u * (s.box[2] - s.box[0])
        Q = s.P[np.abs(s.P[:, 0] - x) < 0.02]
        Q = Q if len(Q) else s.P
        return tuple(Q[(np.argmax if low else np.argmin)(Q[:, 1])])


def _line(g, a, b, rough=0.2, least=0.012, bow=(0.0, 0.0)):
    """A jagged way from a to b. bow: which way its middle bends."""
    P, first, amp = [a, b], True, rough
    while True:
        out, d = [P[0]], 0.0
        for p, q in zip(P, P[1:]):
            n = math.dist(p, q)
            d = max(d, n)
            o = g.gauss(0, 1) * amp * n * 0.55
            mx, my = (p[0] + q[0]) / 2 - (q[1] - p[1]) / max(n, 1e-6) * o, (p[1] + q[1]) / 2 + (q[0] - p[0]) / max(n, 1e-6) * o
            out += [(mx + bow[0] * first, my + bow[1] * first), q]
        P, first, amp = out, False, amp * 0.97
        if d / 2 < least or len(P) > 200:
            return P


def _bolt(g, a, b, wide, twigs=4, rough=0.42, least=0.014):
    """A bolt with branches: [(points, width at its start, at its end)]."""
    P = _line(g, a, b, rough, least)
    out, long = [(P, wide, wide * 0.55)], math.dist(a, b)
    way = math.atan2(b[1] - a[1], b[0] - a[0])
    for _ in range(twigs):
        i = g.randrange(max(1, len(P) // 8), max(2, len(P) * 4 // 5))
        n, t = long * g.uniform(0.12, 0.34), way + g.choice([-1, 1]) * g.uniform(0.35, 0.95)
        e = P[i][0] + n * math.cos(t), P[i][1] + n * math.sin(t)
        Q = _line(g, P[i], e, rough, least)
        out.append((Q, wide * 0.5, wide * 0.10))
        if g.random() < 0.5 and len(Q) > 6:
            j = len(Q) // 2
            t += g.choice([-1, 1]) * g.uniform(0.3, 0.8)
            out.append((_line(g, Q[j], (Q[j][0] + n * 0.45 * math.cos(t), Q[j][1] + n * 0.45 * math.sin(t)), rough, least), wide * 0.3, wide * 0.08))
    return out


def _sparks(g, p, wide, n=5):
    return [(_line(g, p, (p[0] + d * math.cos(t), p[1] + d * math.sin(t)), 0.4, 0.008), wide * 0.45, wide * 0.08) for t, d in ((g.uniform(0, TAU), g.uniform(0.03, 0.08)) for _ in range(n))]


def _slots(kind, many, still):
    """[(what, how many side by side, seconds of a round, seconds it is there)]"""
    k = {"few": 0, "some": 1, "many": 2}[many]
    strike, arcs, burst = ("strike", (1, 1, 2)[k] if not still else (1, 2, 3)[k], 1.9 - 0.3 * k, 0.42), ("arc", (3, 6, 11)[k], 0.62, 0.44), ("burst", (2, 4, 7)[k], 0.9, 0.36)
    return {"storm": [strike, (*arcs[:1], ((2, 4, 8) if not still else (1, 2, 4))[k], *arcs[2:])], "strike": [strike, ("arc", (0, 1, 2)[k], 0.8, 0.4)], "arcs": [arcs], "burst": [burst, ("arc", (1, 2, 4)[k], 0.7, 0.4)]}[kind]


def bolts(L, spec, seed, t, secs):
    """All that is there at a moment (t: 0..1 of the loop, None for a picture): [(points, width at the start, at the end, how bright)]."""
    kind, _col, many = _chosen(spec, seed)
    out = []
    for what, n, every, lasts in _slots(kind, many, t is None):
        for i in range(n):
            if t is None:
                turn, f, step = 0, 0.0, 0
            else:
                rounds = max(1, round(secs / every))
                u = t * rounds + (i / n if what != "strike" else i * 0.5)
                turn, into = int(u) % rounds, (u % 1.0) * secs / rounds
                if into >= lasts:
                    continue
                f, step = into / lasts, int(into * 16)                        # a new way 16 times a second
            g0 = random.Random(f"{seed}{what}{i}{turn}")                      # where it goes, for as long as it lasts
            if t is not None and what != "strike" and g0.random() < 0.22:
                continue
            g = random.Random(f"{seed}{what}{i}{turn}{step}")
            if what == "strike":                                              # it comes, dies down, comes again, fades
                bright = 1.0 if t is None else float(np.interp(f, (0, 0.12, 0.34, 0.42, 0.62, 1.0), (1.0, 0.85, 0.28, 0.8, 0.45, 0.0)))
                g = random.Random(f"{seed}{what}{i}{turn}{0 if f < 0.38 else 1}")
                u = (i + g0.uniform(0.15, 0.85)) / n if t is None else g0.uniform(0.06, 0.94)
                b = L.top(u)
                a = (b[0] + g0.uniform(-0.45, 0.45), -0.03)
                out += [(*q, bright) for q in _bolt(g, a, b, 0.0095, g0.choice([4, 5, 6, 7])) + _sparks(g, b, 0.0085, 6)]
                for _ in range(1 if t is None else 2):                        # it runs on along the letters
                    c = L.near(min(1, max(0, u + g0.uniform(-0.2, 0.2))), g0.uniform(0, 0.6))
                    out.append((_line(g, b, c, 0.45), 0.0055, 0.002, bright * 0.9))
            elif what == "arc":
                bright = 1.0 if t is None else min(1.0, 4 * f, 2.2 * (1 - f)) * (0.75 + 0.25 * g.random())
                u, v = g0.random(), g0.choice([g0.uniform(0, 0.25), g0.uniform(0.75, 1), g0.random()])
                a, b = L.near(u, v), L.near(min(1, max(0, u + g0.choice([-1, 1]) * g0.uniform(0.07, 0.24))), min(1, max(0, v + g0.uniform(-0.3, 0.3))))
                if math.dist(a, b) < 0.02:
                    continue
                up = (-1 if v < 0.5 else 1) * g0.uniform(0.0, 0.07)
                out.append((_line(g, a, b, 0.42, 0.010, (0, up)), 0.0050, 0.0036, bright))
                out += [(*q, bright) for p in (a, b) for q in _sparks(g, p, 0.0045, 2)]
                if g0.random() < 0.5:
                    out.append((_line(g, a, b, 0.6, 0.010, (0, up * 1.6)), 0.0026, 0.0018, bright * 0.8))
            else:
                bright = 1.0 if t is None else min(1.0, 6 * f, 1.8 * (1 - f)) * (0.75 + 0.25 * g.random())
                low = g0.random() < 0.5
                a = L.top(g0.uniform(0.02, 0.98), low)
                x = (a[0] - L.w / 2) / (L.w / 2)
                th = math.atan2(0.9 if low else -0.9, 1.5 * x + g0.uniform(-0.3, 0.3))
                d = g0.uniform(0.18, 0.40)
                out += [(*q, bright) for q in _bolt(g, a, (a[0] + d * math.cos(th), a[1] + d * math.sin(th)), 0.0070, g0.choice([2, 3, 4])) + _sparks(g, a, 0.006, 3)]
    return out


def _rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def over_frame(a, spec, seed, t, secs):
    """Lightning on a frame (h x w x 3) of a video, as light."""
    import cv2 as cv
    h, w = a.shape[:2]
    L = Logo(a)
    B = bolts(L, spec, seed, t, secs)
    if not B:
        return a
    far, near, hot = (_rgb(c) for c in LIGHT[_chosen(spec, seed)[1]])

    def draw(k, more=1.0, add=0.0):
        """The bolts k times as large as the page is high: how bright, 0..1."""
        M = np.zeros((math.ceil(k), math.ceil(k * w / h)), np.uint8)
        for P, w0, w1, bright in sorted(B, key=lambda q: q[3]):
            Q, m = np.round(np.array(P) * k * 16).astype(np.int32), max(1, len(P) // 5)
            for i in range(0, len(Q) - 1, m):                                 # thinner towards its end
                wide = (w0 + (w1 - w0) * i / len(Q)) * k * more + add
                cv.polylines(M, [Q[i:i + m + 1]], False, int(255 * bright * min(1.0, wide)), max(1, round(wide)), cv.LINE_AA, 4)
        return M
    fit = lambda A: cv.resize(A, (w, h), interpolation=cv.INTER_LINEAR)
    s = 270                                                                   # light is soft: a small picture will do
    G = draw(s, 1.3, 0.6).astype(np.float32) / 255
    wide_ = np.minimum(1.0, 2.6 * cv.GaussianBlur(G, (0, 0), 0.055 * s))
    close = np.minimum(1.0, 1.9 * cv.GaussianBlur(G, (0, 0), 0.012 * s))
    core, rim = draw(h).astype(np.float32) / 255, draw(h, 2.0, 0.8).astype(np.float32) / 255
    out = a.astype(np.float32)
    if L.light:                                                               # light can't be seen on a white page: colour can
        for m, c, k in ((fit(wide_), near, 0.40), (fit(close), far, 0.75), (rim, far, 1.0), (core, hot, 1.0)):
            out += (c - out) * (m * k)[..., None]
    else:
        for m, c, k in ((fit(wide_), far, 0.62), (fit(close), near, 0.80)):
            out = 255 - (255 - out) * (1 - (m * k)[..., None] * c / 255)
        for m, c, k in ((rim, near, 0.9), (core, hot, 1.0)):
            out += (c - out) * (m * k)[..., None]
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def dress(doc, info, spec, seed):
    """Lightning on a finished picture, in shapes."""
    import pyclipper as pc

    from .core import Shape, mix
    from .export import render
    from .overprint import SC, _clip, _to_path
    from .geoart import AND, SUB
    from .geoart68 import _page
    if info is not None:
        tags = list(info.get("tags", []))
        info["tags"] = tags[:4] + [q for q in ("lightning", "electricity", "electric", "thunder", "storm") if q not in tags] + tags[4:]
    look = getattr(doc, "paint", None)
    if look is not None:                                                      # a quick look at a design that is painted
        doc.paint = lambda w, h: Image.fromarray(over_frame(np.asarray(look(w, h).convert("RGB")), spec, seed, None, 10.0))
        return doc
    W, H = doc.width, doc.height
    side = round(max(W, H) / min(W, H) * 900)
    L = Logo(np.asarray(render(doc, side).convert("RGB")))
    B = bolts(L, spec, seed, None, 10.0)
    if not B:
        return doc
    far, near, hot = LIGHT[_chosen(spec, seed)[1]]
    page = _page(W, H)

    def body(more, add):
        """The bolts as one outline, wider by so much."""
        o = pc.PyclipperOffset(3.0, 0.25 * SC)
        R = []
        for P, w0, w1, _b in B:
            m = max(1, len(P) // 5)
            for i in range(0, len(P) - 1, m):
                o.Clear()
                o.AddPath([(int(x * H * SC), int(y * H * SC)) for x, y in P[i:i + m + 1]], pc.JT_MITER if add < 0.004 else pc.JT_ROUND, pc.ET_OPENROUND if add >= 0.004 or i else pc.ET_OPENSQUARE)
                R += o.Execute(((w0 + (w1 - w0) * i / len(P)) * more + add) * H * SC / 2)
        return _clip(R, page, AND)
    put = lambda name, G, col: G and doc.add(name, Shape(_to_path(G), fill=col, evenodd=True))
    if L.calm:                                                                # steps of light on the page, behind the letters
        from .geoart63 import _loops
        base = "#%02X%02X%02X" % tuple(int(v) for v in L.page)
        k = L.k * H * SC
        letters = pc.SimplifyPolygons([[(int((x + 0.5) * k), int((y + 0.5) * k)) for x, y in r] for r in _loops(np.pad(L.M, 0).astype(np.float32), 0.5)], pc.PFT_EVENODD)
        for add, much in ((0.075, 0.10), (0.050, 0.20), (0.030, 0.34), (0.016, 0.52)):
            put("Lightning glow", _clip(body(1.0, add), letters, SUB), mix(base, far if not L.light else near, much))
    put("Lightning", body(1.6, 0.0040), far)
    if not L.light:
        put("Lightning", body(1.3, 0.0016), near)
    put("Lightning", body(0.8, 0.0), hot)
    return doc
