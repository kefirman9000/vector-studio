"""Flags in the wind as an offset press would print them (own designs). Each ink has a cloth of its own, a little later in the wind than
the one before, so the colours part along the folds and come together again. The screens are dots, or lines that ride on the cloth.
For videos every picture is painted straight from the inks (doc.paint)."""
import contextvars
import math

import numpy as np
import pyclipper as pc
from PIL import Image

from . import anim, flagcam, flags
from .core import Doc, Shape, polygon
from .flagart import CMYK, HOLY, _colours_first, _kind, _tags
from .flags import _info, _name, _pick_fx, flag_shapes, ratio
from .geoart import AND
from .geoart69 import _areas
from .overprint import SC, _blend, _clip, _polys, _to_path

TAU = math.tau
_SCREEN = {}
_FLAG = {}                                                                    # code -> the four inks of the flat flag
SKIES = {"sunset": [(0.58, -0.35), (0.02, 0.62), (-0.25, 0.80), (0.0, 0.0)], "day": [(0.82, 0.20), (0.16, -0.05), (0.0, 0.0), (0.0, 0.0)],
         "dusk": [(1.05, 0.05), (0.62, 0.72), (-0.6, 0.35), (0.18, -0.1)], "candy": [(-0.2, 0.62), (0.66, -0.15), (0.12, 0.0), (0.0, 0.0)]}


def split(img):
    """A picture as ink on paper: C, M, Y, K, each 0..1."""
    c = 1 - np.asarray(img.convert("RGB"), np.float32) / 255 * 0.96
    most, least = c.max(-1), c.min(-1)
    vivid = (most - least) / np.maximum(most, 0.05)
    k = np.clip((least - 0.30) / 0.70, 0, 1) * (1 - 0.45 * vivid)
    c = np.where(c <= least[..., None] + 1e-6, c * (1 - 0.8 * vivid)[..., None], c)            # the grey in a colour goes: it stays clean
    return np.concatenate([np.clip((c - k[..., None]) / np.maximum(1 - k, 0.05)[..., None], 0, 1), k[..., None]], -1).astype(np.float32)


def _inks(code):
    """The flat flag as ink on paper: C, M, Y, K, each 0..1, with a pixel of its edge round it."""
    if code not in _FLAG:
        from .export import render
        w = 1800
        r = ratio(code)
        S = flag_shapes(code, 0, 0, w)
        doc = Doc(w, round(w * r), _colours_first(S))
        for s in S:
            doc.add("Flag", s)
        got = split(render(doc, max(w, round(w * r))))
        _FLAG.clear()
        _FLAG[code] = got
    return _FLAG[code]


def _look(T, a, b):
    """T read at a (across) and b (down), both 0..1, between its pixels."""
    h, w = T.shape
    cv = anim.opencv()
    if cv is not None:                                                        # the same, many times faster
        return cv.remap(T, (np.clip(a, 0, 1) * (w - 1.001)).astype(np.float32), (np.clip(b, 0, 1) * (h - 1.001)).astype(np.float32), cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
    x, y = np.clip(a, 0, 1) * (w - 1.001), np.clip(b, 0, 1) * (h - 1.001)
    i, j = x.astype(np.int32), y.astype(np.int32)
    p, q = x - i, y - j
    n = j * w + i
    F = T.ravel()
    return (F[n] * (1 - p) + F[n + 1] * p) * (1 - q) + (F[n + w] * (1 - p) + F[n + w + 1] * p) * q


class Sheet:
    """flagcam.Cloth for whole grids, and the other way round: which place of the flag is seen at a place on the page."""

    def __init__(s, C):
        s.C = C
        s.R = np.array([C._spin(*e) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]).T

    def h(s, x, y, move):
        C = s.C
        q = (x - 0.5) * C.g[0] + (y - C.r / 2) * C.g[1] + C.B * np.sin(TAU * ((x - 0.5) * C.t[0] + (y - C.r / 2) * C.t[1]) / C.mu + C.psi)
        return TAU * q / C.lam + C.phi + move

    def env(s, x):
        return np.minimum(1.0, 1.5 * np.maximum(0.0, x - 0.012) ** 0.85) if s.C.pole else 1.0

    def back(s, X, Y, move, turns=16):
        """(x, y, light) of the cloth at X, Y as the camera sees them."""
        C, R = s.C, s.R
        a11, a12, a21, a22 = R[0, 0] * C.F + X * R[2, 0], R[0, 1] * C.F + X * R[2, 1], R[1, 0] * C.F + Y * R[2, 0], R[1, 1] * C.F + Y * R[2, 1]
        det = a11 * a22 - a12 * a21
        w3x, w3y = R[0, 2] * C.F + X * R[2, 2], R[1, 2] * C.F + Y * R[2, 2]
        x, y = np.full_like(X, 0.5), np.full_like(X, C.r / 2)
        w = np.zeros_like(X)
        for i in range(turns):
            p, q = X * C.F - w * w3x, Y * C.F - w * w3y
            a, b = (p * a22 - a12 * q) / det, (a11 * q - p * a21) / det
            nx = a + 0.5 - w * 0.16 * C.g[0]
            ny = b + C.r / 2 - w * 0.3 - C.droop * np.maximum(0.0, nx) ** 2
            x, y = (nx, ny) if i < 2 else (x * 0.35 + nx * 0.65, y * 0.35 + ny * 0.65)
            h = s.h(x, y, move)
            w = C.A * (np.sin(h) + C.c2 * np.sin(2 * h + C.p2) + C.c3 * np.sin(3 * h + C.p3)) * s.env(x)
        k = C.A * TAU / C.lam * (np.cos(h) + 2 * C.c2 * np.cos(2 * h + C.p2) + 3 * C.c3 * np.cos(3 * h + C.p3)) * s.env(x)
        dot = (-k * C.g[0] * C.L[0] - k * C.g[1] * C.L[1] + C.L[2]) / np.sqrt(k * k + 1)
        return x, y, (dot - C.mid) / C.dev


def _spots():
    """How high the bar has to be for the round dots to cover a given share of the page."""
    a = (np.arange(400) + 0.5) / 400 * TAU
    v = np.sort((0.5 + 0.25 * (np.cos(a)[:, None] + np.cos(a)[None])).ravel())
    return v[np.clip(((1 - np.linspace(0, 1, 257)) * len(v)).astype(int), 0, len(v) - 1)].astype(np.float32)


class Press:
    """One flag, one press: what each ink leaves on the page, as a field that is above 0 where it prints."""
    ANG = [15, 75, 0, 45]

    def __init__(o, rng, W, H, code, full, how, lag, sky, fine=False):
        v, ch, d = rng.uniform, rng.choice, math.radians
        o.W, o.H, o.m, o.r, o.how, o.sky = W, H, min(W, H), ratio(code), how, sky
        o.T = [np.ascontiguousarray(_inks(code)[..., i]) for i in range(4)]
        o.full = full
        o.C = C = flagcam.Cloth(rng, o.r, d(ch([-1, 1]) * v(6, 27)), d(ch([-1, 1]) * v(3, 17)), d(ch([-1, 1]) * v(2, 7)), v(1.9, 2.9), not full, 1.15)
        o.S = Sheet(C)
        o.lag, o.slip = lag, o.m * ((0.0016 if fine else 0.0045) if lag else 0.0)
        o.way = -TAU * (1 if C.g[0] >= 0 else -1)
        o.lpi = ch([50, 56, 64]) if how == "dots" else ch([42, 50])
        o.lpi = round(o.lpi * (1.35 if fine else 1.0))
        o.bend = v(0, TAU)
        o.sun = (v(0.60, 0.80) if not full else 0.5, v(0.30, 0.55), v(0.20, 0.30))
        o.cloud = [v(0, TAU) for _ in range(6)]
        o.at = (0.0, 0.0)
        o.k = W * 0.85
        if full:                                                              # as near as it takes for the cloth to fill the page
            X, Y = np.meshgrid(np.linspace(-0.01, 1.01, 25) * W, np.linspace(-0.01, 1.01, 15) * H)
            o.at = (-0.05, -0.03 * o.r) if flags._has_canton(code) else (0.0, 0.0)
            for _ in range(60):
                if all(x.min() > 0.004 and x.max() < 0.996 and y.min() > 0.004 * o.r and y.max() < 0.996 * o.r
                       for x, y, _l in (o.S.back(*o.cam(X, Y), TAU * i / 9) for i in range(9))):
                    break
                o.k *= 1.035
        else:                                                                 # all of it, with the pole
            P = [C.see(i / 12, o.r * j / 8) for i in range(13) for j in range(9)]
            x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
            o.k = min(W * 0.80 / (x1 - x0), H * 0.76 / (y1 - y0))
            o.at = ((x0 + x1) / 2 - 0.02 * W / o.k, (y0 + y1) / 2 + 0.02 * H / o.k)
        o.spots = _spots()

    def cam(o, X, Y):
        return (X - o.W / 2) / o.k + o.at[0], (Y - o.H / 2) / o.k + o.at[1]

    def field(o, i, w, h):
        """The ink number i on a page of w x h places. Returns (field, how much of it one place is)."""
        c, x, y, U, V = o.tone(i, w, h)
        return o.screen(i, c, x, y, U, V, w, h)

    def tone(o, i, w, h):
        """How much of the ink is wanted at every place, where on the cloth that is, and where on the page."""
        t = anim.t() or 0.0
        px = o.W / w
        gw, gh = max(24, w // 7) + 1, max(24, h // 7) + 1                     # the cloth is smooth: worked out on a coarser grid
        ox, oy = o.slip * math.cos(i * 2.1 + TAU * t), o.slip * math.sin(i * 2.1 + TAU * t)
        if i == 3:
            ox = oy = 0.0
        X, Y = np.meshgrid((np.arange(gw) / (gw - 1) * o.W - ox).astype(np.float32), (np.arange(gh) / (gh - 1) * o.H - oy).astype(np.float32))
        move = o.way * t * anim.per_loop(2.3) if anim.t() is not None else 0.0
        late = o.lag * (0.0, 1.0, 2.0, 1.0)[i] * (1 if o.way > 0 else -1)
        x, y, q = (np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), Image.BICUBIC, (0.5, 0.5, gw - 0.5, gh - 0.5))) for a in o.S.back(*o.cam(X, Y), move - late))
        y = y / o.r
        c = _look(o.T[i], x, y)
        up, down = np.clip(q, 0, 1.2), np.clip(-q, 0, 1.2)
        if i == 3:
            c = c * (1 - 0.35 * up) + (1 - c) * (0.42 * down ** 1.25)
        else:
            c = c * (1 - 0.52 * up) + 0.10 * down * (1 - c)
        U, V = np.meshgrid(((np.arange(w) + 0.5) * px).astype(np.float32), ((np.arange(h) + 0.5) * px).astype(np.float32))
        if not o.full:
            c = o._behind(i, c, x, y, U - ox, V - oy, t)
        return np.clip(c, 0, 1), x, y, U, V

    def screen(o, i, c, x, y, U, V, w, h):
        px = o.W / w
        n = o.lpi / o.m
        a = math.radians(o.ANG[i])
        if o.how == "dots":
            key = (i, w, h, n, o.W)
            if key not in _SCREEN:                                            # the screens lie still: worked out once for a video
                if len(_SCREEN) > 3:
                    _SCREEN.clear()
                _SCREEN[key] = 0.5 + 0.25 * (np.cos((U * math.cos(a) + V * math.sin(a)) * n * TAU) + np.cos((V * math.cos(a) - U * math.sin(a)) * n * TAU))
            s = _SCREEN[key]
            bar = o.spots[(c * 256).astype(np.int32)]
            return np.where(c > 0.02, s - bar, -0.5), 0.25 * TAU * n * px * 0.8
        if o.how == "threads" and o.full:                                      # the lines lie on the cloth and bend with it
            a += o.bend
            z = (x * math.cos(a) + y * o.r * math.sin(a)) * n * o.k
        else:
            a += o.bend + 0.5
            z = (U * math.cos(a) + V * math.sin(a)) * n
        s = 1 - 2 * np.abs(z - np.floor(z) - 0.5)                              # 1 in the middle of a line, 0 between two
        return np.where(c > 0.03, c - (1 - s) * 1.0, -0.5), 2 * n * px

    def _behind(o, i, c, x, y, U, V, t):
        """The sky, the sun and the pole round a flag that is seen whole."""
        a, b = SKIES[o.sky][i]
        g = V / o.H
        sky = np.maximum(0, a + (b - a) * g)
        p = o.cloud
        n = TAU / (o.W * 0.62)
        puff = np.sin(U * n + p[0] + TAU * t) + 0.7 * np.sin(2 * U * n - V * n * 1.7 + p[1] + TAU * t) + 0.55 * np.sin(V * n * 4.2 + p[2] + 1.1 * np.sin(U * n + p[3])) + 0.3 * np.sin(3 * U * n + V * n * 3 + p[4] + 2 * TAU * t)
        puff = np.clip((puff - 0.75) / 0.5, 0, 1)
        sky = sky * (1 - 0.80 * puff * puff * (3 - 2 * puff))
        sx, sy, sr = o.sun
        if o.sky in ("sunset", "candy"):
            sun = np.hypot(U - sx * o.W, V - sy * o.H) < sr * o.m
            sky = np.where(sun, (0.0, 0.30 + 0.45 * (V / o.H - sy + sr), 0.95, 0.0)[i], sky)
        on = (x > 0) & (x < 1) & (y > 0) & (y < 1)
        c = np.where(on, c, sky)
        # the pole: straight, from the upper corner of the cloth down past the page
        C = o.C
        P = [C.see(0.0, o.r * z, True) for z in (0, 1)]
        (x0, y0), (x1, y1) = [((p[0] - o.at[0]) * o.k + o.W / 2, (p[1] - o.at[1]) * o.k + o.H / 2) for p in P]
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        wide = o.m * 0.013
        off = (U - x0) * uy - (V - y0) * ux + wide * 0.9
        far = (U - x0) * ux + (V - y0) * uy
        pole = (np.abs(off) < wide) & (far > -o.m * 0.05)
        ball = np.hypot(off, far + o.m * 0.062) < wide * 2.0
        z = np.clip(off / wide, -1, 1)
        c = np.where(pole, (0.10, 0.04, 0.0, 0.10 + 0.62 * np.clip(z + 0.35, -0.6, 1) ** 2)[i], c)
        return np.where(ball, (0.0, 0.28, 0.85, 0.10 + 0.25 * np.clip((off + far + o.m * 0.062) / wide / 2, 0, 1))[i], c)

    def paint(o, w, h, paper):
        """The printed page as a picture."""
        rgb = np.empty((h, w, 3), np.float32)
        rgb[:] = [int(paper[i:i + 2], 16) for i in (1, 3, 5)]
        for i in range(4):
            F, d = o.field(i, w, h)
            on = np.clip(F / d + 0.5, 0, 1)[..., None]
            rgb *= 1 - on * (1 - np.array([int(CMYK[i][q:q + 2], 16) / 255 for q in (1, 3, 5)], np.float32))
        return Image.fromarray(np.clip(rgb + 0.5, 0, 255).astype(np.uint8))


def printed(press, W, H, paper):
    """The page: a picture for videos and previews, and else flat shapes, one ink over the other."""
    doc = Doc(W, H, paper)
    doc.layer("Ink")
    if anim.t() is not None or anim.QUICK.get():
        z = min(W, H) * 1e-5 * (1 + (anim.t() or 0.0))
        doc.add("Ink", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=paper))
        now = contextvars.copy_context()                                      # the picture is painted later: the moment stays with it
        doc.paint = lambda w, h: now.copy().run(press.paint, w, h, paper)
    else:
        rows = press.lpi * 11
        g = min(W, H) / rows
        w, h = math.ceil(W / g), math.ceil(H / g)
        plates, page = [], _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
        for i in range(4):
            F, _d = press.field(i, w, h)
            R = _areas(np.pad(F, 2, mode="edge"), 0.0, g, -1.5 * g, -1.5 * g)
            tiny = (0.13 * min(W, H) / press.lpi * SC) ** 2
            R = [q for q in R if len(q) > 2 and abs(pc.Area(q)) > tiny]
            R = [q for q in pc.CleanPolygons(R, 0.32 * g * SC) if len(q) > 2] if R else R
            plates.append(_clip(R, page, AND) if R else [])
        C, M, Y, K = plates                                                   # each mix lies on top of what it is mixed from: no paper shows between them
        both = lambda a, b: _clip(a, b, AND) if a and b else []
        CM = both(C, M)
        for bits, R in ((1, C), (2, M), (4, Y), (5, both(C, Y)), (6, both(M, Y)), (3, CM), (7, both(CM, Y)), (15, K)):
            if R:
                doc.add("Ink", Shape(evenodd=True, path=_to_path(R), fill=_blend(paper, CMYK, bits, "multiply") if bits < 15 else "#08080E"))
    return doc


def flag_inks(rng, W, H, pal=None, code=None):
    v, ch = rng.uniform, rng.choice
    code = code or _pick_fx(rng)
    n, kd = _name(code), _kind(code)
    paper = ch(["#FFFFFF", "#F8F3E8", "#FFFDF6"])
    full = rng.random() < 0.68
    how = ch(["dots", "dots", "threads", "lines"])
    lag = v(0.22, 0.50) if code not in HOLY else 0.0                          # holy words are printed exactly
    fine = flags.complexity(code) > 60 or "-" in code and flags.complexity(code) > 20       # seals and mottoes: the inks stay closer together, in finer dots
    if fine:
        lag, how, full = lag * 0.32, "dots", full and ("-" not in code or rng.random() < 0.3)      # and all of a motto is seen
    sky = ch(list(SKIES) if len(flags._colours(code)) > 2 else ["day", "dusk"])       # (a sun next to the sun of a flag confuses)
    press = Press(rng, W, H, code, full, how, lag, sky, fine)
    doc = printed(press, W, H, paper)
    what = {"dots": "Halftone Dots", "threads": "Ink Lines That Follow The Folds", "lines": "Halftone Lines"}[how]
    title = ch([f"Waving {n} {kd} In CMYK {what}, Misregistered Cyan Magenta Yellow Print, Retro Pop Art Background",
                f"{n} {kd} In The Wind Printed In Cyan Magenta Yellow And Black, {what}, Vintage Offset Print Effect"])
    inf = _info("flag_inks", f"{n} flag in CMYK inks", ["cmyk flag", "waving flag"], _tags(code) + ["cmyk", "halftone", "misregistration", "offset print", "print effect", "pop art", "retro", "wind", "fabric folds", "overprint", "waving flag", "background"], CMYK, title,
                [f"Waving {n} Flag CMYK Print", f"{n} Flag Pop Art Halftone"], f"The flag of {n} in the wind, in four inks that are not quite in step.", key="background", bg=paper)
    inf["own_page"] = True
    return doc, inf


STYLES = {"flag_inks": "CMYK flag in the wind (inks out of step)"}
GENERATORS = {"flag_inks": flag_inks}
