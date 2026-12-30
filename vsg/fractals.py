"""Fractals that change their shape (own designs):
  fractal_morph  - cells, circles in circles, folded lines and Julia shapes that bend from one form into another
  fractal_grow   - trees and flowers of branches whose branches have branches; they sway, or open and close
The colours, and the light that runs through them, are those of the endless zoom (geoart108)."""
import cmath
import math
import random

import numpy as np
from PIL import Image

from . import anim, params, picks, press
from .core import Doc, Shape, mix, polygon
from .geoart50 import SHADE, _area
from .geoart61 import _out, _pixels
from .geoart108 import COLORS, LOOKS, PULSES, SPEEDS, _colour, _noise, _place
from .overprint import SC, _to_path
from .retro3d import seal

TAU = math.tau
F = np.float32
KINDS = {"auto": "Random", "cells": "Glowing cells", "circles": "Circles in circles", "fold": "Folding star lines", "melt": "Bending Julia shape"}
TREES = {"auto": "Random", "tree": "One tree", "forest": "Three trees", "six": "Flower with six branches", "five": "Flower with five branches", "three": "Three crowns"}
TIPS = {"auto": "Random", "bare": "Bare", "bloom": "With blossoms"}
NAMES = {"cells": "Glowing Cell", "circles": "Circles In Circles", "fold": "Folding Star", "melt": "Bending Julia",
         "tree": "Branching Tree", "forest": "Tree Grove", "six": "Six Branch Flower", "five": "Five Branch Flower", "three": "Three Crown"}


def _rot(x, y, a):
    c, s = F(math.cos(a)), F(math.sin(a))
    return x * c - y * s, x * s + y * c


def _mirrors(x, y, n):
    """All of the page folded into one wedge of a kaleidoscope with n parts."""
    r, w = np.hypot(x, y), F(TAU / n)
    a = np.abs(np.arctan2(y, x) % w - w / 2)
    return r * np.cos(a), r * np.sin(a)


# Each: how dark (0 .. 1) at places x, y (the shorter side of the page goes from -1 to 1) at the time T (0 .. 1, a round)
def _cells(x, y, T, o):
    x, y = _mirrors(x, y, o["n"])
    x, y = x * F(0.9) + F(0.12), y * F(0.9)
    cx, cy = F(o["cx"] + 0.06 * math.cos(TAU * T)), F(o["cy"] + 0.06 * math.sin(TAU * T))
    got, all_, l0 = 0, 0, np.hypot(x, y)
    for i in range(10):
        q = np.maximum(x * x + y * y, F(1e-4))
        x, y = np.abs(x) / q - cx, np.abs(y) / q - cy
        l1 = np.hypot(x, y)
        w = F(0.83 ** i)
        got = got + w * np.exp(np.abs(l1 - l0) * F(-1.6))
        all_ += w
        l0 = l1
    q = np.clip(got / all_ * F(1.42), 0, 1)
    return F(0.97) * (1 - q * q * (F(3) - 2 * q))


def _circles(x, y, T, o):
    if o["n"]:
        x, y = _mirrors(x, y, o["n"])
        x, y = x * F(0.95), y * F(0.95)
    else:
        x, y = x * F(0.95) + F(0.22 * math.cos(TAU * T)), y * F(0.95) + F(0.22 * math.sin(TAU * T))
    s = F(1.13 + 0.09 * math.sin(TAU * T))
    size, near = np.ones_like(x), np.full_like(x, 9)
    for _ in range(8):
        x, y = x - 2 * np.floor(x / 2 + F(0.5)), y - 2 * np.floor(y / 2 + F(0.5))
        q = np.maximum(x * x + y * y, F(1e-5))
        near = np.minimum(near, q)
        k = s / q
        x, y, size = x * k, y * k, size * k
    line = np.exp(np.abs(y) / size * F(-150))
    ring = F(0.10) * np.cos(np.sqrt(near) * F(TAU * o["rings"]))
    return np.clip((F(0.14) + F(0.70) * np.sqrt(np.clip(near, 0, 1)) + ring) * (1 - line) + F(0.97) * line, 0, F(0.97))


def _fold(x, y, T, o):
    x, y = _mirrors(x * F(0.62), y * F(0.62), o["n"])
    a, off = o["a"] + 0.15 * math.sin(TAU * T), F(0.42 + 0.045 * math.cos(TAU * T))
    size, lay, line = 1.0, np.zeros_like(x), np.zeros_like(x)
    for i in range(6):
        x, y = np.abs(x) - off, np.abs(y) - off * F(0.45)
        x, y = _rot(x, y, a)
        x, y, size = x * F(1.5), y * F(1.5), size * 1.5
        line = np.maximum(line, np.exp(np.abs(x) * F(-(34 + 9 * i) / size)) * F(0.80 ** i))
        lay = lay + np.tanh(x * F(1.8)) * F(0.6 ** i)
    return np.clip(F(0.70) + F(0.20) * lay - F(0.74) * line, 0, F(0.97))


def _melt(x, y, T, o):
    """Julia sets for places well within the largest part of the Mandelbrot set: always in one piece, so the shape bends and never breaks."""
    r = o["r"]
    mu = r * cmath.exp(1j * (o["a"] + o["by"] * math.sin(TAU * T)))
    c, still = mu / 2 - mu * mu / 4, mu / 2
    n = 72
    z = ((x + 1j * y).astype(np.complex64) * np.complex64(1.10 * cmath.exp(1j * o["lean"])))
    form = z.shape
    z = z.ravel()
    at, g = np.arange(z.size), np.zeros(z.size, F)
    for i in range(n):
        z = z * z + np.complex64(c)
        if i % 3 == 2 or i < 4:
            q = z.real ** 2 + z.imag ** 2
            go = q > 1e4
            if go.any():
                g[at[go]] = i + 1 - np.log2(np.log(q[go]) / 2)
                z, at = z[~go], at[~go]
    t = F(0.95) - F(0.72) * np.clip((g + 2.4) / 14, 0, 1) ** F(0.8) + F(0.13) * np.cos(F(TAU * 0.5) * g) * np.exp(-np.maximum(g - 5, 0) / 3)
    deep = np.log(np.abs(z - np.complex64(still)) + F(1e-12)) - F(n * math.log(r))
    t[at] = F(0.40) - F(0.36) * np.cos(F(TAU * 0.42) * deep)
    return np.clip(t, 0, F(0.97)).reshape(form)


FORMS = {"cells": _cells, "circles": _circles, "fold": _fold, "melt": _melt}
SHRINK = 0.72                                                                 # each branch to the one it grows from
DEPTH = 10


def _bend(o, T, i):
    """How branch i turns away from the one before: (both the same way, apart)."""
    if o["n"] == 1:
        return 0.055 * math.sin(TAU * T) * (1 + 0.30 * i), o["a"] + 0.05 * math.sin(TAU * T + 0.35 * i)
    return 0.0, o["a"] + 0.11 * math.sin(TAU * T + 0.35 * i)


def _tree(x, y, T, o, long, wide):
    """The distance to a tree that stands at 0, 0 and grows to where y is larger; which branch is the nearest one (0 .. 1); the distance to the tips."""
    k, near, which = 1.0, np.full_like(x, 9), np.zeros_like(x)
    for i in range(DEPTH):
        h = np.clip(y, 0, F(long))
        q = (np.hypot(x, y - h) - F(wide) * (1 - F(0.32 / long) * h)) * F(k)
        on = q < near
        near, which = np.where(on, q, near), np.where(on, (i + h / F(long)) / DEPTH, which)
        both, apart = _bend(o, T, i)
        x, y = _rot(x, y - F(long), both)
        x, y = _rot(np.abs(x), y, apart)
        x, y, k = x / F(SHRINK), y / F(SHRINK), k * SHRINK
    return near, which, np.hypot(x, y) * F(k)


def _reach(o, long, wide, dot):
    """How far the branches reach from where they start, at any moment of a video: (left and right, up, down)."""
    n, side, up, low = o["n"], 0.0, 0.0, 0.0
    for q in range(24):
        A, P, out = np.eye(2)[None], np.zeros((1, 2)), []
        for i in range(DEPTH):
            both, apart = _bend(o, q / 24, i)
            P = P + A[:, :, 1] * long
            out.append(P)
            turn = [np.array([[s * math.cos(a), math.sin(a)], [-s * math.sin(a), math.cos(a)]]) * SHRINK for s, a in ((1, both + apart), (-1, both - apart))]
            A, P = np.concatenate([A @ M for M in turn]), np.concatenate([P, P])
        P = np.concatenate(out)
        for j in range(n):
            c, s = math.cos(TAU * j / n), math.sin(TAU * j / n)
            x, y = P[:, 0] * c + P[:, 1] * s, P[:, 1] * c - P[:, 0] * s
            side, up, low = max(side, float(np.abs(x).max())), max(up, float(y.max())), max(low, float(-y.min()))
    edge = max(wide * 0.5, dot)
    return side + edge, up + edge, low + edge


def _fit(d):
    """(size, how far below the middle a flower starts) with which all of it is on the page, with some air round it. A tree only gets smaller if it is too wide."""
    m, o = min(d["W"], d["H"]), d["o"]
    w, h = d["W"] / m, d["H"] / m
    if o["n"] == 1:
        return min(1.0, 0.95 * w / _reach(o, LONG, WIDE, d["dot"])[0]) if d["kind"] == "tree" else 1.0, 0.0
    side, up, low = _reach(o, o["long"], 0.020, d["dot"])
    s = min(0.93 * w / side, 0.93 * 2 * h / (up + low))
    return s, s * (up - low) / 2


def _stands(d):
    """Where trees stand: (x, y, size)."""
    m = min(d["W"], d["H"])
    foot, tall = d["H"] / m, 1.0
    if d["kind"] == "forest":
        side = min(1.10, d["W"] / m * 0.62)
        return [(0.0, foot * 1.02, tall), (-side, foot * 1.02, tall * 0.60), (side, foot * 1.02, tall * 0.60)]
    return [(0.0, foot * 1.02, tall * d["fit"][0])]


LONG, WIDE = 0.55, 0.034


def _branches(d, x, y, T, px):
    o = d["o"]
    if o["n"] > 1:
        size, down = d["fit"]
        if size != 1:
            x, y, px = x / F(size), (y - F(down)) / F(size), px / size
        r, w = np.hypot(x, y), F(TAU / o["n"])
        a = np.abs((np.arctan2(x, -y) + w / 2) % w - w / 2)
        near, which, tips = _tree(r * np.sin(a), r * np.cos(a), T, o, o["long"], 0.020)
        if o["n"] == 3:                                                       # the arm beside it may reach over here (with more arms each keeps to its own part)
            got = _tree(r * np.sin(w - a), r * np.cos(w - a), T, o, o["long"], 0.020)
            on = got[0] < near
            near, which, tips = np.where(on, got[0], near), np.where(on, got[1], which), np.minimum(tips, got[2])
    else:
        near = None
        for x0, y0, s in _stands(d):
            if near is not None and x0 > 0:
                continue                                                      # (its twin on the left, mirrored)
            half = (x.shape[1] + 1) // 2 if x0 < 0 else x.shape[1]
            got = _tree((x[:, :half] - F(x0)) / F(s), (F(y0) - y[:, :half]) / F(s), T, o, LONG, WIDE)
            got = (got[0] * F(s), got[1], got[2] * F(s))
            if x0 < 0:
                got = [np.concatenate([q, q[:, :x.shape[1] // 2][:, ::-1]], 1) for q in got]
            if near is None:
                near, which, tips = got
            else:
                on = got[0] < near
                near, which, tips = np.where(on, got[0], near), np.where(on, got[1], which), np.minimum(tips, got[2])
    on, glow = np.clip(F(0.5) - near / F(px), 0, 1), np.exp(np.maximum(near, 0) * F(-19))
    t = F(0.95) - F(0.34) * glow
    t = t * (1 - on) + (F(0.44) - F(0.34) * which) * on
    if d["tips"] == "bloom":
        q = np.clip((F(d["dot"]) - tips) / F(px) + F(0.5), 0, 1)
        t = t * (1 - q) + (F(0.02) + F(0.20) * np.clip(tips / F(d["dot"]), 0, 1)) * q
    return np.clip(t, 0, F(0.97))


def _dark(d, w, h, T):
    """How dark it is all over the page. What is alike on both sides is worked out once."""
    k, n = min(w, h) / 2, d["o"].get("n", 0)
    flower = d["kind"] not in FORMS and n > 1
    sides = flower or (d["kind"] in ("cells", "circles", "fold") and n and n % 2 == 0)
    ends = (n and n % 2 == 0) if flower else d["kind"] in ("cells", "circles", "fold") and n
    round_ = d["kind"] == "melt"                                              # the same when it is turned half round
    X = ((np.arange((w + 1) // 2 if sides else w) + 0.5 - w / 2) / k).astype(F)
    Y = ((np.arange((h + 1) // 2 if ends or round_ else h) + 0.5 - h / 2) / k).astype(F)
    X, Y = np.meshgrid(X, Y)
    t = FORMS[d["kind"]](X, Y, T, d["o"]) if d["kind"] in FORMS else _branches(d, X, Y, T, 1 / k)
    if sides:
        t = np.concatenate([t, t[:, :w // 2][:, ::-1]], 1)
    if ends or round_:
        t = np.concatenate([t, t[:h // 2][::-1, ::-1] if round_ else t[:h // 2][::-1]], 0)
    return t


def _hush(d, t):
    """The page behind the branches stays darker than they are when light runs over both."""
    if d["kind"] in FORMS or d["color"] in ("own", "turn"):
        return 1
    return (1 - F(0.58) * np.clip((t - F(0.58)) / F(0.32), 0, 1))[..., None]


def _paint(d, w, h, view, where=False):
    up = 2 if min(w, h) <= 800 else 1.5
    ww, hh = round(w * up), round(h * up)
    t = _dark(d, ww, hh, view["T"])
    back = lambda im: im.resize((w, h), Image.BOX if up == 2 else Image.BILINEAR)
    if where:
        q = np.clip((0.55 - t) * 6 + 0.5, 0, 1)
        return np.asarray(back(Image.fromarray((q * 255).astype(np.uint8)))).astype(F) / 255
    out = _colour(d, t, _place(d, ww, hh), view, d["look"] == "dither") * _hush(d, t)
    if d["look"] != "dither":
        out = out + _noise(out.shape[0], out.shape[1])
    return back(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)))


def _grain(d, cols, rows, view):
    """In dithered pixels: (numbers, colours), the most used colour first."""
    full = dict(d, W=cols * d["cell"], H=rows * d["cell"], no=d["no"] + "still")
    k = 3
    place = _place(full, cols * k, rows * k)
    t = _dark(full, cols * k, rows * k, view["T"]).reshape(rows, k, cols, k).mean((1, 3))
    small = [None if q is None else q[1::k, 1::k] for q in place]
    out = np.clip(_colour(d, t.astype(F), small, view, True), 0, 255).astype(np.uint8)
    flat, I, many = np.unique(out.reshape(-1, 3), axis=0, return_inverse=True, return_counts=True)
    order = np.argsort(-many, kind="stable")
    rank = np.empty(len(order), int)
    rank[order] = range(len(order))
    return rank[I.reshape(rows, cols)], ["#%02X%02X%02X" % tuple(int(v) for v in flat[q]) for q in order]


def _draw(d, doc, view):
    """The branches as shapes with sharp edges, however large the picture is made."""
    W, H, o, T = d["W"], d["H"], d["o"], view["T"]
    m = min(W, H) / 2
    R = lambda a: np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    n, long, wide = o["n"], o["long"] if o["n"] > 1 else LONG, 0.020 if o["n"] > 1 else WIDE
    size, down = d["fit"]
    roots = [(R(TAU * j / n) @ np.diag([1.0, -1.0]) * m * size, np.array([W / 2, H / 2 + down * m])) for j in range(n)] if n > 1 else \
        [(np.diag([s, -s]) * m, np.array([W / 2 + x * m, H / 2 + y * m])) for x, y, s in _stands(d)]
    rows, tips = [], []
    for M, at in roots if d["meet"] else []:                                  # as _tree sees it: a branch ends where it meets its mirrored twin
        lines = [(M @ np.array([s * math.cos(math.pi / n), math.sin(math.pi / n)]), at) for s in (1, -1)] if n > 3 else []
        now = [(M, at, [(a / np.hypot(*a), a @ p / np.hypot(*a)) for a, p in lines])]
        for i in range(DEPTH):
            both, apart = _bend(o, T, i)
            nxt = []
            for A, p, walls in now:
                step, lo, hi = A @ np.array([0, long]), 0.0, 1.0
                for a, far_ in walls:                                         # the part of it on this side of every mirror
                    at0, more = a @ p - far_, a @ step
                    if abs(more) < 1e-9:
                        hi = hi if at0 > -1e-6 * m else -1.0
                    elif more > 0:
                        lo = max(lo, -at0 / more)
                    else:
                        hi = min(hi, -at0 / more)
                if hi - lo > 1e-3:
                    rows.append((i, A, p, lo, hi))
                top, C = p + step, A @ R(-both)
                for s in (1, -1):
                    a = s * C[:, 0] / np.hypot(*C[:, 0])
                    nxt.append((C @ np.diag([s, 1.0]) @ R(-apart) * SHRINK, top, walls + [(a, a @ top)]))
            now = nxt
        tips += [(p, 0) for _A, p, walls in now if all(a @ p - far_ > -1e-3 * m for a, far_ in walls)]
    for M, at in roots if not d["meet"] else []:                              # (designs from before 1.290.2)
        now, back = [(M, at)], np.linalg.inv(M)

        def here(p):
            x, y = back @ (p - at)
            return n <= 3 or abs(math.atan2(x, y)) <= math.pi / n + 0.004
        for i in range(DEPTH):
            both, apart = _bend(o, T, i)
            nxt = []
            for A, p in now:
                top = p + A @ np.array([0, long])
                if here(top if i else p + A @ np.array([0, long / 2])):
                    rows.append((i, A, p, 0.0, 1.0))
                for s in (1, -1):
                    B = A @ R(-both) @ np.diag([s, 1.0]) @ R(-apart) * SHRINK
                    nxt.append((B, top))
            now = nxt
        tips += [(q[1], abs(np.linalg.det(q[0])) ** 0.5) for q in now if here(q[1])]

    def tint(t, P):
        """Colours at places on the page."""
        P = np.array(P, F).reshape(-1, 2)
        r = np.hypot(P[:, 0] - d["x"], P[:, 1] - d["y"]).astype(F)
        t = np.broadcast_to(np.asarray(t, F), r.shape).copy()
        c = np.clip(_colour(d, t, (None, None, None, 0, None, None, r), view, False) * _hush(d, t), 0, 255)
        return ["#%02X%02X%02X" % tuple(int(round(float(v) / 6) * 6) if v < 250 else 255 for v in q) for q in c]
    far = math.hypot(W, H)
    rings = [far * (0.03 + 0.97 * (q / 30) ** 1.3) for q in range(30, 0, -1)]    # the light behind, in soft steps
    cols = tint(0.93, [(d["x"] + r * 0.97, d["y"]) for r in rings])
    doc.background = cols[0]

    def put(todo):
        by = {}
        for c, path in todo:
            by.setdefault(c, []).append(path)
        for c, paths in by.items():
            doc.add("Art", Shape(_to_path(paths), fill=c))

    def ring(P):                                                              # (all the same way round, so that nothing is cut out where they overlap)
        P = [(int(x * SC), int(y * SC)) for x, y in P]
        return P if _area(P) > 0 else P[::-1]

    for r, c in list(zip(rings, cols))[1:]:
        put([(c, ring([(min(W, max(0, d["x"] + r * math.cos(TAU * q / 90))), min(H, max(0, d["y"] + r * math.sin(TAU * q / 90)))) for q in range(90)]))])

    todo, tones, mids = [], [], []
    for i, A, p, lo, hi in rows:
        k = max(1, 12 >> i)                                                   # the long ones in parts, so that the colours run along them
        for q in range(k):
            a, b = q / k, (q + 1) / k + (0.02 if q + 1 < k else 0)
            if a >= hi or b <= lo:
                continue
            a, b, ends = max(a, lo), min(b, hi), q + 1 == k or b >= hi
            u, w = wide * (1 - 0.32 * a), wide * (1 - 0.32 * min(1, b))
            P = [(-u, long * a), (-w, long * b), (w, long * b), (u, long * a)]
            if ends:                                                          # round at the joint
                P[2:2] = [(-w * math.cos(math.pi * z / 6), long * min(1, b) + w * math.sin(math.pi * z / 6)) for z in range(1, 6)]
            todo.append(ring([p + A @ np.array(z) for z in P]))
            tones.append(0.44 - 0.34 * (i + (a + b) / 2) / DEPTH)
            mids.append(p + A @ np.array([0, long * (a + b) / 2]))
    put(zip(tint(tones, mids), todo))
    if d["tips"] == "bloom":
        r = d["dot"] * m * (size if n > 1 else 1)
        dot = lambda p: ring([(p[0] + r * math.cos(TAU * j / 12), p[1] + r * math.sin(TAU * j / 12)) for j in range(12)])
        put(zip(tint(0.10, [p for p, _s in tips]), [dot(p) for p, _s in tips]))
    seal(doc, W, H)


def _make(rng, W, H, trees):
    ch, v = rng.choice, rng.uniform
    P = params.get()
    if trees:
        kind = ch(["tree", "tree", "forest", "six", "five", "three"])
        kind = P.grow_kind if P.grow_kind in NAMES else kind
        look = "smooth"
    else:
        kind = ch(["cells", "cells", "circles", "fold", "fold", "melt"])
        kind = P.morph_kind if P.morph_kind in NAMES else kind
        look = ch(["smooth", "smooth", "smooth", "dither", "bands"])
        look = P.morph_look if P.morph_look in ("dither", "smooth", "bands") else look
    tips = ch(["bare", "bloom"])
    tips = P.grow_tips if P.grow_tips in ("bare", "bloom") else tips
    color = ch(["own", "pulse", "rainbow", "rainbow", "trip", "trip", "trip", "inside", "turn"] if not trees else ["own", "pulse", "rainbow", "rainbow", "trip", "trip", "turn"])
    color = P.morph_color if P.morph_color in COLORS and P.morph_color != "auto" else color
    if trees:
        params.note(grow_kind=kind, grow_tips=tips, morph_color=color)
    else:
        params.note(morph_kind=kind, morph_look=look, morph_color=color)
    ramp = ch(SHADE)[1]
    if color == "turn" and ramp[2] == "#7A7A86":                              # greys have nothing to turn
        ramp = SHADE[0][1]
    if P.color_seed:
        ramp = random.Random(P.color_seed).choice(SHADE)[1]
    own = picks.get("back")
    if own:
        C = picks.spread(own, 3)
        ramp = [mix(C[0], "#FFFFFF", 0.80), *C, mix(C[-1], "#05030F", 0.80)]
    if picks.one("page"):
        ramp = ramp[:-1] + [picks.one("page")]
    seed = random.Random(rng.getrandbits(48))
    g, c = seed.uniform, seed.choice
    o = {"cells": lambda: dict(n=c([4, 5, 6, 6, 8]), cx=g(0.82, 0.90), cy=g(0.57, 0.66)),
         "circles": lambda: dict(n=c([0, 0, 4, 6, 8]), rings=c([0, 2, 3])),
         "fold": lambda: dict(n=c([4, 5, 6, 8]), a=g(0.50, 1.50)),
         "melt": lambda: dict(r=g(0.88, 0.93), a=c([-1, 1]) * g(0.9, 2.7), by=g(0.35, 0.50), lean=c([0.0, g(0, TAU)])),
         "six": lambda: dict(n=6, a=g(0.56, 0.68), long=0.35), "five": lambda: dict(n=5, a=g(0.56, 0.70), long=0.35),
         "three": lambda: dict(n=3, a=g(0.52, 0.66), long=0.38)}.get(kind, lambda: dict(n=1, a=g(0.44, 0.60)))()
    d = dict(W=W, H=H, kind=kind, look=look, tips=tips, color=color, ramp=list(ramp), wheel=picks.loop(own) if own else None, power={"soft": 0.5, "strong": 1.0}.get(P.morph_pulse, 0.78),
             hue=v(0, 1), near=v(0, 1), cell=min(W, H) / ch([120, 150, 180]), x=W / 2, y=H / 2, gone=None, o=o, dot=seed.uniform(0.010, 0.016))
    if o.get("n") == 1:                                                       # light rises from the ground
        d["y"] = H * 1.0
    d["fit"], d["meet"] = (1.0, 0.0), P.word_set >= 11
    if trees and d["meet"]:                                                   # (those from before 1.290.2 were cut off at the top)
        d["fit"] = _fit(d)
        if o["n"] > 1:                                                        # light runs from where the branches start
            d["y"] = H / 2 + d["fit"][1] * min(W, H) / 2
    d["no"] = "f" + repr(d)
    return d


def _style(key, trees):
    def make(rng, W, H, pal=None):
        d = _make(rng, W, H, trees)
        t = anim.t()
        doc = Doc(W, H, mix(d["ramp"][-1], d["ramp"][-2], 0.06))
        doc.layer("Art")
        speed = params.get().morph_speed
        now = t or 0.0
        T = 0 if t is None else anim.per_loop({"slow": 14.0, "fast": 6.0}.get(speed, 9.0)) * now
        beats = 1 if t is None else anim.per_loop({"slow": 3.4, "fast": 1.6}.get(speed, 2.4))         # light that runs, not light that flashes
        view = dict(T=T + d["near"], run=now * beats, slow=now)
        if t is not None or anim.QUICK.get():
            z = min(W, H) * 1e-4 * (1 + now)
            doc.add("Art", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=d["ramp"][0]))

            def look(w, h):
                k = min(1.0, 1440 / min(w, h))
                im = _paint(d, round(w * k), round(h * k), view)
                return im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)
            doc.paint = look
        elif trees:
            _draw(d, doc, view)
        elif d["look"] == "dither":
            px = d["cell"]
            I, cl = _grain(d, math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6), view)
            doc.background = cl[0]
            _pixels(doc, "Art", I, px, cl, W, H)
        else:
            from .geoart103 import _shapes
            k = 760 / min(W, H)
            doc.background = _shapes(doc, np.asarray(_paint(d, round(W * k), round(H * k), view)), W, H, 26)
        if press.wanted():

            def lines(w, h):
                k = min(1.0, 1080 / min(w, h))
                return _paint(d, round(w * k), round(h * k), view, True)
            doc.parts = {"logo": lines}
        nm = NAMES[d["kind"]]
        glow = {"own": "", "pulse": "Pulsing Light, ", "rainbow": "Rainbow Colors, ", "trip": "Trippy Rainbow Glow, ", "inside": "Rainbow Glow, ", "turn": "Shifting Colors, "}[d["color"]]
        bright = d["color"] in ("rainbow", "trip", "inside")
        if trees:
            title = f"{nm} Fractal, Branches That Split Again And Again{' With Blossoms At The Tips' if d['tips'] == 'bloom' else ''}, {glow}Recursive Botanical Geometry, Mathematical Nature Background"
            tags = ["fractal", "tree" if d["o"]["n"] == 1 else "flower", "branches", "recursive", "botanical", "nature", "growth", "mathematics", "network", "glowing", "abstract"]
            alt, text = ["Recursive Branch Pattern", "Glowing Fractal Plant", "Mathematical Botanical Art"], "Every branch splits into two smaller ones, again and again."
        else:
            how = {"dither": "Dithered Retro Shading", "smooth": "Smooth Gradient Colors", "bands": "Flat Graphic Colors"}[d["look"]]
            title = f"{nm} Fractal, {glow}{how}, Intricate Psychedelic Geometry, Hypnotic Mathematical Art Background"
            tags = ["fractal", {"cells": "cells", "circles": "circles", "fold": "star", "melt": "julia"}[d["kind"]], "intricate", "recursive", "geometric", "hypnotic", "mathematics", "abstract",
                    "organic" if d["kind"] in ("melt", "cells") else "kaleidoscope", "dither" if d["look"] == "dither" else "gradient"]
            alt, text = ["Intricate Fractal Pattern", "Hypnotic Fractal Geometry", "Psychedelic Math Art"], "A pattern with the same forms in it, smaller and smaller, that bends from one shape into another."
        tags += (["psychedelic", "trippy"] if d["color"] != "own" else ["retro"]) + (["rainbow"] if bright else [])
        inf = _out(key, f"{nm} Fractal", title, alt, text, tags, d["ramp"][:4], d["ramp"][-1])
        inf["own_page"] = True
        return doc, inf
    make.__name__ = key
    return make


_MOVE = [("morph_color", "Colors", COLORS), ("morph_pulse", "How strong the pulses are", PULSES), ("morph_speed", "Speed (video)", SPEEDS)]
OPTIONS = ((("fractal_morph",), [("morph_kind", "Fractal", KINDS), ("morph_look", "Look", LOOKS)] + _MOVE), (("fractal_grow",), [("grow_kind", "What grows", TREES), ("grow_tips", "At the tips", TIPS)] + _MOVE))
STYLES = {"fractal_morph": "Fractal that changes its shape", "fractal_grow": "Fractal trees and branch flowers"}
GENERATORS = {"fractal_morph": _style("fractal_morph", False), "fractal_grow": _style("fractal_grow", True)}
