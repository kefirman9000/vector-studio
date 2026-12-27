"""Prints that move (own designs):
  lava_neon     - tall lava lamps that glow in the dark, lit from below
  tiny_signs    - pictures made of hundreds of small signs, printed in inks that mix or glowing on black (type a word)
  height_blobs - soft masses drawn in nothing but height lines
  hatch_burst   - boxes of coloured hatching that fly apart
  node_map      - a map of ornaments, joined by fine lines, seen at a slant
  dot_cloth     - a waving cloth of thousands of points
  dot_clusters  - rings of halftone discs"""
import math
from functools import lru_cache

import numpy as np

from . import wordbank as _wb
from . import anim, params
from .core import Doc, Shape, circle, luminance, mix, polygon
from .geoart import AND, SUB, _out, _put
from .geoart62 import BAYER, Grid, _melt
from .geoart67 import _turn
from .geoart68 import _page
from .geoart69 import _areas, _blur, _set_words
from .geoart73 import _raster
from .overprint import SC, _clip, _polys, _union
from .retro3d import _blend
from .wax import SOFT, lamp

TAU = math.tau
NEON = [("Blue", "#2450FF"), ("Magenta", "#F01CF0"), ("Amber", "#FF9A0A"), ("Green", "#19E62A"), ("Red", "#FF1226"), ("Cyan", "#0AD8FF"), ("Violet", "#8A2BFF"), ("Lime", "#B8FF14"), ("Hot Pink", "#FF2A8A")]


def _glow(c):
    """Colours from black through the light itself to nearly white."""
    return ["#000000", mix(c, "#000000", 0.82), mix(c, "#000000", 0.55), mix(c, "#000000", 0.22), c, mix(c, "#FFFFFF", 0.42), mix(c, "#FFFFFF", 0.84)]


def lava_neon(rng, W, H, pal=None):
    ch = rng.choice
    g = Grid(W, H, "#000000", 320, 185000)
    L = (-0.15, 0.80, -0.58)                                                  # the bulb is below
    w, h = g.cols, g.rows
    A = w / h
    n = max(1, round(A * ch([1.7, 2.3, 2.9])))
    way = ch(["rainbow", "rainbow", "rainbow", "one", "two"])
    P = rng.sample(NEON, len(NEON))
    while len(P) < n:
        P += rng.sample(NEON, len(NEON))
    P = P[:1] * n if way == "one" else (P[:2] * n)[:n] if way == "two" else P[:n]
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    pitch = w / n
    gh = min(h * 0.70, pitch * 2.9)                                           # the glass, its height and half its breadth below
    r0 = min(pitch * 0.40, gh * 0.215)
    top = (h - gh) / 2 - gh * 0.02
    B, N_ = np.zeros((h, w)), np.zeros((h, w))
    th = np.tile(BAYER, (h // 8 + 2, w // 8 + 2))[:h, :w]
    who = np.zeros((h, w), int)
    for i, (_nm, c) in enumerate(P):                                          # the light every lamp throws round itself: the brightest one wins
        cx = pitch * (i + 0.5)
        ty = (yy - top) / gh
        half = r0 * (0.80 + 0.20 * np.clip(ty, 0, 1))
        dx = np.clip(np.abs(xx - cx) - half, 0, None)
        dy = np.clip(np.maximum(top - yy, yy - top - gh), 0, None)
        q = np.hypot(dx, dy) / (gh * 0.17)
        lit = (0.42 + 0.03 * anim.wave(anim.per_loop(5), i * 0.37)) * np.exp(-q * 1.15) * (0.70 + 0.45 * np.clip(ty, 0, 1))
        near = lit * (1 + (th - 0.5) * (1.1 if i % 2 else -1.1))               # where two lights meet they run into each other, dot by dot
        who = np.where(near > N_, i, who)
        N_ = np.maximum(N_, near)
        B = np.maximum(B, lit)
    for i, (_nm, c) in enumerate(P):
        g.put(who == i, 0, 0, _glow(c), np.clip(B, 0, 1))
    metal = ch([["#000000", "#0A0A10", "#1A1A24", "#3A3A4A", "#7A7A90"], ["#000000", "#140C06", "#3A2412", "#8A5A28", "#E8B868"], ["#000000", "#0C0E14", "#2A303E", "#6A7488", "#D0D8E8"]])
    for i, (_nm, c) in enumerate(P):
        cx, ramp = pitch * (i + 0.5), _glow(c)
        ty = (yy - top) / gh
        half = r0 * (0.80 + 0.20 * np.clip(ty, 0, 1) - 0.05 * np.clip((ty - 0.8) / 0.2, 0, 1) ** 2)
        side = (xx - cx) / half
        # foot and cap: cones, lit on the edges by the lamp itself
        for lo, hi, a, b in ((-0.24, 0.0, 0.42, 0.86), (1.0, 1.30, 0.94, 0.55), (1.30, 1.42, 0.55, 1.05)):
            f = (ty - lo) / (hi - lo)
            rr = r0 * (a + (b - a) * f)
            M = (f >= 0) & (f < 1) & (np.abs(xx - cx) < rr)
            u = (xx - cx) / rr
            near = np.clip(1 - np.minimum(np.abs(ty - 0), np.abs(ty - 1)) / 0.22, 0, 1)
            g.put(M, 0, 0, metal, np.clip(0.10 + 0.55 * np.exp(-((u + 0.45) / 0.13) ** 2) + 0.22 * np.exp(-((u - 0.62) / 0.10) ** 2) + 0.12 * near, 0, 0.95))
        glass = (ty >= 0) & (ty < 1) & (np.abs(side) < 1)
        y0, x0 = round(top), round(cx - r0)
        hh, ww = round(gh), round(2 * r0)
        s = gh * 0.62                                                         # the scale of the wax
        val = 0.05 + 0.13 * np.clip(ty, 0, 1) ** 2 + 0.30 * np.clip((ty - 0.84) / 0.16, 0, 1) ** 1.5
        for back in (1, 0):                                                   # wax at the back, then wax in front of it
            C = lamp(rng, ww, hh, s, 1.05 if not back else 0.9, 0.95 if not back else 0.70, 0.045 * s, hh - 0.045 * s, 0.9)
            k = max(2, round(ww / (s * 0.11)))
            for j in range(-1, k + 2):
                C.append((ww * (j + 0.5) / k, hh + 0.030 * s + 0.010 * s * math.sin(TAU * (_turn(7) + j * 0.31 + back * 0.5)), 0.085 * s))
                C.append((ww * (j + 0.5) / k, -0.055 * s + 0.008 * s * math.sin(TAU * (_turn(8) + j * 0.43 + back * 0.3)), 0.085 * s))
            M, F, lum, gl = _melt(C, ww, hh, s, L, s * SOFT * s)
            t2 = (np.mgrid[0:hh, 0:ww][0] + 0.5) / hh
            V = 0.40 + 0.26 * t2 ** 1.3 + 0.20 * np.clip(F[1], -0.6, 1) + 0.16 * np.clip((t2 - 0.80) / 0.2, 0, 1) - 0.10 * (1 - np.abs(F[2]))
            V = np.clip(V, 0.24, 0.93) * (0.72 if back else 1.0)
            Z, full = np.zeros((h, w)), np.zeros((h, w), bool)
            q = g.cut(M, x0, y0)
            Z[q[0]], full[q[0]] = V[q[1]], M[q[1]]
            val = np.where(full, Z, val)
        val = val * (1 - 0.30 * np.clip(np.abs(side) - 0.72, 0, 1) / 0.28)
        val = np.where(np.abs(np.abs(side) - 0.955) < 0.9 / r0, 0.55 + 0.1 * ty, val)                          # the edge of the glass
        val = np.where((np.abs(side + 0.62) < 0.035) & (ty > 0.08) & (ty < 0.55), np.clip(val + 0.22, 0, 1), val)
        g.put(glass, 0, 0, ramp, np.clip(val, 0, 1))
    doc = Doc(W, H, "#000000")
    g.finish(doc)
    nm = P[0][0] if way == "one" or n == 1 else f"{P[0][0]} And {P[1][0]}" if way == "two" else "Rainbow"
    say = "Giant Lava Lamp" if n == 1 else "Row Of Lava Lamps"
    title = f"{say} Glowing In The Dark, {nm} Neon Light, Rising Wax Blobs Lit From Below, Dithered Retro Pixel Art, Relaxing Seventies Night Background"
    inf = _out("lava_neon", f"{nm} Neon Lava Lamps", title, [f"{nm} Glowing Lava Lamp", "Neon Lava Lamp Row", "Dark Retro Lamp Art"], "Lava lamps that glow in a dark room.",
               ["lava lamp", "neon", "glow", "dark", "wax", "blobs", "retro", "seventies", "relaxing", "light", "dither", "pixel art", "night", "groovy"], [q[1] for q in P[:3]], "#000000")
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- pictures of small signs
def _ringp(r, n=24, x=0.0, y=0.0):
    return [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


@lru_cache(maxsize=1)
def _signs():
    """Small signs in a square of one by one, from the lightest to the heaviest, each as clipper polygons."""
    box = lambda x, y, a, b: [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)]
    P = lambda *q: _polys(list(q))
    hoop = lambda r, t, x=0, y=0: _clip(P(_ringp(r, 28, x, y)), P(_ringp(r - t, 28, x, y)), SUB)
    turn = lambda R: [[(int((a - b) * 0.7071), int((a + b) * 0.7071)) for a, b in r] for r in R]
    plus = lambda a, t: _union(P(box(0, 0, a, t), box(0, 0, t, a)))
    frame = lambda a, t: _clip(P(box(0, 0, a, a)), P(box(0, 0, a - t, a - t)), SUB)
    four = lambda r, d: P(*[_ringp(r, 16, x * d, y * d) for x in (-1, 1) for y in (-1, 1)])
    hoops = lambda r, t, d: _union([q for x, y in ((d, 0), (-d, 0), (0, d), (0, -d)) for q in hoop(r, t, x, y)])
    S = [P(_ringp(0.07, 12)), P(_ringp(0.11, 14)), four(0.055, 0.2), plus(0.30, 0.035), hoop(0.24, 0.055), turn(plus(0.36, 0.045)), four(0.085, 0.22), frame(0.27, 0.06), hoop(0.36, 0.065), _union(plus(0.40, 0.05) + P(_ringp(0.12, 14))),
         hoop(0.36, 0.06) + P(_ringp(0.12, 14)), turn(frame(0.30, 0.075)), P(box(0, -0.25, 0.38, 0.06), box(0, 0, 0.38, 0.06), box(0, 0.25, 0.38, 0.06)), hoops(0.20, 0.055, 0.2), four(0.13, 0.22), _union(P(*[box(x, 0, 0.045, 0.40) for x in (-0.2, 0.2)], *[box(0, y, 0.40, 0.045) for y in (-0.2, 0.2)])),
         frame(0.38, 0.08) + P(_ringp(0.17, 18)), hoop(0.40, 0.08) + hoop(0.23, 0.08), turn(plus(0.46, 0.10)), P(_ringp(0.30, 22)), four(0.18, 0.22), _clip(P(_ringp(0.41, 30)), plus(0.5, 0.05), SUB), _clip(P(box(0, 0, 0.40, 0.40)), hoop(0.25, 0.09), SUB),
         P(_ringp(0.40, 28)), _clip(P(box(0, 0, 0.42, 0.42)), P(_ringp(0.12, 14)), SUB), P(box(0, 0, 0.45, 0.45))]
    area = lambda R: abs(sum(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2 for r in R))
    S = sorted(S, key=area)
    return S, [area(R) / SC / SC for R in S]


INKSETS = [("CMYK", ["#00AEEF", "#EC008C", "#FFE600"]), ("CMYK", ["#00AEEF", "#EC008C", "#FFE600"]), ("Riso Pink And Blue", ["#0078BF", "#FF48B0", "#FFE800"]), ("Riso Orange And Teal", ["#00838A", "#FF6C2F", "#FFD23A"]), ("Riso Red And Violet", ["#765BA7", "#F15060", "#FFE27A"])]
LIGHTSET = [("Rainbow", ["#FF4A5A", "#FF9A3C", "#FFE04A", "#5AE07A", "#3CC8FF", "#8A6AFF", "#FF7AD0"]), ("Ice", ["#FFFFFF", "#8AD8FF", "#3C8AFF", "#B8A8FF"]), ("Ember", ["#FFE9A8", "#FF9A2E", "#FF4A2A", "#C81F5A"]), ("Mint", ["#D8FFE8", "#4AF0B0", "#1FB8C8", "#F0FF7A"])]
SIGNW = ["HELLO", "WAVE", "PULSE", "DREAM", "LOVE", "NOISE", "PIXEL", "MOVE", "ECHO", "NOW", "PLAY", "SOUL", "GLOW"]
SIGNW = _wb.plus(SIGNW, _wb.fit(_wb.SHORT, 5))


def tiny_signs(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    typed = params.typed().strip()
    word = "".join(q for q in typed if q.isalnum() or q in "!?& ")[:20].strip()
    dark = want == "dark" or (want not in ("white", "light") and rng.random() < 0.4)
    cell = max(m / ch([44, 52, 60]), math.sqrt(W * H / 4600))
    nx, ny = round(W / cell), round(H / cell)
    cw, chh = W / nx, H / ny
    X, Y = (np.arange(nx) + 0.5) * cw / m - W / m / 2, (np.arange(ny) + 0.5) * chh / m - H / m / 2
    X, Y = np.meshgrid(X, Y)
    t = TAU * _turn(10)
    w_, h_ = W / m, H / m
    kind = "word" if word else ch(["rings", "rings", "wax", "waves", "leaves", "leaves", "ball", "word", "tunnel"])
    if kind == "leaves" and want not in ("white", "light"):
        dark = True                                                           # they shine
    nm, inks = ch(LIGHTSET if dark else INKSETS)
    K = 1 if dark else 3
    D, hue = np.zeros((K, ny, nx)), np.zeros((ny, nx))
    for k in range(K):
        if kind == "rings":                                                   # large soft rings that wander, others in every ink
            for _ in range(max(2, round(2.2 * w_ * h_)) if K > 1 else max(3, round(3.4 * w_ * h_))):
                p, q, r, d = v(0, TAU), v(0, TAU), v(0.20, 0.42), v(0.05, 0.10)
                e = np.hypot(X - v(-0.5, 0.5) * w_ - 0.10 * math.sin(t + p), Y - v(-0.5, 0.5) * h_ - 0.10 * math.cos(t + q)) - r * (1 + 0.10 * math.sin(t + p * 2))
                z = np.exp(-(e / d) ** 2) * v(0.55, 1.0)
                hue = np.where(z > D[k], v(0, 1), hue)
                D[k] = np.maximum(D[k], z)
        elif kind == "wax":
            Z = np.zeros_like(X)
            for x, y, r in lamp(rng, w_, h_, 1.0, 1.35, 1.2, -0.05, h_ + 0.05):
                Z += np.exp(np.minimum((r * r - (X + w_ / 2 - x) ** 2 - (Y + h_ / 2 - y) ** 2) / 0.006, 30))
            z = np.log(Z + 1e-9) * 0.006
            D[k] = np.clip(0.10 + np.sqrt(np.clip(z, 0, None)) * 7.5, 0, 1) * (z > -0.004)
            hue = (Y / h_ + 0.5 + 0.25 * np.sin(X * 3)) % 1.0
        elif kind == "waves":
            a, b, p = v(-0.8, 0.8), v(1.6, 3.2), v(0, TAU)
            s = X * math.sin(a) + Y * math.cos(a) + 0.08 * np.sin(X * v(3, 6) + p + t) + 0.05 * np.sin(Y * v(4, 8) - p - t)
            D[k] = np.clip(0.5 + 0.62 * np.sin(TAU * b * s + p + t), 0, 1) ** 1.3
            hue = (s * 1.1 + 0.5) % 1.0
        elif kind == "tunnel":
            r, a = np.hypot(X + 0.04 * math.sin(t), Y + 0.04 * math.cos(t)) + 0.02, np.arctan2(Y, X)
            z = 0.42 * np.log(r) / 0.42
            D[k] = np.clip(0.5 + 0.62 * np.sin(TAU * (1.35 * z - _turn(5) + k / 3) + 3 * a * ch([-1, 1]) * (1 if K > 1 else 1)), 0, 1) * np.clip(r / 0.14, 0, 1)
            hue = (a / TAU + 0.5 * z) % 1.0
        elif kind == "ball":
            if k == 0:
                O = []
                for _ in range(400):
                    r = v(0.13, 0.36)
                    x, y = v(-0.46, 0.46) * w_, v(-0.42, 0.42) * h_
                    if all(math.hypot(x - a, y - b) > (r + c) * 0.98 for a, b, c, _p in O):
                        O.append((x, y, r, v(0, TAU)))
                        if len(O) > 6 * w_ * h_:
                            break
                O.sort(key=lambda q: q[2])
            for i, (x, y, r, p) in enumerate(O):
                x, y = x + 0.02 * math.sin(t + p), y + 0.035 * math.cos(t + p)
                nx_, ny_ = (X - x) / r, (Y - y) / r
                q2 = nx_ ** 2 + ny_ ** 2
                z = np.sqrt(np.clip(1 - q2, 0, 1))
                aa = 0.9 + TAU * k / 3 * (0.35 if K > 1 else 0) + 0.5 * math.sin(t + p)
                lit = np.clip(0.62 * (-nx_ * math.cos(aa) - ny_ * math.sin(aa)) + 0.62 * z, 0, 1)
                val = np.clip(1.04 - lit, 0.06, 1) if not dark else np.clip(0.12 + lit, 0, 1)
                D[k] = np.where(q2 < 1, val, D[k])
                hue = np.where(q2 < 1, (i * 0.381 + 0.18 * ny_) % 1.0, hue)
        elif kind == "leaves":                                                # leaves that sail down and turn
            n = max(5, round(ch([8, 11]) * w_ * h_))
            for i in range(n):
                s, p, a0, q = v(0.17, 0.38), v(0, 1), v(0, TAU), ch([1, 1, 2])
                x = v(-0.52, 0.52) * w_ + 0.07 * math.sin(t + a0)
                span = h_ + 2.4 * s
                y = -span / 2 + ((p + (_turn(10) if anim.t() is not None else 0)) % 1.0) * span
                a = a0 + 0.5 * math.sin(t * q + a0 * 2)
                flat = 0.76 + 0.24 * math.cos(t + a0 * 3)                     # how much of it one sees
                U, V_ = ((X - x) * math.cos(a) + (Y - y) * math.sin(a)) / s, (-(X - x) * math.sin(a) + (Y - y) * math.cos(a)) / s / max(0.25, abs(flat))
                half = 0.46 * np.sqrt(np.clip(1 - U ** 2, 0, 1)) * (1 - 0.35 * U)
                inside = (np.abs(U) < 1) & (np.abs(V_) < half)
                vein = np.maximum(np.exp(-(V_ / 0.055) ** 2), 0.85 * np.exp(-(((U - np.abs(V_) * 0.9) * 4.6 % 1.0 - 0.5) / 0.13) ** 2))
                rim = np.exp(-((half - np.abs(V_)) / 0.07) ** 2)
                z = np.where(inside, np.clip(0.22 + 0.70 * np.maximum(vein, rim), 0, 1), 0)
                if K == 1 or i % 3 == k or rng.random() < 0.18:
                    hue = np.where(inside & (z > 0), (i * 0.381 + U * 0.15 + 0.3 * vein) % 1.0, hue)
                    D[k] = np.where(inside, z, D[k])
        else:
            if k == 0:
                word = word or ch(SIGNW)
                Q = [r for q in _set_words(word, "montserrat_bold", W, H, wide=0.92, room=0.78, tall=2.3, narrow=0.5, broad=1.7) for r in q[0]]
                M0 = _raster(Q, nx * 3, ny * 3, cw / 3, 0) if abs(cw - chh) / cw < 0.06 else _raster([[(int(a * chh / cw), b) for a, b in r] for r in Q], nx * 3, ny * 3, chh / 3, 0)
            sx, sy = 1.7 * math.sin(t + TAU * k / 3), 1.7 * math.cos(t + TAU * k / 3)
            Z = np.roll(np.roll(M0, round(sx * (K > 1)), 1), round(sy * (K > 1)), 0).reshape(ny, 3, nx, 3).mean((1, 3))
            wav = 0.5 + 0.5 * np.sin(X * 5 + Y * 4 + t + k * 2.1)
            D[k] = np.where(Z > 0.45, 0.40 + 0.60 * wav, np.where(Z > 0.1, 0.25, 0.10 * (wav > 0.72)))
            hue = (X * 0.5 + 0.25 * np.sin(Y * 4 + t) + 0.5) % 1.0
    S, area = _signs()
    top = max(area)
    area = np.array(area) / top
    r0 = rng.getrandbits(30)
    J = np.random.default_rng(r0).uniform(-0.055, 0.055, (K, ny, nx))         # neighbours of one tone need not have one sign
    paper = "#050507" if dark else "#FFFFFF" if want == "white" else ch(["#EFEDE4", "#F4F0E6", "#FFFFFF"])
    doc = Doc(W, H, paper)
    doc.layer("Signs")
    s = min(cw, chh) * 0.98
    R = [[] for _ in range(K if not dark else len(inks))]
    for k in range(K):
        d = np.clip(D[k], 0, 1)
        tone = np.clip(d ** 1.15 + J[k] * (d > 0.08), 0, 1)
        pick = np.abs(tone[..., None] - area[None, None]).argmin(-1)
        for j, i in zip(*np.nonzero(d > 0.05)):
            x, y = (i + 0.5) * cw * SC, (j + 0.5) * chh * SC
            to = k if not dark else int(hue[j, i] * len(inks) * 0.9999)
            R[to].extend([(int(x + a * s), int(y + b * s)) for a, b in r] for r in S[pick[j, i]])
    if dark:
        for c, q in zip(inks, R):
            _put(doc, "Signs", q, c)
    else:
        for k in range(1, 8):
            on, off = [R[i] for i in range(3) if k >> i & 1], [R[i] for i in range(3) if not k >> i & 1]
            Q = on[0]
            for z in on[1:]:
                Q = _clip(Q, z, AND) if Q and z else []
            for z in off:
                Q = _clip(Q, z, SUB) if Q else []
            _put(doc, "Signs", Q, _blend(paper, inks, k, "multiply"))
    say = {"rings": "Drifting Rings", "wax": "Lava Blobs", "waves": "Flowing Waves", "tunnel": "Spiral Tunnel", "ball": "Shaded Spheres", "leaves": "Falling Leaves", "word": word.title()}[kind]
    title = f"{say} Made Of Tiny Symbols, {nm} {'Glowing On Black' if dark else 'Overprint'}, Generative Halftone Of Dots, Rings, Crosses And Squares, Modern Digital Art Print"
    inf = _out("tiny_signs", f"{say} In Tiny Symbols", title, [f"{say} Symbol Mosaic", "Tiny Symbol Halftone", "Generative Icon Pattern"], "A picture made of hundreds of small signs.",
               ["symbols", "halftone", "mosaic", "generative", "pattern", "dots", "digital", "print", "overprint", "cmyk", "texture", "modern", "glyph", say.lower()], inks[:3], paper)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- masses of height lines
CON = [("Specimen", "#E6E1D2", ["#14120F", "#4A9A2A", "#C81F9A", "#6A5A2A", "#1F8AB8", "#2A9A7A"]), ("White", "#FFFFFF", ["#101014", "#E8322E", "#2B3BFF", "#0F9A6A", "#FF8A1E"]), ("Night", "#07070C", ["#FFFFFF", "#4AF0B0", "#FF5AC0", "#FFD24A", "#4A9AFF"]), ("Deep Blue", "#0A1036", ["#F4F0E0", "#FF6A4A", "#5AD8FF", "#FFD24A"]), ("Blush", "#FBDCD0", ["#7A0F3A", "#E8432E", "#2A2A7A", "#0F6A5A"])]


def height_blobs(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    P = [q for q in CON if (luminance(q[1]) < 0.03 if want == "dark" else luminance(q[1]) > 0.7 if want in ("white", "light") else True)] or CON
    nm, bg, C = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    step = max(m / 210, math.sqrt(W * H / (62000 if anim.t() is None else 42000)))
    cols, rows = math.ceil(W / step) + 9, math.ceil(H / step) + 9
    Y, X = np.mgrid[0:rows, 0:cols].astype(float)
    X, Y = ((X - 4) * step - W / 2) / m, ((Y - 4) * step - H / 2) / m
    w_, h_ = W / m, H / m
    t = TAU * _turn(12)
    doc = Doc(W, H, bg)
    lw = m * 0.0019
    n_lines = ch([16, 20, 24])
    for part in range(2):                                                     # one mass behind, one in front; both are seen through one another
        layer = ("Behind", "Front")[part]
        doc.layer(layer)
        n = max(3, round((5.5 if part else 3.5) * (w_ * h_) ** 0.8))
        B = []
        for i in range(n):
            r = v(0.10, 0.21) if part else v(0.09, 0.17)
            x, y = v(-0.42, 0.42) * w_, v(-0.40, 0.40) * h_
            p, q, a, b = v(0, TAU), v(0, TAU), v(0.05, 0.14), v(0.05, 0.14)
            B.append((x + a * math.sin(t + p) + 0.03 * math.sin(2 * t + q), y + b * math.cos(t + q) + 0.03 * math.sin(2 * t + p), r * (1 + 0.08 * math.sin(t + p + q)), ch(C)))
        D2 = np.stack([(X - x) ** 2 + (Y - y) ** 2 for x, y, r, c in B])
        R = np.array([q[2] for q in B])[:, None, None]
        k = 0.045
        d = np.sqrt(D2) - R
        F = k * np.log(np.exp(-np.clip(d / k, -40, 40)).sum(0))              # how deep inside
        near = d.argmin(0)
        top = float(F.max())
        F = _blur(F, 1)
        depth = max(0.10, 0.92 * top)
        for i in range(n_lines):
            z = (i + 0.02) / n_lines                                          # equal steps of height on a round body: the lines crowd at its edge
            lv = depth * (1 - math.sqrt(max(0.0, 1 - z * z)))
            for r in _areas(F, lv, step, -4 * step, -4 * step):
                if len(r) < 9:
                    continue
                pts = [(a / SC, b / SC) for a, b in r]
                J = np.clip(np.round(np.array([q[1] for q in pts]) / step + 4), 0, rows - 1).astype(int)
                I = np.clip(np.round(np.array([q[0] for q in pts]) / step + 4), 0, cols - 1).astype(int)
                who = [B[q][3] for q in near[J, I]]
                pts = [((pts[q - 1][0] + 2 * pts[q][0] + pts[(q + 1) % len(pts)][0]) / 4, (pts[q - 1][1] + 2 * pts[q][1] + pts[(q + 1) % len(pts)][1]) / 4) for q in range(len(pts))]
                cut = [q for q in range(len(who)) if who[q] != who[q - 1]]
                wd = lw * (1.55 if i == 0 else 1.0) * (0.75 if not part else 1.0)
                if not cut:
                    doc.add(layer, Shape(polygon(pts), stroke=who[0], width=wd))
                    continue
                for a, b in zip(cut, cut[1:] + [cut[0] + len(pts)]):
                    doc.add(layer, Shape(polygon([pts[q % len(pts)] for q in range(a, b + 1)], closed=False), stroke=who[a % len(pts)], width=wd))
    title = f"Contour Line Blobs, Topographic 3D Metaballs In Thin Colored Lines, {nm} Colors, Minimal Generative Line Art, Organic Scientific Drawing Background"
    inf = _out("height_blobs", f"{nm} Contour Blobs", title, [f"{nm} Contour Line Blobs", "Topographic Metaballs", "Generative Line Forms"], "Soft masses drawn in height lines that merge and part.",
               ["contour", "topographic", "lines", "blob", "metaball", "line art", "generative", "minimal", "organic", "cells", "science", "3d", "wireframe", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- hatching that flies apart
def _capsule(a, b, wa, wb):
    dx, dy = b[0] - a[0], b[1] - a[1]
    an = math.atan2(dy, dx)
    P = [(a[0] + wa * math.cos(an + math.pi / 2 + math.pi * i / 6), a[1] + wa * math.sin(an + math.pi / 2 + math.pi * i / 6)) for i in range(7)]
    return P + [(b[0] + wb * math.cos(an - math.pi / 2 + math.pi * i / 6), b[1] + wb * math.sin(an - math.pi / 2 + math.pi * i / 6)) for i in range(7)]


def hatch_burst(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    nm, inks = ch(INKSETS)
    paper = "#FFFFFF" if want == "white" or rng.random() < 0.5 else "#F7F3EA"
    t = TAU * _turn(14)
    turn, tip = v(0, TAU) + 0.55 * math.sin(t), v(0.35, 0.75) + 0.16 * math.cos(t)
    pulse = 0.5 - 0.5 * math.cos(t) if anim.t() is not None else v(0.2, 0.9)
    ca, sa, cb, sb = math.cos(turn), math.sin(turn), math.cos(tip), math.sin(tip)
    sx, sy = (W / m) ** 0.85, (H / m) ** 0.85

    def eye(p):
        x, y, z = p
        x, z = x * ca - z * sa, x * sa + z * ca
        y, z = y * cb - z * sb, y * sb + z * cb
        k = 2.6 / max(0.7, 2.6 + z)
        return W / 2 + x * k * m * 0.66 * sx, H / 2 + y * k * m * 0.66 * sy, k
    R = [[], [], []]
    n = ch([9, 11, 13])
    for b in range(n):                                                        # boxes round the middle: every side is hatched its own way, and some of the hatching flies off
        far = v(0.0, 0.62)
        a, e = v(0, TAU), v(-0.9, 0.9)
        c = np.array([far * math.cos(a) * math.cos(e), far * math.sin(e) * 0.9, far * math.sin(a) * math.cos(e)])
        s = np.array([v(0.10, 0.36), v(0.10, 0.36), v(0.10, 0.36)])
        for side in rng.sample(range(6), ch([2, 3, 4])):
            ax, sg = side // 2, 1 if side % 2 else -1
            u, w = [(1, 2), (0, 2), (0, 1)][ax] if rng.random() < 0.5 else [(2, 1), (2, 0), (1, 0)][ax]
            ink, cnt = rng.randrange(3), ch([7, 9, 12, 16, 22])
            wd, dash = ch([0.0016, 0.0028, 0.0050, 0.0085, 0.0120]), ch([0, 0, 0, 2, 4, 7])
            wd = min(wd, 0.66 * s[u] * 0.62 / cnt)                            # never so broad that the hatching closes up
            fly, lag = v(0.0, 0.7) if rng.random() < 0.55 else 0.0, v(0.4, 1.0)
            slant, fan = v(-0.5, 0.5) if rng.random() < 0.4 else 0.0, v(0.2, 1.7) if rng.random() < 0.35 else 1.0
            out = np.zeros(3)
            out[ax] = sg
            push = out * (0.05 + 0.16 * pulse * lag)
            for i in range(cnt):
                f = 2 * (i + 0.5) / cnt - 1
                p, q = c.copy(), c.copy()
                p[ax] += sg * s[ax]
                q[ax] += sg * s[ax]
                p[u] += f * s[u]
                q[u] += (f * fan + slant) * s[u]
                p[w] -= s[w]
                q[w] += s[w]
                p, q = p + push, q + push
                q = q + (q - p) * fly * (0.6 + 1.9 * pulse) + out * fly * 0.25
                parts = [(0.0, 1.0)] if not dash else [((j + 0.12) / dash, (j + 0.72) / dash) for j in range(dash)]
                for g0, g1 in parts:
                    A, B = eye(p + (q - p) * g0), eye(p + (q - p) * g1)
                    if math.hypot(A[0] - B[0], A[1] - B[1]) > m * 0.002:
                        thin = 1 - 0.75 * min(1, fly * 1.6)
                        R[ink].append(_capsule(A, B, max(0.35, wd * m * A[2]), max(0.35, wd * m * B[2] * thin)))
    page = _page(W, H)
    R = [_clip(_union(_polys([q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1] for q in r])), page, AND) for r in R]
    doc = Doc(W, H, paper)
    doc.layer("Inks")
    for k in range(1, 8):
        on, off = [R[i] for i in range(3) if k >> i & 1], [R[i] for i in range(3) if not k >> i & 1]
        Q = on[0]
        for z in on[1:]:
            Q = _clip(Q, z, AND) if Q and z else []
        for z in off:
            Q = _clip(Q, z, SUB) if Q else []
        _put(doc, "Inks", Q, _blend(paper, inks, k, "multiply"))
    title = f"Exploding Hatched Boxes In {nm} Inks, Overprinted Line Hatching, Deconstructed 3D Geometry, Experimental Architecture Drawing, Modern Abstract Print"
    inf = _out("hatch_burst", f"{nm} Hatch Burst", title, [f"{nm} Hatched Explosion", "Deconstructed Line Geometry", "Overprint Hatching Art"], "Boxes of coloured hatching that fly apart and come together.",
               ["hatching", "lines", "overprint", "cmyk", "explosion", "architecture", "deconstructed", "geometric", "3d", "experimental", "modern", "riso", "drawing"], inks[:3], paper)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- a map of ornaments
def _rosette(rng, r):
    """An ornament round (0, 0): [(rings, number of a colour, filled, breadth of the line)]."""
    ch, v = rng.choice, rng.uniform
    n, out = ch([4, 4, 5, 8]), []
    a0 = ch([0, math.pi / n])
    poly = lambda q, k, a=0.0: [(q * math.cos(TAU * i / k + a), q * math.sin(TAU * i / k + a)) for i in range(k)]
    star = lambda q, w, k, a=0.0: [((q if i % 2 == 0 else w) * math.cos(math.pi * i / k + a), (q if i % 2 == 0 else w) * math.sin(math.pi * i / k + a)) for i in range(2 * k)]
    c = rng.sample(range(4), 4)
    if c[1] == 3 and rng.random() < 0.9:                                      # stars and rays never in the darkest colour
        c[0], c[1] = c[1], c[0]
    if rng.random() < 0.75:
        out.append(([ch([_ringp(r, 40), poly(r, 4, math.pi / 4), poly(r, 8, math.pi / 8), star(r, r * v(0.72, 0.86), n * 2)])], c[0], rng.random() < 0.30, 0.05))
    kind = ch(["dots", "petals", "star", "bars", "squares"])
    q = r * v(0.60, 0.74)
    if kind == "dots":
        out.append(([_ringp(r * 0.12, 14, q * math.cos(TAU * i / n + a0), q * math.sin(TAU * i / n + a0)) for i in range(n)], c[1], True, 0))
    elif kind == "petals":
        out.append(([[(x * math.cos(b) - y * math.sin(b), x * math.sin(b) + y * math.cos(b)) for x, y in ((q * (0.55 + 0.42 * math.cos(TAU * j / 16)), q * 0.20 * math.sin(TAU * j / 16)) for j in range(16))] for b in (TAU * i / n + a0 for i in range(n))], c[1], rng.random() < 0.6, 0.05))
    elif kind == "star":
        out.append(([star(q, q * v(0.35, 0.6), n, a0)], c[1], rng.random() < 0.6, 0.05))
    elif kind == "bars":
        out.append(([[(x * math.cos(b) - y * math.sin(b), x * math.sin(b) + y * math.cos(b)) for x, y in ((q * 0.55, -r * 0.05), (q * 1.1, -r * 0.05), (q * 1.1, r * 0.05), (q * 0.55, r * 0.05))] for b in (TAU * i / (n * 2) for i in range(n * 2))], c[1], True, 0))
    else:
        out.append(([[(x + r * 0.13 * a, y + r * 0.13 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y in ((q * math.cos(TAU * i / n + a0), q * math.sin(TAU * i / n + a0)) for i in range(n))], c[1], True, 0))
    out.append(([ch([_ringp(r * 0.30, 26), poly(r * 0.32, 4, 0), poly(r * 0.32, 4, math.pi / 4)])], c[2], rng.random() < 0.45, 0.06))
    if rng.random() < 0.7:
        out.append(([_ringp(r * 0.12, 14)], c[3], True, 0))
    return out


MAPS = [("CMYK", "#FFFFFF", ["#00AEEF", "#EC008C", "#F2D800", "#101014"]), ("CMYK", "#FFFFFF", ["#00AEEF", "#EC008C", "#F2D800", "#101014"]), ("Blueprint", "#0F2A8A", ["#FFFFFF", "#8AD0FF", "#FFD24A", "#FF8AB0"]), ("Night", "#08080E", ["#4AF0D0", "#FF4AA0", "#FFE04A", "#F4F0E6"]), ("Clay", "#F4E6D4", ["#C8432A", "#1F4A5A", "#E8A02A", "#2A1A14"]), ("Mint", "#E4F6EC", ["#0F7A6A", "#FF5A4A", "#2A3A8A", "#F2B02A"])]


def node_map(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    P = [q for q in MAPS if (luminance(q[1]) < 0.03 if want == "dark" else luminance(q[1]) > 0.7 if want in ("white", "light") else True)] or MAPS
    nm, bg, C = ch(P)
    t = TAU * _turn(16)
    a = ch([math.pi / 4, math.pi / 4, math.pi / 6, 0.0, v(0, 1.5)])
    flat = ch([0.5, 0.577, 0.62, 0.75]) if a else 1.0
    u = m / ch([13, 16, 19])
    zoom = 1 + 0.05 * math.sin(t)
    da = a + 0.05 * math.sin(t)
    ox, oy = 0.5 * u * math.sin(t), 0.35 * u * math.cos(t)

    def at(x, y):
        x, y = x * u, y * u
        return W / 2 + ((x * math.cos(da) - y * math.sin(da)) + ox) * zoom, H / 2 + ((x * math.sin(da) + y * math.cos(da)) * flat + oy) * zoom

    def rest(x, y):                                                           # the same at rest: what is on the page must not change while it sways
        x, y = x * u, y * u
        return W / 2 + x * math.cos(a) - y * math.sin(a), H / 2 + (x * math.sin(a) + y * math.cos(a)) * flat
    n = math.ceil(math.hypot(W, H / flat) / u / 2) + 2
    on = lambda p, k=1.5: -k * u < p[0] < W + k * u and -k * u < p[1] < H + k * u
    free, N = {(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)}, []
    spots = sorted(q for q in free if on(rest(*q), 2.5))
    rng.shuffle(spots)
    for size, share in ((3, 0.035), (2, 0.06), (1, 0.32)):                    # large ornaments first, small ones between them
        k = round(len(spots) * share)
        for i, j in spots:
            if not k:
                break
            need = {(i + p, j + q) for p in range(size) for q in range(size)}
            if need <= free:
                free -= need
                N.append((i + (size - 1) / 2, j + (size - 1) / 2, size * 0.42 if size > 1 else v(0.17, 0.34)))
                k -= 1
    doc = Doc(W, H, bg)
    for q in ("Lines", "Pulses", "Ornaments"):
        doc.layer(q)
    lw = m * 0.0017
    near = lambda p, k: sorted((q for q in N if q is not p), key=lambda q: abs(q[0] - p[0]) + abs(q[1] - p[1]) + 0.01 * q[2])[:k]
    seen = set()
    for p in N:
        for q in rng.sample(near(p, 7), ch([1, 2, 2, 3])):                    # along the net, with one corner or two
            key = tuple(sorted((p[:2], q[:2])))
            if key in seen:
                continue
            seen.add(key)
            c = ch(C)
            if rng.random() < 0.5:
                L = [p[:2], (q[0], p[1]), q[:2]]
            else:
                x = (p[0] + q[0]) / 2
                L = [p[:2], (x, p[1]), (x, q[1]), q[:2]]
            pts = [at(*z) for z in L]
            if not any(on(rest(*z), 2.0) for z in L):
                continue
            doc.add("Lines", Shape(polygon(pts, closed=False), stroke=c, width=lw * ch([1, 1, 1, 1.8])))
            if rng.random() < 0.5:                                            # something runs along it
                f = (v(0, 1) + _turn(5) * ch([1, 1, 2])) % 1.0
                ln = [math.hypot(b[0] - a_[0], b[1] - a_[1]) for a_, b in zip(L, L[1:])]
                s = f * sum(ln)
                for (a_, b), z in zip(zip(L, L[1:]), ln):
                    if s <= z and z > 0:
                        e = at(a_[0] + (b[0] - a_[0]) * s / z, a_[1] + (b[1] - a_[1]) * s / z)
                        doc.add("Pulses", Shape(circle(e[0], e[1], u * 0.075), fill=c))
                        break
                    s -= z
    for x, y, r in sorted(N, key=lambda q: q[2]):
        J = _rosette(rng, r)
        spin = 0.0
        if r > 0.6:
            spin = TAU / 8 * math.sin(t + v(0, TAU)) * 0.8
        if not on(rest(x, y), 2.5):
            continue
        cs, sn = math.cos(spin), math.sin(spin)
        put = lambda R, k=1.0: [[at(x + (p * cs - q * sn) * k, y + (p * sn + q * cs) * k) for p, q in z] for z in R]
        back = put([_ringp(r * 1.12, 36)])
        doc.add("Ornaments", Shape(polygon(back[0]), fill=bg))                # lines end at its edge
        for R, c, full, wd in J:
            for z in put(R):
                doc.add("Ornaments", Shape(polygon(z), fill=C[c]) if full else Shape(polygon(z), fill=None, stroke=C[c], width=max(lw, wd * r * u * 0.9)))
    title = f"Isometric Map Of Geometric Ornaments Connected By Fine Lines, {nm} Colors, Abstract Network Diagram, Generative Circuit Pattern, Modern Vector Art"
    inf = _out("node_map", f"{nm} Ornament Network", title, [f"{nm} Ornament Network", "Isometric Symbol Map", "Generative Circuit Art"], "Ornaments on a slanted net, joined by lines along which points travel.",
               ["network", "nodes", "map", "circuit", "isometric", "ornament", "lines", "diagram", "generative", "connection", "data", "technology", "geometric", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- a cloth of points
CLOTHS = [("Ultraviolet", "#07071A", ["#141A5A", "#2A1FB8", "#5A2BF0", "#8A4AFF", "#C88AFF", "#FFE0FF"]), ("Deep Sea", "#020A14", ["#06304A", "#0A5A7A", "#0FA0A8", "#3CE0C8", "#A8FFE8", "#FFFFFF"]), ("Ember", "#0C0406", ["#4A0A14", "#9A1420", "#E8401E", "#FF8A2E", "#FFCF6A", "#FFF8E0"]), ("Acid", "#050A04", ["#0F3A14", "#1F7A1E", "#5AC82A", "#B8F03C", "#F0FF9A", "#FFFFFF"]),
          ("Paper", "#F4F0E6", ["#C8C0B0", "#9A92A0", "#5A5A9A", "#2A2FB8", "#1A1470", "#0A0626"]), ("Rose", "#FFF0F0", ["#FFC0C8", "#FF8AA8", "#F0508A", "#C01F7A", "#7A0F5A", "#2A0428"]), ("Silver", "#08080A", ["#2A2A30", "#5A5A66", "#8E8E9C", "#C0C0CC", "#E8E8F0", "#FFFFFF"])]


def dot_cloth(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    P = [q for q in CLOTHS if (luminance(q[1]) < 0.03 if want == "dark" else luminance(q[1]) > 0.7 if want in ("white", "light") else True)] or CLOTHS
    nm, bg, C = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    t = TAU * _turn(14)
    pitch = math.sqrt(W * H / ch([8500, 10500, 12500]))
    nx, ny = math.ceil(W * 1.5 / pitch), math.ceil(H * 1.5 / pitch)
    U, V = np.meshgrid((np.arange(nx) - nx / 2 + 0.5) * pitch / m, (np.arange(ny) - ny / 2 + 0.5) * pitch / m)
    a0 = v(-0.5, 0.5)
    U, V = U * math.cos(a0) - V * math.sin(a0), U * math.sin(a0) + V * math.cos(a0)
    X, Y, Z = U.copy(), V.copy(), np.zeros_like(U)
    for q in range(6):                                                        # folds: the cloth is gathered along slow waves, it rises and slides together
        a, f, h = v(0, TAU), v(0.55, 1.5) * (1 + 0.25 * q), v(0.055, 0.11) / (1 + 0.18 * q)
        p = TAU * f * (X * math.cos(a) + Y * math.sin(a)) + v(0, TAU) + t * ch([-1, 1]) + 0.6 * np.sin(1.7 * X * math.sin(a) - 1.7 * Y * math.cos(a) + v(0, TAU))
        X = X - h * math.cos(a) * np.cos(p)
        Y = Y - h * math.sin(a) * np.cos(p)
        Z = Z + h * 1.4 * np.sin(p)
    k = 1 / (1 - 0.32 * Z)
    x, y = W / 2 + X * k * m, H / 2 + (Y * k - 0.18 * Z) * m
    gy = [np.gradient(q) for q in (X, Y, Z)]
    xu, yu, zu = (g[1] for g in gy)
    xv, yv, zv = (g[0] for g in gy)
    thick = np.abs(xu * yv - xv * yu) / (pitch / m) ** 2                      # where the points crowd it is a fold: bright
    tone = np.clip(0.26 + 0.52 * np.exp(-thick * 1.7) + 1.05 * Z, 0, 0.999)
    size = pitch * np.clip(0.20 + 0.15 * tone + 0.45 * Z, 0.10, 0.36)
    N = 14
    ramp = [C[0] if i == 0 else mix(C[min(len(C) - 2, int(i / (N - 1) * (len(C) - 1)))], C[min(len(C) - 1, int(i / (N - 1) * (len(C) - 1)) + 1)], i / (N - 1) * (len(C) - 1) % 1.0) for i in range(N)]
    doc = Doc(W, H, bg)
    doc.layer("Points")
    band = (tone * N).astype(int)
    round_ = ch([True, True, False])
    # each point lies on the cloth: it is squeezed and turned as the cloth is
    un, vn = np.hypot(xu, yu) + 1e-9, np.hypot(xv, yv) + 1e-9
    su, sv = np.clip(un / (pitch / m), 0.35, 1.15), np.clip(vn / (pitch / m), 0.35, 1.15)
    n = 8 if round_ else 4
    ring = [(math.cos(TAU * (i + (0 if round_ else 0.5)) / n), math.sin(TAU * (i + (0 if round_ else 0.5)) / n)) for i in range(n)]
    show = (x > -pitch) & (x < W + pitch) & (y > -pitch) & (y < H + pitch)
    Q = [[] for _ in range(N)]
    for j, i in zip(*np.nonzero(show)):
        s, px, py = size[j, i], x[j, i], y[j, i]
        ax, ay, bx, by = xu[j, i] / un[j, i] * su[j, i] * s, yu[j, i] / un[j, i] * su[j, i] * s, xv[j, i] / vn[j, i] * sv[j, i] * s, yv[j, i] / vn[j, i] * sv[j, i] * s
        Q[band[j, i]].append([(int((px + p * ax + q * bx) * SC), int((py + p * ay + q * by) * SC)) for p, q in ring])
    for i, R in enumerate(Q):
        if R:
            doc.add("Points", Shape(_path(R), fill=ramp[i]))
    title = f"Waving Cloth Of Thousands Of Glowing Points, {nm} Colors, Digital Particle Wave, Flowing Data Fabric, Futuristic Technology Background"
    inf = _out("dot_cloth", f"{nm} Point Cloth", title, [f"{nm} Particle Wave", "Flowing Dot Fabric", "Digital Point Landscape"], "Thousands of points on a cloth that folds and waves.",
               ["particles", "dots", "wave", "cloth", "fabric", "data", "technology", "digital", "flow", "3d", "mesh", "futuristic", "points", nm.lower()], C[1:4], bg)
    inf["own_page"] = True
    return doc, inf


def _path(R):
    from .overprint import _to_path
    return _to_path(R)


# ---------------------------------------------------------------- halftone discs in rings
DISC = [("Print", "#FFFFFF", ["#E8322E", "#2A1FA0", "#FFE600", "#EC1F9A", "#101014", "#2AA8E8", "#1FA83A"]), ("Print", "#FFFFFF", ["#E8322E", "#2A1FA0", "#FFE600", "#EC1F9A", "#101014", "#2AA8E8", "#1FA83A"]), ("Primary", "#F6F0E2", ["#E03A2A", "#1F3BB8", "#F2B81F", "#14120F"]), ("Mono", "#FFFFFF", ["#101014"]), ("Neon", "#08080E", ["#FF3CA0", "#3CE0FF", "#FFE04A", "#8A5BFF", "#4AF08A"]), ("Sorbet", "#FFF2E6", ["#FF6A5A", "#FFB03A", "#8A5BD8", "#FF8AB8", "#3AB8A0"])]


def dot_clusters(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    P = [q for q in DISC if (luminance(q[1]) < 0.03 if want == "dark" else luminance(q[1]) > 0.7 if want in ("white", "light") else True)] or DISC
    nm, bg, C = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    t = TAU * _turn(10)
    lay = ch(["grid", "grid", "grid", "one", "few"])
    k = {"grid": ch([3, 4, 5]), "few": 2, "one": 1}[lay]
    nx, ny = max(1, round(W / m * k)), max(1, round(H / m * k))
    if lay == "one":
        nx = ny = 1
    cw, chh = W / nx, H / ny
    s = min(cw, chh)
    doc = Doc(W, H, bg)
    doc.layer("Dots")
    R = {c: [] for c in C}
    page = _page(W, H)
    pitch = max(s / {1: 90, 2: 54, 3: 40, 4: 34, 5: 30}[k], math.sqrt(W * H / 30000))
    f1, f2, p1, p2 = v(1.3, 2.6), v(1.3, 2.6), v(0, TAU), v(0, TAU)
    wave0, dirs = v(0, TAU), v(0, TAU)
    lines = rng.random() < 0.25                                               # lines in place of dots
    for j in range(ny):
        for i in range(nx):
            cx, cy = (i + 0.5) * cw, (j + 0.5) * chh
            c, n, p = ch(C), ch([1, 3, 3, 4, 5, 5, 6]), v(0, 1)
            a = t + wave0 + 2.2 * ((i + 0.5) / nx * math.cos(dirs) + (j + 0.5) / ny * math.sin(dirs)) + p * 0.8
            open_ = 0.5 + 0.5 * math.sin(a)                                   # it opens like a flower and closes again
            if anim.t() is None:
                open_ = v(0.35, 1.0)
            open_ = open_ * open_ * (3 - 2 * open_)
            if n == 1:
                O = [(cx, cy, s * (0.16 + 0.26 * open_))]
            else:
                rr = s * (0.44 - 0.12 * open_) * (1.0 if n < 5 else 0.62 + 0.10 * open_) * (0.62 if n < 5 else 0.66)
                far = (s * 0.455 - rr) * (0.18 + 0.82 * open_)
                an = -math.pi / 2 + p * TAU / n * 0 + 0.5 * math.sin(t) * (1 if (i + j) % 2 else -1)
                O = [(cx + far * math.cos(an + TAU * q / n), cy + far * math.sin(an + TAU * q / n), rr) for q in range(n)]
            x0, x1, y0, y1 = min(q[0] - q[2] for q in O), max(q[0] + q[2] for q in O), min(q[1] - q[2] for q in O), max(q[1] + q[2] for q in O)
            th = [math.radians(z) for z in (45, 15, 75, 30)][C.index(c) % 4]
            ct, st = math.cos(th), math.sin(th)
            rad = math.hypot(x1 - x0, y1 - y0) / 2 + pitch
            mx, my, q = (x0 + x1) / 2, (y0 + y1) / 2, math.ceil(rad / pitch)
            I, J = np.meshgrid(np.arange(-q, q + 1), np.arange(-q, q + 1))
            gx, gy = mx + (I * ct - J * st) * pitch, my + (I * st + J * ct) * pitch
            d = np.min([np.hypot(gx - a_, gy - b_) - r_ for a_, b_, r_ in O], 0)
            tone = 0.60 + 0.34 * np.sin(f1 * TAU * gx / m + 1.4 * np.sin(f2 * TAU * gy / m + p2 + t) + p1 + p * 6 + t)
            keep = d < pitch * 0.55
            if lines:
                E = _union(_polys([_ringp(r_, 60, a_, b_) for a_, b_, r_ in O]))
                Q = []
                for row in range(I.shape[0]):
                    w_ = np.clip(0.10 + 0.36 * tone[row], 0.08, 0.46) * pitch
                    up, dn = [(gx[row, z] + st * w_[z], gy[row, z] - ct * w_[z]) for z in range(len(w_))], [(gx[row, z] - st * w_[z], gy[row, z] + ct * w_[z]) for z in range(len(w_))][::-1]
                    Q.append(up + dn)
                R[c].extend(_clip(_polys(Q), E, AND))
                continue
            Q = []
            for gx_, gy_, z in zip(gx[keep], gy[keep], tone[keep]):
                Q.append([(int((gx_ + a_) * SC), int((gy_ + b_) * SC)) for a_, b_ in _dot(round(pitch * math.sqrt(max(0.05, z) / math.pi) * 1.06, 2))])
            R[c].extend(_clip(Q, _union(_polys([_ringp(r_, 72, a_, b_) for a_, b_, r_ in O])), AND))
    for c, Q in R.items():
        if Q:
            _put(doc, "Dots", _clip(Q, page, AND) if lay == "one" else Q, c)
    title = f"Halftone Dot Clusters, Rings Of Circles In {nm} Colors, Screen Print Dots, Geometric Pop Art Pattern, Modern Generative Poster"
    inf = _out("dot_clusters", f"{nm} Halftone Clusters", title, [f"{nm} Halftone Circles", "Dot Cluster Pattern", "Screen Print Geometry"], "Rings of halftone discs that open and close.",
               ["halftone", "dots", "circles", "cluster", "screen print", "pop art", "pattern", "geometric", "cmyk", "modern", "poster", "print", nm.lower()], (C * 3)[:3], bg)
    inf["own_page"] = True
    return doc, inf


@lru_cache(maxsize=4000)
def _dot(r):
    n = 8 if r < 3 else 12 if r < 7 else 20
    return tuple((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n))


STYLES = {"lava_neon": "Neon lava lamps in the dark", "tiny_signs": "Pictures made of tiny symbols (type a word)", "height_blobs": "Blobs in contour lines", "hatch_burst": "Exploding hatched boxes", "node_map": "Ornament network map", "dot_cloth": "Waving cloth of points", "dot_clusters": "Halftone circle clusters"}
GENERATORS = {"lava_neon": lava_neon, "tiny_signs": tiny_signs, "height_blobs": height_blobs, "hatch_burst": hatch_burst, "node_map": node_map, "dot_cloth": dot_cloth, "dot_clusters": dot_clusters}
