"""More from the soft blobs (own designs):
  blob_folk     - blob creatures with old cartoon eyes, hose arms and shoes, all in pixels
  blob_type     - blown up, melted or lumpy 3D letters
  blob_poster   - brutalist posters with one big dithered blob
  lava_flow     - a lava lamp: blobs that stretch, split and drip
  mirror_blobs  - chrome that mirrors a horizon, or glass that bends the pattern behind it"""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import wordbank as _wb
from . import anim, clay, params, picks
from .core import Doc, luminance, mix
from .geoart import _out
from .geoart5 import _letter
from .geoart61 import INK, SHEEN, SOFT, _balls, _light, _march, _pixels, _soft
from .overprint import SC
from .retro3d import BAYER

TAU = math.tau


def _ramp(c):
    return [mix(mix(c, "#2A0F5C", 0.62), "#000000", 0.12), mix(c, "#4A1470", 0.26), c, mix(c, "#FFFFFF", 0.42), mix(c, "#FFFFFF", 0.92)]


class Grid:
    """A page of pixels: every pixel knows its colour ramp and how light it is; the dither comes last."""

    def __init__(g, W, H, bg, fine, most=150000):
        g.W, g.H, g.bg = W, H, bg
        g.px = max(min(W, H) / fine, math.sqrt(W * H / most))
        g.cols, g.rows = math.ceil(W / g.px), math.ceil(H / g.px)
        g.m = min(g.cols, g.rows)
        g.R = np.zeros((g.rows, g.cols), int)                                 # 0: bare page
        g.V = np.ones((g.rows, g.cols))
        g.ramps, g.known = [[mix(bg, "#120A30", 0.45), mix(bg, "#1B1436", 0.24), bg]], {}

    def ramp(g, cols):
        k = tuple(cols)
        if k not in g.known:
            g.known[k] = len(g.ramps)
            g.ramps.append(list(cols))
        return g.known[k]

    def cut(g, a, x0, y0):
        h, w = a.shape[-2:]
        u0, u1, w0, w1 = max(0, x0), min(g.cols, x0 + w), max(0, y0), min(g.rows, y0 + h)
        if u0 >= u1 or w0 >= w1:
            return None
        return (slice(w0, w1), slice(u0, u1)), (slice(w0 - y0, w1 - y0), slice(u0 - x0, u1 - x0))

    def put(g, M, x0, y0, ramp, val=None):
        q = g.cut(M, x0, y0)
        if q:
            on = M[q[1]]
            g.R[q[0]][on] = g.ramp(ramp)
            g.V[q[0]][on] = 1.0 if val is None else val[q[1]][on]

    def dim(g, a, x0, y0, k=0.55, floor=None):
        """A soft shadow over all that is there already."""
        q = g.cut(a, x0, y0)
        if q:
            s = 1 - a[q[1]] * k
            g.V[q[0]] *= s if floor is None else np.where(g.R[q[0]] == 0, s, 1)

    def cast(g, M, x0, y0, dx, dy, b, k=0.55):
        pad = 3 * b + 2
        s = np.clip((_soft(np.pad(M.astype(float), pad), b) - 0.14) / 0.86, 0, 1)
        g.dim(s, x0 + round(dx) - pad, y0 + round(dy) - pad, k)

    def draw(g, rings, c, val=None, line=None):
        """A flat shape, its edge cleaned at three times the size. rings: polygons, the later ones cut out of the first."""
        xs, ys = [p[0] for r in rings for p in r], [p[1] for r in rings for p in r]
        x0, y0 = math.floor(min(xs)) - 1, math.floor(min(ys)) - 1
        w, h = math.ceil(max(xs)) + 2 - x0, math.ceil(max(ys)) + 2 - y0
        im = Image.new("L", (w * 3, h * 3), 0)
        d = ImageDraw.Draw(im)
        for i, r in enumerate(rings):
            d.polygon([((x - x0) * 3, (y - y0) * 3) for x, y in r], fill=0 if i else 255)
        M = np.asarray(im.reduce(3)) > 127
        if line:
            L = _fat(np.pad(M, 3), line)
            g.put(L, x0 - 3, y0 - 3, [INKY] * 2)
        g.put(M, x0, y0, c if isinstance(c, (list, tuple)) else [c] * 2, val(M, x0, y0) if val else None)
        return M, x0, y0

    def rope(g, P, w, c, line=None):
        L = _bez(P)
        R = []
        for i, (x, y) in enumerate(L):
            a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            R.append((x - (b[1] - a[1]) / d * w / 2, y + (b[0] - a[0]) / d * w / 2, x + (b[1] - a[1]) / d * w / 2, y - (b[0] - a[0]) / d * w / 2))
        g.draw([[(a, b) for a, b, _, _ in R] + [(a, b) for _, _, a, b in R[::-1]]], c, None, line)

    def finish(g, doc, layer="Pixels"):
        idx, pal = g.numbers()
        _pixels(doc, layer, idx, g.px, pal, g.W, g.H)

    def numbers(g):
        """The colour of every pixel, as a number, and the colours."""
        th = np.tile(BAYER, (g.rows // 8 + 2, g.cols // 8 + 2))[:g.rows, :g.cols]
        pal, idx = [None], np.zeros((g.rows, g.cols), int)
        for i, ramp in enumerate(g.ramps):
            on = g.R == i
            if on.any():
                q = np.clip(np.floor(g.V * (len(ramp) - 1) + th * 0.998), 0, len(ramp) - 1).astype(int)
                idx[on] = q[on] + len(pal)
                pal += ramp
            if i == 0:
                bare = len(pal) - 1 if on.any() else -1
        idx[idx == bare] = 0
        seen = {}                                                             # one colour, one number: longer runs
        fix = np.array([0] + [seen.setdefault(c, i) for i, c in enumerate(pal) if i])
        return fix[idx], pal


INKY = "#1B1424"


def _bez(P, n=26):
    if len(P) == 2:
        return [(P[0][0] + (P[1][0] - P[0][0]) * i / n, P[0][1] + (P[1][1] - P[0][1]) * i / n) for i in range(n + 1)]
    (a, b), (c, d), (e, f) = P[0], P[1], P[2]
    return [((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * e, (1 - t) ** 2 * b + 2 * t * (1 - t) * d + t * t * f) for t in (i / n for i in range(n + 1))]


def _fat(M, r):
    """The mask grown by r cells, truly round."""
    r = max(1, int(round(r)))
    h, w = M.shape
    Q = np.zeros((h, w), bool)
    c = np.cumsum(np.pad(M.astype(np.int32), ((0, 0), (r + 1, r))), axis=1)
    for d in range(-r, r + 1):
        k = int(math.sqrt((r + 0.35) ** 2 - d * d))
        i = np.arange(w) + r
        row = c[:, i + k + 1 - (1 if k + 1 > r else 0)] > c[:, i - k] if k < r else c[:, i + r] > c[:, i - r]
        a, b = max(0, d), min(h, h + d)
        Q[a:b] |= row[a - d:b - d]
    return Q


def _el(x, y, rx, ry=None, a=0.0, n=40, t0=0.0, t1=TAU):
    ry = rx if ry is None else ry
    c, s = math.cos(a), math.sin(a)
    return [(x + rx * math.cos(t) * c - ry * math.sin(t) * s, y + rx * math.cos(t) * s + ry * math.sin(t) * c) for t in (t0 + (t1 - t0) * i / n for i in range(n + 1))]


def _sun(rng, side=None):
    sg = side or rng.choice([-1, 1])
    L = (sg * rng.uniform(0.38, 0.58), -rng.uniform(0.5, 0.7), -0.75)
    q = math.sqrt(sum(a * a for a in L))
    return tuple(a / q for a in L)


# ---------------------------------------------------------------- creatures
def _body(rng):
    """Balls for a standing body between y = -1 and 0.8, and where the face goes: (x, y, room)."""
    v = rng.uniform
    kind = rng.choice(["bean", "pear", "tall", "horns", "cloud", "curl", "star", "lump", "egg", "arch"])
    if kind == "bean":
        s = v(-0.12, 0.12)
        B, f = [(s, -0.4, 0, v(0.44, 0.52)), (0, 0.05, 0, 0.46), (-s, 0.36, 0, v(0.46, 0.54))], (s, -0.42, 0.44)
    elif kind == "pear":
        B, f = [(0, -0.5, 0, 0.36), (0, -0.05, 0, 0.44), (0, 0.3, 0, 0.62)], (0, -0.4, 0.38)
    elif kind == "tall":
        s = v(-0.14, 0.14)
        B, f = [(s * math.sin(i * 1.1), -0.78 + i * 0.3, 0, 0.3 + 0.03 * i) for i in range(6)], (0.4 * s, -0.55, 0.32)
    elif kind == "horns":
        B, f = [(0, 0.0, 0, 0.58), (0, 0.34, 0, 0.5)] + [q for e in (-1, 1) for q in ((e * 0.34, -0.5, 0, 0.17), (e * 0.44, -0.76, 0, 0.1))], (0, -0.12, 0.5)
    elif kind == "cloud":
        n = rng.randint(7, 9)
        B, f = [(0, 0.05, 0, 0.5)] + [(0.52 * math.cos(TAU * i / n), 0.05 + 0.5 * math.sin(TAU * i / n), 0, v(0.2, 0.27)) for i in range(n)], (0, 0.0, 0.48)
    elif kind == "curl":
        e = rng.choice([-1, 1])
        B, f = [(0, 0.22, 0, 0.6), (0, -0.2, 0, 0.42), (e * 0.04, -0.55, 0, 0.23), (e * 0.16, -0.76, 0, 0.15), (e * 0.32, -0.84, 0, 0.1), (e * 0.44, -0.74, 0, 0.075)], (0, 0.0, 0.46)
    elif kind == "star":
        B, f = [(0, 0.05, 0, 0.44)] + [q for i in range(5) for q in ((0.4 * math.sin(TAU * i / 5), 0.05 - 0.4 * math.cos(TAU * i / 5), 0, 0.24), (0.72 * math.sin(TAU * i / 5), 0.05 - 0.72 * math.cos(TAU * i / 5), 0, 0.13))], (0, 0.0, 0.42)
    elif kind == "egg":
        B, f = [(0, 0.24, 0, 0.62), (0, -0.2, 0, 0.5)], (0, -0.12, 0.48)
    elif kind == "arch":                                                      # two fat lobes at the top
        B, f = [(-0.3, -0.36, 0, 0.36), (0.3, -0.36, 0, 0.36), (0, 0.25, 0, 0.58)], (0, -0.12, 0.5)
    else:
        B, f = [(0, 0.1, 0, 0.56)] + [(0.45 * math.cos(a), 0.1 + 0.45 * math.sin(a), v(-0.1, 0.1), v(0.24, 0.36)) for a in (v(0, TAU) for _ in range(4))], (0, -0.02, 0.46)
    return kind, B, f


def _creature(g, rng, x, y, u, c, L, mood=None):
    """One creature. (x, y): the middle of the body in cells, u cells to the unit; it stands at y + 1.22 u."""
    ch, v = rng.choice, rng.uniform
    kind, B, (fx, fy, room) = _body(rng)
    R_, G_, B_ = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    while kind in ("bean", "tall", "egg") and min(R_, G_) > 1.6 * B_ or kind == "star" and R_ > 1.2 * G_:      # nothing that could be mistaken for a famous one
        kind, B, (fx, fy, room) = _body(rng)
    B = [(a, b + v(-0.02, 0.02), q, r * v(0.95, 1.05)) for a, b, q, r in B]
    stalks = rng.random() < 0.24 and kind in ("bean", "egg", "pear", "lump", "cloud")
    if stalks:
        y, u = y + u * 0.2, u * 0.86
    lw, ink = max(1, round(u * 0.03)), INKY
    w = max(2.0, u * 0.085)
    n_h, n_w = round(2.5 * u), round(2.4 * u)
    P, r = np.array([b[:3] for b in B], float), np.array([b[3] for b in B], float)
    hit, (lum, gl, lean, N) = _march(rng, P, r, 0.17, L, n_w, n_h, u)
    x0, y0 = round(x - n_w / 2), round(y - n_h / 2)
    ys = np.where(hit.any(1))[0]
    top, bot = (ys[0] - n_h / 2) / u, (ys[-1] - n_h / 2) / u

    def side(yy):                                                             # the edges of the body at a height
        q = np.where(hit[int(np.clip(round(yy * u + n_h / 2), 0, n_h - 1))])[0]
        return ((q[0] - n_w / 2) / u, (q[-1] - n_w / 2) / u) if len(q) else (-0.3, 0.3)
    at = lambda a, b: (x + a * u, y + b * u)
    ring = lambda *q, **k: [at(*p) for p in _el(*q, **k)]
    mood = mood or ch(["grin", "smile", "sly", "sleepy", "shock", "happy", "silly", "grump", "tooth"])
    foot = 1.2
    limb = ink if luminance(g.bg) > 0.06 else mix(c, "#FFFFFF", 0.35)          # black arms would be lost on a black page
    # ---- the ground, legs and shoes
    E = np.hypot(*np.meshgrid((np.arange(round(u * 1.9)) - u * 0.95) / (u * 0.86), (np.arange(round(u * 0.5)) - u * 0.25) / (u * 0.17)))
    g.dim(np.clip((1 - E) * 2.4, 0, 1), round(x - u * 0.95), round(y + foot * u - u * 0.22), 0.5)
    shoe = ch(["#F2304F", "#FFFFFF", "#2F6BFF", "#FFC21F", INKY])
    step = ch([0, 0, 0, 1, -1])
    for e in (-1, 1):
        hx = e * 0.22
        fy_ = foot - (0.2 if step == e else 0)
        g.rope([at(hx, bot - 0.12), at(hx + e * (0.12 if step == e else 0.02), (bot + fy_) / 2), at(hx + e * 0.04, fy_ - 0.04)], w, limb)
        q = [at(hx + e * a, fy_ + b) for a, b in [(-0.1, 0.0), (-0.1, -0.12), (0.02, -0.17), (0.12, -0.13), (0.24, -0.13), (0.31, -0.05), (0.31, 0.02), (-0.1, 0.02)]]
        g.draw([q], shoe if shoe != INKY else "#3A3148", None, lw)
        g.draw([[at(hx + e * a, fy_ + b) for a, b in [(-0.1, -0.025), (0.31, -0.025), (0.31, 0.02), (-0.1, 0.02)]]], "#FFFFFF" if shoe != "#FFFFFF" else "#C9CEDC")
    # ---- arms, behind the body
    pose = ch([("up", "up"), ("up", "hip"), ("hip", "up"), ("hip", "hip"), ("down", "up"), ("wide", "wide"), ("down", "down"), ("up", "down")])
    hands = []
    for e, how in zip((-1, 1), pose):
        sy = 0.12
        sx = side(sy)[(e + 1) // 2] - e * 0.08
        dx, dy, bx, by = {"up": (0.36, -0.62, 0.42, 0.06), "hip": (0.02, 0.36, 0.5, 0.12), "down": (0.22, 0.5, 0.3, 0.1), "wide": (0.48, -0.12, 0.26, 0.24)}[how]
        g.rope([at(sx, sy), at(sx + e * bx, sy + by), at(sx + e * dx, sy + dy)], w, limb)
        hands.append((sx + e * dx, sy + dy, e, how))
    # ---- the body: ink round it, then its shades
    if stalks:
        for e in (-1, 1):
            g.rope([at(e * 0.14, top + 0.25), at(e * 0.2, top - 0.1), at(e * 0.26, top - 0.2)], w * 1.9, ink)
            g.rope([at(e * 0.14, top + 0.25), at(e * 0.2, top - 0.1), at(e * 0.26, top - 0.2)], max(1.5, w * 1.9 - 2 * lw), mix(c, "#4A1470", 0.2))
    g.put(_fat(np.pad(hit, 4), lw), x0 - 4, y0 - 4, [ink] * 2)
    val = np.clip(lum * 0.86 + gl * (1 - lum * 0.86), 0, 1)
    g.put(hit, x0, y0, _ramp(c), val)
    if rng.random() < 0.35:                                                   # spots or bands of another colour, lit the same way
        c2 = mix(c, ch(["#FFFFFF", "#FFE36E", "#2A0F5C"]), 0.5)
        yy, xx = np.mgrid[0:n_h, 0:n_w]
        if rng.random() < 0.5:
            M = np.zeros_like(hit)
            for _ in range(16):
                a, b, q = v(-0.8, 0.8), v(-1, 0.8), v(0.07, 0.13)
                M |= ((xx - n_w / 2) / u - a) ** 2 + ((yy - n_h / 2) / u - b) ** 2 < q * q
        else:
            M = np.sin(((yy - n_h / 2) / u - 0.12 * N[0]) * 13) > 0.45
        M &= (yy - n_h / 2) / u > fy + 0.42 if kind not in ("cloud", "star") else np.hypot((xx - n_w / 2) / u, (yy - n_h / 2) / u - fy) > 0.5
        g.put(hit & M, x0, y0, _ramp(c2), val)
    # ---- hands in white gloves
    for a, b, e, how in hands:
        up = -1 if how in ("up",) else 1
        G = [ring(a, b, 0.115)]
        for k in (-1, 0, 1):
            t = (-math.pi / 2 if up < 0 else math.pi / 2 if how == "down" else (math.pi if e < 0 else 0.0) if how == "wide" else (0.5 if e < 0 else math.pi - 0.5)) + k * 0.55
            G.append(ring(a + 0.12 * math.cos(t), b + 0.12 * math.sin(t), 0.058))
        for q in G:
            g.draw([q], ink, None, lw)
        for q in G:
            g.draw([q], "#FFFFFF")
    # ---- the face
    white, look = "#FFFFFF", (v(-0.3, 0.3), v(-0.25, 0.25))
    n = 2 if stalks else ch([2, 2, 2, 2, 1, 3])
    s = room / 0.46
    eyes = [(e * 0.27, top - 0.27, 0.15, 0.17) for e in (-1, 1)] if stalks else [(fx, fy - 0.1, 0.24 * s, 0.27 * s)] if n == 1 else [(fx + e * 0.155 * s, fy - 0.1, 0.15 * s, 0.24 * s) for e in (-1, 1)] if n == 2 else \
        [(fx - 0.26 * s, fy - 0.06, 0.125 * s, 0.16 * s), (fx + 0.26 * s, fy - 0.06, 0.125 * s, 0.16 * s), (fx, fy - 0.16, 0.14 * s, 0.19 * s)]
    if mood == "shock":
        look = (0, 0)
    for a, b, rx, ry in eyes:
        def ball(M, X0, Y0, a=a, b=b, rx=rx, ry=ry):                          # a white ball: grey only near the edge away from the light
            yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]]
            p, q = ((xx + X0 + 0.5 - x) / u - a) / rx, ((yy + Y0 + 0.5 - y) / u - b) / ry
            return np.clip(1.25 - 0.85 * ((p + 0.35 * np.sign(L[0]) * -1 * -1 * 0) ** 2 + (q + 0.25) ** 2) * (0.6 + 0.4 * q) + 0.2 * p * np.sign(L[0]), 0, 1)
        g.draw([ring(a, b, rx, ry)], ["#9AA3CF", "#DDE2F5", white], ball, lw)
        if mood in ("happy",):
            pass
        k = 0.5 if mood != "shock" else 0.3
        px_, py_ = a + look[0] * rx, b + look[1] * ry
        prx, pry = rx * k * 1.05, ry * k * 1.05
        t = -math.pi / 4 + (0 if look[0] > 0 else -math.pi / 2)               # a slice out of the pupil, as in old cartoons
        g.draw([[at(*p) for p in _el(px_, py_, prx, pry, 0, 36, t + 0.36, t + TAU - 0.36)] + [at(px_, py_)]], ink)
        if mood in ("sleepy", "sly", "grump"):                                # lids in the colour of the body
            h, tilt = {"sleepy": (0.05, 0.0), "sly": (-0.2, 0.0), "grump": (-0.25, 0.28)}[mood]
            sg = 0 if n == 1 else (1 if a > fx else -1 if a < fx else 0)
            E = _el(a, b, rx * 1.02, ry * 1.02, 0, 60)
            lid = [(p, min(q, b + ry * (h - tilt * sg * (p - a) / rx))) for p, q in E]
            g.draw([[at(*p) for p in lid]], mix(c, "#4A1470", 0.2))
            g.rope([at(a - rx, b + ry * (h + tilt * sg)), at(a + rx, b + ry * (h - tilt * sg))], max(1.6, lw * 1.2), ink)
    my = fy + 0.26 * s if not stalks else fy + 0.05
    mw = 0.24 * s
    pen = max(1.8, u * 0.05)
    if mood in ("grin", "happy", "silly", "tooth"):
        dp = {"grin": 0.24, "happy": 0.3, "silly": 0.2, "tooth": 0.2}[mood] * s
        M = [at(fx - mw * 1.15 + mw * 2.3 * i / 24, my - 0.05 * s * (2 * i / 24 - 1) ** 2) for i in range(25)] + [at(fx + mw * 1.15 * math.cos(q), my + dp * math.sin(q)) for q in (math.pi * i / 24 for i in range(25))]
        g.draw([M], "#6B1230", None, lw)
        if mood != "tooth":
            T = [at(fx + mw * 0.68 * math.cos(q), my + dp * (0.98 - 0.42 * math.sin(q))) for q in (math.pi * i / 24 for i in range(25))] + [at(fx + mw * 0.68 * math.cos(q), my + dp * (0.95 * math.sin(q) if mood != "silly" else 0.9 + 0.8 * math.sin(q))) for q in (math.pi - math.pi * i / 24 for i in range(25)) if math.sin(q) > 0.72 or mood == "silly"]
            g.draw([T], "#FF6F86", None, lw if mood == "silly" else None)
        if mood in ("grin", "tooth"):
            for i in ((-1, 0, 1) if mood == "grin" else (-0.55, 0.55)):
                a = fx + i * mw * 0.62
                g.draw([[at(a - mw * 0.27, my - 0.02 * s), at(a + mw * 0.27, my - 0.02 * s), at(a + mw * 0.24, my + 0.085 * s), at(a - mw * 0.24, my + 0.085 * s)]], white)
    elif mood in ("smile", "sly"):
        k = 0.0 if mood == "smile" else 0.08
        g.rope([at(fx - mw, my - k * 0.2), at(fx + k, my + 0.26 * s), at(fx + mw, my - k)], pen, ink)
        for e in (-1, 1):
            g.rope([at(fx + e * mw - 0.045, my - 0.05 + (0 if e < 0 else -k)), at(fx + e * mw + 0.045, my + 0.01 + (0 if e < 0 else -k))] if e > 0 else [at(fx - mw - 0.045, my + 0.03), at(fx - mw + 0.045, my - 0.04)], pen * 0.8, ink)
    elif mood == "shock":
        g.draw([ring(fx, my + 0.07 * s, 0.1 * s, 0.14 * s)], "#6B1230", None, lw)
    elif mood == "sleepy":
        g.draw([ring(fx, my + 0.05 * s, 0.065 * s)], "#6B1230", None, lw)
    else:
        g.rope([at(fx - mw * 0.9, my + 0.11 * s), at(fx, my - 0.07 * s), at(fx + mw * 0.9, my + 0.11 * s)], pen, ink)
    if mood in ("happy", "smile", "grin", "sleepy") and n < 3 and not stalks:
        for e in (-1, 1):
            q = min(abs(side(my)[0] - fx), abs(side(my)[1] - fx)) - 0.13
            if q > mw * 1.2:
                g.draw([ring(fx + e * q, my - 0.02, 0.075, 0.05)], mix(c, "#FF3B6E", 0.55))
    return kind, mood


def _set(rng, pool=SOFT):
    want = params.get().background
    if want == "dark":
        pool = [q for q in pool if luminance(q[1]) < 0.1] or pool
    elif want in ("white", "light"):
        pool = [q for q in pool if luminance(q[1]) > 0.3] or pool
    nm, bg, C = rng.choice(pool)
    return nm, "#FFFFFF" if want == "white" else bg, C


def blob_folk(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, bg, C = _set(rng)
    A = W / H
    n, nx = ch([(6, 3), (8, 4), (12, 4) if A < 1.6 else (10, 5), (15, 5)] if A > 1.2 else [(6, 2), (6, 2), (12, 3)] if A < 0.85 else [(4, 2), (9, 3), (9, 3)])
    if A > 1.9:
        n, nx = ch([(5, 5), (12, 6), (14, 7)])
    ny = math.ceil(n / nx)
    g = Grid(W, H, bg, 330)
    L = _sun(rng)
    cw, chh = g.cols / nx, g.rows / ny
    u = min(cw / 2.66, chh / 2.75)
    C = [c for c in C if max(abs(int(c[i:i + 2], 16) - int(bg[i:i + 2], 16)) for i in (1, 3, 5)) > 60]
    back = ch(["none", "disc", "none", "rays"])
    if back == "rays":
        yy, xx = np.mgrid[0:g.rows, 0:g.cols]
        t = np.arctan2(yy - g.rows * 0.5, xx - g.cols * 0.5)
        g.put(np.sin(t * 14) > 0, 0, 0, [mix(bg, "#FFFFFF" if luminance(bg) < 0.8 else "#1B1436", 0.1)] * 2)
        g.ramps[-1] = [mix(bg, "#120A30", 0.4), mix(bg, "#1B1436", 0.18), mix(bg, "#FFFFFF" if luminance(bg) < 0.8 else "#1B1436", 0.1)]
    last, seen = None, []
    for i in range(n):
        j = i // nx
        x, y = cw * (i % nx + 0.5), chh * (j + 0.5) - u * 0.08
        c = ch([q for q in C if q != last] or C)
        last = c
        if back == "disc":
            t = mix(bg, "#FFFFFF" if luminance(bg) < 0.75 else ch(C), 0.24)
            g.draw([_el(x, y, u * 1.12, None, 0, 90)], [mix(t, "#120A30", 0.4), mix(t, "#1B1436", 0.2), t])
        seen.append(_creature(g, rng, x, y, u * v(0.94, 1.0), c, L))
    doc = Doc(W, H, bg)
    g.finish(doc)
    say = {"grin": "Grinning", "smile": "Smiling", "sly": "Sly", "sleepy": "Sleepy", "shock": "Shocked", "happy": "Happy", "silly": "Silly", "grump": "Grumpy", "tooth": "Toothy"}
    M = list(dict.fromkeys(say[q] for _, q in seen))[:3]
    title = f"Dithered 3D Blob Monster Characters With Retro Cartoon Eyes, {', '.join(M)} Creatures In White Gloves, Pixel Shaded {nm} Mascot Set"
    doc_, info = doc, _out("blob_folk", "Blob Monster Characters", title, ["Blob Monster Characters", "Retro Cartoon Creature Set", "Dithered 3D Mascots"], "Blob creatures with old cartoon eyes and hose arms, no two alike.",
                           ["blob", "monster", "character", "creature", "mascot", "retro", "cartoon", "rubber hose", "dither", "pixel", "3d", "funny", "cute", "sticker", "emotion"], (C + C)[:3], bg)
    info["own_page"] = True
    return doc_, info


# ---------------------------------------------------------------- letters
def _inflate(M):
    """Blow a flat shape up like a balloon: how high it stands and the way it faces."""
    h, w = M.shape
    u = None
    for s in (16, 8, 4, 2, 1):
        q = M[s // 2::s, s // 2::s].astype(float)
        if min(q.shape) < 4:
            continue
        if u is None:
            u = np.zeros(q.shape)
        else:
            u = np.repeat(np.repeat(u, 2, 0), 2, 1)
            u = np.pad(u, ((0, max(0, q.shape[0] - u.shape[0])), (0, max(0, q.shape[1] - u.shape[1]))), mode="edge")[:q.shape[0], :q.shape[1]]
        p = np.pad(q, 1)
        for _ in range(140 if s > 1 else 50):
            a = np.pad(u, 1)
            u = q * (a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:] + s * s) / 4
    a = np.pad(u, 1)
    N = np.stack([-(a[1:-1, 2:] - a[1:-1, :-2]) / 2, -(a[2:, 1:-1] - a[:-2, 1:-1]) / 2, -np.sqrt(2 * u + 0.01)])
    N /= np.sqrt((N ** 2).sum(0)) + 1e-9
    return np.sqrt(2 * u), N


def _round(M, r):
    """Soft corners: blurred and cut again."""
    q = _soft(np.pad(M.astype(float), 3 * r + 2), max(1, r))
    return q[3 * r + 2:-(3 * r + 2), 3 * r + 2:-(3 * r + 2)] > 0.5


def _drips(rng, M, h, foot):
    """Drops run from the bottom edges of a letter: a wide soft shoulder, a thin neck, a round drop. foot: the row the letter stands on."""
    H, W = M.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    low = np.where(M.any(0), H - 1 - np.argmax(M[::-1], 0), -1)
    ok = np.where(low > foot - h * 0.2)[0]                                    # only where the letter touches the ground, never from a bar half way up
    out = M.copy()
    if not len(ok):
        return out
    runs = np.split(ok, np.where(np.diff(ok) > 1)[0] + 1)
    for R in runs:
        L = len(R)
        if L < h * 0.07:
            continue
        n = max(1, round(L / (h * rng.uniform(0.17, 0.23))))
        long_ = rng.randrange(n)
        for i in range(n):
            x = R[0] + L * (i + 0.5) / n + rng.uniform(-0.02, 0.02) * h
            y0 = low[int(np.clip(x, 0, W - 1))] - h * 0.05
            D = h * (rng.uniform(0.24, 0.36) if i == long_ else rng.uniform(0.09, 0.2))
            D *= 1 + 0.38 * anim.wave(anim.per_loop(3 if i % 2 else 5), 0.13 * i)
            r = min(h * rng.uniform(0.036, 0.05) * (1.12 if i == long_ else 0.9), L * 0.44)
            t = np.clip((yy - y0) / D, 0, 1)
            half = r * (0.62 + 1.5 * np.exp(-6 * t) + 0.38 * t ** 3)
            out |= (yy >= y0) & (yy <= y0 + D) & (np.abs(xx - x) < np.minimum(half, L * 0.47))
            out |= ((xx - x) / r) ** 2 + ((yy - y0 - D) / (r * np.where(yy < y0 + D, 1.9, 1.05))) ** 2 < 1
    return out


FAT = ["fredoka", "fredoka", "montserrat_bold", "shrikhand"]
SAYS = ["WOW", "GOO", "SOFT", "MELT", "JELLY", "POP", "OOZE", "FUNK", "GUMMY", "LOVE", "DREAM", "JUICY", "STAY SOFT", "GOOD GOO", "HOT MESS", "OH WOW", "BIG MOOD", "SO GOOD", "TOO MUCH", "GO SLOW", "POP ROCK", "LOVE MORE", "FEEL GOOD", "HELLO SUN", "NICE DAY",
        "MORE FUN", "GOOD VIBES", "SWEET DREAMS", "STICKY SUMMER", "STAY WEIRD", "BUBBLE GUM"]
SAYS = _wb.plus(SAYS, _wb.fit(_wb.SOFT, 11), _wb.fit(_wb.HAPPY, 11), _wb.fit(_wb.SHORT, 6))


def _glyph(rng, ch_, key, h, how, sq=1.0, rot=0.0):
    """A fat round letter h cells high. Returns the mask, where its left edge and its top lie in it, and its width."""
    P, w = _letter(ch_, key)
    w = w / 1000 * h * sq
    pad = round(h * 0.24)
    c, s_ = math.cos(rot), math.sin(rot)
    H_, W_ = math.ceil(h) + 2 * pad + (round(h * 0.42) if how == "melt" else 0), math.ceil(w) + 2 * pad
    im = np.zeros((H_ * 2, W_ * 2), bool)
    f, a0, b0 = TAU / (h * rng.uniform(0.7, 1.0)), rng.uniform(0, TAU), rng.uniform(0, TAU)
    q = h * 0.03 if how == "wobble" else 0
    for r in P:
        L = []
        for i, (x, y) in enumerate(r):                                        # short steps, so a long edge can bend
            x2, y2 = r[(i + 1) % len(r)]
            k = max(1, int(math.hypot(x2 - x, y2 - y) / SC / 40)) if q else 1
            L += [(x + (x2 - x) * j / k, y + (y2 - y) * j / k) for j in range(k)]
        Q = []
        for x, y in L:
            x, y = x / SC / 1000 * h * sq - w / 2, y / SC / 1000 * h - h / 2
            x, y = x + q * math.sin(y * f + a0), y + q * math.sin(x * f + b0)
            Q.append(((x * c - y * s_ + w / 2 + pad) * 2, (x * s_ + y * c + h / 2 + pad) * 2))
        t = Image.new("1", (W_ * 2, H_ * 2), 0)
        ImageDraw.Draw(t).polygon(Q, fill=1)
        im ^= np.asarray(t)
    M = im.reshape(H_, 2, W_, 2).mean((1, 3)) > 0.5
    fat = {"fredoka": 0.045, "montserrat_bold": 0.026, "shrikhand": 0.016}.get(key, 0.02) * min(1.0, sq) * (0.35 if ch_ in "GB&86" else 0.6 if ch_ in "RAESPQ2359" else 1.0)
    if h * fat >= 0.6:
        M = _fat(M, round(h * fat))
    M = _round(M, max(1, round(h * 0.034)))
    if how == "melt":
        M = _round(_drips(rng, M, h, pad + h), max(1, round(h * 0.013)))
    return M, pad, w


def _lit(M, L, h):
    H_, N = _inflate(M)
    yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]] / h * 2.0
    return _light(N, L, xx, yy)


def _shade_letter(M, L, h, look):
    lum, gl, lean = _lit(M, L, h)
    val = np.clip(0.06 + 0.66 * lean * (0.4 + 0.6 * np.clip(lum * 1.5, 0, 1)) + 0.24 * lum, 0, 0.9) if look == "sheen" else np.clip(lum * 1.3 - 0.1, 0, 1) if look == "ink" else lum * 0.86
    return np.clip(val + gl * (1 - val), 0, 1)


class _Size:
    """Only the size of a page, for Grid.cut."""

    def __init__(s, shape):
        s.rows, s.cols = shape


def _bend(M, i, h):
    """A letter pushed about a little, like jelly or clay."""
    t = anim.t() and clay.step() or 0.0
    q = np.random.RandomState(1000 + i)
    a, b, c, d = q.uniform(0, TAU, 4)
    if clay.morph() == "clay":                                                # never twice the same
        z = np.random.RandomState(int(round(t * 1e5)) + 131 * i)
        a, b, c, d = np.array([a, b, c, d]) + z.uniform(-0.5, 0.5, 4)
    k1, k2 = anim.per_loop(2.4 + i % 3 * 0.5), anim.per_loop(3.4 + i % 2 * 0.7)
    H, W = M.shape
    y, x = np.mgrid[0:H, 0:W].astype(float)
    dx = 0.022 * h * np.sin(y / h * 4.6 + a + TAU * k1 * t) + 0.010 * h * np.sin(y / h * 9 + c - TAU * k2 * t)
    dy = 0.020 * h * np.sin(x / h * 4.2 + b + TAU * k2 * t) + 0.010 * h * np.sin(x / h * 8 + d + TAU * k1 * t)
    Y, X = np.rint(y + dy).astype(int), np.rint(x + dx).astype(int)
    ok = (Y >= 0) & (Y < H) & (X >= 0) & (X < W)
    return _round(M[np.clip(Y, 0, H - 1), np.clip(X, 0, W - 1)] & ok, max(1, round(h * 0.022)))


def blob_type(rng, W, H, pal=None):
    if anim.t() is None:
        return _blob_type(rng, W, H)
    # ---- in a video: the letters change their shape in steps and hover, hop or run across
    bg, px, w, h, base, rings, edge, parts, drops, how, info = clay.kept("blob_type", W, H, lambda: _blob_type(rng, W, H, True))
    doc, t, m = Doc(W, H, bg), anim.t(), min(w, h)
    P, looks = clay.Tones(h, w, 2), []                                        # tone, and how dark the shadows are

    def cover(on, val, ramp, x, y):
        q = P.at(np.stack([on, val * on]), x, y)
        if q:
            if ramp not in looks:
                looks.append(ramp)
            k = q[1][0] > 0.5
            P.D[0][q[0]] = np.where(k, q[1][1] / np.maximum(q[1][0], 1e-3), P.D[0][q[0]])
            P.D[1][q[0]] = np.where(k, 0.0, P.D[1][q[0]])
            P.R[q[0]] = np.where(k, looks.index(ramp) + 1, P.R[q[0]])

    def shade_(sh, x, y):
        q = P.at(sh[0], x, y)
        if q:
            P.D[1][q[0]] = np.maximum(P.D[1][q[0]], q[1])

    def whole(cut, x, y):
        (rim_, face), val, ramp = cut
        if rim_ is not None:
            cover(rim_, np.zeros(rim_.shape), [mix(ramp[0], "#000000", 0.35)], x, y)
        cover(face, val, ramp, x, y)
    way = clay.path(["hover", "hover", "bounce", "scroll"] if how == "word" else ["hover", "bounce"])
    deep = bool(parts) and clay.depth([(w / 2, h / 2, 1.0), (w / 2, h / 2, 2.0)], w, h)[0][2] != 0.5
    sx_, sy_ = math.sin(TAU * anim.per_loop(4.4) * t), math.sin(TAU * anim.per_loop(4.4) * t + 1.7)
    runs = [0.0]
    if way == "scroll" and parts:                                             # the whole word runs through the page, and in again on the other side
        x0, x1 = min(p[2] for p in parts), max(p[2] + p[0].shape[1] for p in parts)
        span = max(w, x1 - x0) * 1.12
        go = -clay._round_trip(9) % 1.0 * span
        runs = [go + k * span for k in (-2, -1, 0, 1)]
    for r in runs:
        for c in rings:
            cover(c[0], np.zeros(c[0].shape), [c[1]], r - edge, -edge)
    for i, (cut, sh, x, y, r, dx, dy) in enumerate(drops):                    # loose drops rise behind the letters
        k = 1 + (i * 7 % 3 == 0)
        up = (y + r - clay._round_trip(12) * k * (h + 4 * r)) % (h + 4 * r) - r * 2
        a = x + 0.012 * m * math.sin(TAU * anim.per_loop(3.2) * t + i * 1.7)
        shade_(sh, a + dx, up + dy)
        whole(cut, a, up)
    for r in runs:
        for i, (cut, sh, x, y, s, dx, dy) in enumerate(parts):
            if way == "bounce":                                               # one after another they hop
                u = (t * anim.per_loop(1.9) - i * 0.11) % 1.0
                a, b = 0.0, -0.20 * s * max(0.0, math.sin(TAU * u)) ** 0.8 if u < 0.5 else 0.0
            elif way == "still":
                a = b = 0.0
            else:
                a = 0.020 * s * math.sin(TAU * (anim.per_loop(4.6) * t + 0.23 * i))
                b = 0.055 * s * math.sin(TAU * (anim.per_loop(3.0) * t - 0.13 * i))
            far = 1 + 1.6 * max(0.0, -b) / s                                  # higher up, the shadow falls further away
            if deep:                                                          # the view sways: every letter at a depth of its own
                k1 = 0.55 + 0.45 * ((i * 7) % 5) / 4
                a, b, far = a + 0.040 * m * sx_ * k1, b + 0.022 * m * sy_ * k1, far * (1 + 0.5 * k1)
            shade_(sh, x + r + a + dx * far, y + b * 0.3 + dy * far)
            whole(cut, x + r + a, y + b)
    th, (I, cols_) = clay.screen(h, w), base
    I, cols_ = I.copy(), [c or bg for c in cols_]
    for k, ramp in enumerate(looks):
        on = P.R == k + 1
        I[on] = (np.clip(np.floor(P.D[0] * (len(ramp) - 1) + th * 0.998), 0, len(ramp) - 1).astype(int) + len(cols_))[on]
        cols_ += ramp
    dots = next((q[1][1] for q in parts + drops), bg)
    I[P.D[1] > th * 0.98 + 0.01] = len(cols_)
    return clay.show(doc, I, cols_ + [dots], px), info


def _blob_type(rng, W, H, live=False):
    ch, v = rng.choice, rng.uniform
    look = ch(["soft", "soft", "soft", "soft", "sheen", "sheen", "ink"])
    nm, bg, C = picks.dress(_set(rng, {"soft": SOFT, "sheen": SHEEN, "ink": INK}[look]))
    word = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:24].strip()
    own = bool(word)
    lay = "word" if own else ch(["word", "word", "word", "word", "abc", "one"])
    word = word or ch(SAYS)
    how = ch(["puff", "puff", "melt", "melt", "melt", "wobble"])
    key = ch(FAT if how != "wobble" else FAT[:3])
    g = Grid(W, H, bg, 280 if lay != "one" else 210)
    L = _sun(rng)
    A = W / H
    far = lambda a, b: max(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))
    ramps = [C] if look != "soft" else [_ramp(c) for c in C if far(c, bg) > 60]
    rng.shuffle(ramps)
    if look == "soft" and rng.random() < 0.3:
        ramps = ramps[:1]
    # ---- what stands in each line
    if lay == "abc":
        T = [chr(65 + i) for i in range(26)] + ["&", "!", "?", "+"][:0]
        nx = min((q for q in range(3, 14)), key=lambda q: abs(q / math.ceil(26 / q) - A * 0.92) + (0.5 if 26 % q in (1, 2) else 0))
        lines = ["".join(T[i:i + nx]) for i in range(0, 26, nx)]
    elif lay == "one":
        lines = [ch("ABCGKMRSQ&?28")]
    else:
        lines = word.split()
        if A < 0.8:                                                           # a tall page: long words are broken
            lines = [t[i:i + k] for t in lines for k in (len(t) if len(t) < 5 else math.ceil(len(t) / 2),) for i in range(0, len(t), k)]
        elif A > 1.9 and len(lines) == 2:
            lines = [" ".join(lines)]
    n = len(lines)
    drip = 0.3 if how == "melt" else 0.0
    wid = lambda t: sum((_letter(q, key)[1] / 1000 if q != " " else 0.34) for q in t) + (0.02 if lay != "abc" else 0.24) * (len(t) - 1)
    gapy = {"abc": 0.26 + drip * 0.6}.get(lay, 0.1)
    def told():
        kind = {"puff": "Puffy", "melt": "Melting", "wobble": "Wobbly"}[how]
        what = "Alphabet" if lay == "abc" else f"Letter {lines[0]}" if lay == "one" else f"Lettering {word.title()}" if not own else "Lettering"
        title = f"{kind} 3D Bubble {what} In {nm} Colors, Dithered Pixel Shading, Fat Balloon Typography, Retro Y2K Lettering Design"
        info = _out("blob_type", f"{kind} 3D Bubble Letters", title, [f"{kind} 3D Bubble Letters", "Dithered Balloon Typography", "Puffy Y2K Lettering"], "Fat soft 3D letters shaded with an ordered dither.",
                    ["lettering", "typography", "3d", "bubble letters", "puffy", "balloon", "melting" if how == "melt" else "inflated", "dither", "pixel", "y2k", "retro", "font", "alphabet", "blob"], (C + C)[:3], bg)
        info["own_page"] = True
        return info
    # ---- every line gets the same share of the page, or a share by how short it is
    room, wide = g.rows * (0.84 if lay != "one" else 0.8), g.cols * (0.84 if lay != "one" else 0.8)
    if lay == "abc":
        h = min(room / (n + gapy * (n - 1) + drip), wide / max(wid(t) for t in lines))
        hs, sq = [h] * n, [1.0] * n
    else:
        hs = [wide / wid(t) for t in lines]                                   # as wide as the page
        k = room / (sum(hs) + gapy * sum(hs[:-1]) + drip * hs[-1])
        if k >= 1:                                                            # room to spare: taller letters
            k2 = min(k, 1.7)
            sq = [1 / k2] * n
            hs = [q * k2 for q in hs]
        else:                                                                 # too high: first wider ones, then a smaller line
            k2 = max(k, 0.7)
            sq = [1 / k2] * n
            hs = [q * k2 for q in hs]
            if k < 0.7:
                hs = [q * k / 0.7 for q in hs]
    tilt = lay == "word" and how != "melt" and rng.random() < 0.6
    rim = ch([0, 0.022, 0.022]) if look != "ink" else 0
    tight = lay == "word" and (rim or look == "soft" and len(ramps) > 1) and rng.random() < 0.6
    tot = sum(hs) + gapy * sum(hs[:-1]) + drip * hs[-1]
    y = (g.rows - tot) / 2
    put, c = [], 0
    for t, h, q_ in zip(lines, hs, sq):
        G, pos, x = [], [], 0.0
        for i, q in enumerate(t):
            if q == " ":
                x += 0.34 * h * q_
                G.append(None)
                pos.append(x)
                continue
            rot = v(-0.11, 0.11) if tilt else 0.0
            M, pad, ww = _glyph(rng, q, key, h, how, q_, rot)
            if G and G[-1] is not None and lay != "abc":                      # by eye: the same space where they come closest
                B, k = G[-1], min(len(G[-1]), len(M))
                rt = np.where(B[:k].any(1), B.shape[1] - 1 - np.argmax(B[:k, ::-1], 1), -9999)
                lf = np.where(M[:k].any(1), np.argmax(M[:k], 1), 9999)
                near = (np.maximum(rt[:-3], rt[3:]) - np.minimum(lf[:-3], lf[3:])).max()
                x = max(pos[-1] + near + (h * (rim - 0.012) if tight else h * (0.03 + rim * 2)), pos[-1] + 0.15 * h) + pad
            G.append(M)
            pos.append(x - pad)
            x += ww + (0.24 * h if lay == "abc" else 0)
        cs = [(p + np.where(M.any(0))[0][0], p + np.where(M.any(0))[0][-1]) for p, M in zip(pos, G) if M is not None]
        x0 = (g.cols - (cs[-1][1] - cs[0][0])) / 2 - cs[0][0]
        for q, M, x in zip(t, G, pos):
            if M is None:
                continue
            dy = v(-0.045, 0.045) * h if tilt else 0
            put.append((M, round(x0 + x), round(y - round(h * 0.24) + dy), h, ramps[c % len(ramps)]))
            c += 1
        y += h * (1 + gapy)
    # ---- the page: a slow fade, rings of colour round the word, loose drops
    back = ch(["fade", "plain", "echo", "echo"]) if lay != "abc" else ch(["plain", "fade"])
    if back == "echo" and (look == "ink" or lay == "one" and how == "melt"):
        back = "fade"
    if back == "fade":
        yy = np.mgrid[0:g.rows, 0:g.cols][0] / g.rows
        def vivid(c):                                                         # two hues can meet in mud: take the one that stays clear
            q = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
            return (max(q) - min(q)) * (1 if max(q) > 90 or luminance(bg) < 0.1 else 0.3)
        c2 = max((mix(bg, c_, 0.42) for c_ in C + ["#FF7A9A", "#7A5CFF", "#FFC04A", "#39C6E0"]), key=lambda c_: vivid(c_) + v(0, 40))
        g.put(np.ones((g.rows, g.cols), bool), 0, 0, [mix(c2, "#120A30", 0.45), c2, bg], 0.5 + 0.5 * np.clip(1.15 - yy * 1.15, 0, 1))
    rings, edge, base = [], round(0.3 * g.m) if live else 0, []
    if live:
        base = g.numbers()
    if back == "echo":
        U = np.zeros((g.rows + 2 * edge, g.cols + 2 * edge), bool)
        for M, x, y_, h, _r in put:
            q = Grid.cut(_Size(U.shape), M, x + edge, y_ + edge)
            if q:
                U[q[0]] |= M[q[1]]
        K, w = ch([3, 4, 5]), max(3, round(g.m * v(0.022, 0.034)))
        R = [c_ for c_ in (C if look == "soft" else C[1:-1]) if far(c_, bg) > 50]
        R = [R[i % len(R)] for i in range(K)]
        if rng.random() < 0.4:
            R = [mix(R[0], bg, 0.75 * i / K + 0.1) for i in range(K)]
        if len(ramps) > 1:                                                    # letters of many colours stand on a ring that none of them has
            R = [ch(["#1B1436", "#FFFFFF"]) if luminance(bg) > 0.1 else "#FFFFFF"] + R[:K - 1]
        elif far(R[0], ramps[0][len(ramps[0]) // 2]) < 70:
            R = R[1:] + R[:1]
        E = [_round(U, max(1, w // 3))]
        for i in range(K):
            E.append(_round(_fat(E[-1], max(2, round(w * (1 + 0.42 * anim.wave(anim.per_loop(2.8), -0.22 * i))))), max(1, w // 3)))
        for i in range(K, 0, -1):
            col = R[i - 1]
            if live:
                rings.append((E[i], col))
                continue
            g.put(E[i], 0, 0, [mix(col, "#120A30", 0.45), mix(col, "#1B1436", 0.22), col])
        S = [E[K][edge:edge + g.rows, edge:edge + g.cols]]
    else:
        S = [np.zeros((g.rows, g.cols), bool)]
        for M, x, y_, h, _r in put:
            q = g.cut(M, x, y_)
            if q:
                S[0][q[0]] |= M[q[1]]
    if lay in ("word", "one") and rng.random() < 0.75:
        taken = _fat(S[0], max(3, round(g.m * 0.03)))
        for _ in range(500):
            r = g.m * ch([0.012, 0.018, 0.026, 0.038, 0.05])
            x, y_ = v(r * 1.4, g.cols - r * 1.4), v(r * 1.4, g.rows - r * 1.4)
            k = round(r * 1.25) + 1
            box = taken[max(0, round(y_) - k):round(y_) + k, max(0, round(x) - k):round(x) + k]
            if box.any():
                continue
            yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
            M = xx * xx + yy * yy < r * r
            q = g.cut(M, round(x) - k, round(y_) - k)
            taken[q[0]] = True
            put.append((M, round(x) - k, round(y_) - k, r * 4, ch(ramps)))
            if len(put) > len("".join(lines)) + 16:
                break
    if live:
        parts, drops, n_ = [], [], len("".join(lines).replace(" ", ""))
        turn = 0.5 * anim.wave(anim.per_loop(6))                              # the light wanders
        L2 = (L[0] * math.cos(turn) - L[1] * math.sin(turn), L[0] * math.sin(turn) + L[1] * math.cos(turn), L[2])
        dots = mix(bg, "#120A30", 0.55) if luminance(bg) > 0.06 else "#000000"
        for i, (M, x, y_, h, ramp) in enumerate(put):
            e = max(2, round(h * 0.06))
            M = np.pad(M, e)
            if i < n_:
                M = _bend(M, i, h)
            val, k = _shade_letter(M, L2, h, look), max(1, round(h * rim)) if rim else 0
            z = np.pad(M, k + 1)
            fat = _fat(z, k) if k else z
            b = max(1, round(h * 0.03))
            p = 3 * b + 2
            s = np.clip((_soft(np.pad(fat.astype(float), p), b) - 0.14) / 0.86, 0, 1) * 0.62
            cut = ((fat if k else None, z), np.pad(val, k + 1), list(ramp))
            (parts if i < n_ else drops).append((cut, (s, dots), x - e - k - 1, y_ - e - k - 1, h, -L[0] * h * 0.1 - p, -L[1] * h * 0.1 - p))
        return bg, g.px, g.cols, g.rows, base, rings, edge, parts, drops, lay, told()
    for M, x, y_, h, ramp in put:
        val = _shade_letter(M, L, h, look)
        k = max(1, round(h * rim)) if rim else 0
        F = _fat(np.pad(M, k + 1), k) if k else M
        g.cast(F, x - (k + 1 if k else 0), y_ - (k + 1 if k else 0), -L[0] * h * 0.1, -L[1] * h * 0.1, max(1, round(h * 0.03)), 0.6)
        if k:
            g.put(F, x - k - 1, y_ - k - 1, [mix(ramp[0], "#000000", 0.35)] * 2)
        g.put(M, x, y_, ramp, val)
    doc = Doc(W, H, bg)
    g.finish(doc)
    return doc, told()


# ---------------------------------------------------------------- posters
def blob_poster(rng, W, H, pal=None):
    from . import geoart51 as b

    ch, v = rng.choice, rng.uniform
    paper, ink, C = ch([("#E9E6DC", "#141316", ["#1B0E45", "#4A1FB8", "#E0329A", "#FF7A3C", "#FFD84A", "#FFF7D0"]), ("#F0E9DA", "#D8281C", ["#17131A", "#7A1420", "#D8281C", "#FF9A7A", "#FFF3E4"]), ("#D8DAD6", "#1F35D0", ["#0B1450", "#1F35D0", "#6F8CFF", "#D8DAFF", "#FFFFFF"]),
                        ("#101013", "#E9FF3C", ["#0C2A12", "#2E8A1E", "#9BE82C", "#E9FF3C", "#FFFFE4"]), ("#0E0D12", "#F3F1EA", ["#2B1E78", "#5B3DF0", "#E858D0", "#FF9F7A", "#FFE67A", "#FFFFFF"]), ("#FF5A1F", "#16110F", ["#16110F", "#7A1E08", "#F0320F", "#FFB08A", "#FFF4E6"]),
                        ("#F3C6DC", "#17131C", ["#2A0F3C", "#8A1F6E", "#F0468E", "#FFA9C8", "#FFFFFF"]), ("#C8F03C", "#121410", ["#121410", "#1F5A2A", "#3FB04A", "#B8F08A", "#FFFFF0"])])
    p = b.Page(W, H, paper, ink)
    m, tall = p.m, H > W * 1.1
    g = Grid(W, H, paper, ch([150, 180, 210]), 90000)
    L = _sun(rng)
    lay = ch(["echo", "echo", "title", "title", "side"])
    M_ = m * 0.05

    def blob(cx, cy, r):
        kind = None
        while kind in (None, "worm", "drip", "ring" if rng.random() < 0.5 else None):
            B, k, kind = _balls(rng)
        P, q = np.array([a[:3] for a in B], float), np.array([a[3] for a in B], float)
        t = v(0, TAU)
        c, s = math.cos(t), math.sin(t)
        P[:, 0], P[:, 1] = P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c
        P -= ((P - q[:, None]).min(0) + (P + q[:, None]).max(0)) / 2
        f = 0.95 / max(np.hypot(P[:, 0], P[:, 1]) + q)
        n = round(2.1 * r / g.px)
        hit, (lum, gl, lean, _) = _march(rng, P * f, q * f, k * f, L, n, n, n / 2.1)
        val = np.clip(0.05 + 0.6 * lean * (0.35 + 0.65 * np.clip(lum * 1.5, 0, 1)) + 0.3 * lum, 0, 0.9)
        g.put(hit, round(cx / g.px - n / 2), round(cy / g.px - n / 2), C, np.clip(val + gl * (1 - val), 0, 1))
        return kind
    say = b._say(rng)
    big = ch([q for q in b.TITLES if len(q) <= 9])
    small = rng.sample(b.SMALL, 4)
    tiny = rng.sample(b.TINY, 8)
    h = m * 0.017
    if lay == "echo":
        n = ch([5, 6, 7]) if tall else ch([4, 5])
        top, bot = M_ + h * 2.2, H - M_ - h * 2.2
        rh = (bot - top) / n
        solid = rng.randrange(n)
        for i in range(n):
            P = p.word(say if isinstance(say, str) and rng.random() < 2 else big, M_, top + i * rh + rh * 0.05, W - M_, top + (i + 1) * rh - rh * 0.05)
            if i % 2 == solid % 2:
                p.put(P)
            else:
                p.hollow(P, m * 0.0032)
        blob(W * v(0.42, 0.58), H * v(0.46, 0.54), min(m * 0.42, max(W, H) * 0.36))
        g.finish(p.doc, "Blob")
        p.doc.layer("Type")
        for y in (M_, H - M_ - h):
            p.text(small[0 if y < H / 2 else 1], M_, y, h)
            p.text(small[2 if y < H / 2 else 3], W - M_, y, h, right=True)
    elif lay == "title":
        th = (H * 0.2 if tall else H * 0.27)
        flip = rng.random() < 0.5
        ty = M_ + h * 2.4 if not flip else H - M_ - h * 2.4 - th
        p.put(p.word(big, M_, ty, W - M_, ty + th))
        s0, s1 = (ty + th * 0.68, H - M_ - h * 1.9) if not flip else (M_ + h * 1.9, ty + th * 0.32)      # clear of the small print
        rb = min(m * 0.54, (s1 - s0) / 2)
        blob(W * v(0.42, 0.6), (s0 + s1) / 2, rb)
        g.finish(p.doc, "Blob")
        p.doc.layer("Type")
        for y in (M_, H - M_ - h):
            for i in range(4 if W > H else 3):
                p.text(tiny[i + (4 if y > M_ else 0)], M_ + (W - 2 * M_) * i / (4 if W > H else 3), y, h)
        yy = ty + th + m * 0.035 if not flip else ty - m * 0.035 - h * 1.5 * 3
        for i in range(3):
            p.text(small[i], M_, yy + i * h * 1.5, h * 0.9)
        y = H - M_ - h * 4 if not flip else M_ + h * 2.6
        b._bars(p, rng, W - M_ - m * 0.2, y - m * 0.03, W - M_, y + m * 0.02, ink)
        b._spark(p, M_ + m * 0.05, (H - M_ - m * 0.12) if not flip else (M_ + m * 0.12), m * 0.05, ink)
    else:
        bw = (W * 0.24 if tall else W * 0.17)
        q = p.word(big, 0, 0, H - 2 * M_, bw)
        p.put(b._bend(q, lambda x, y: (M_ + y, H - M_ - x)))
        x0 = M_ + bw + m * 0.05
        p.box(x0, M_, W - M_, H - M_, ink)
        rx = (x0 + W - M_) / 2
        blob(rx + v(-0.02, 0.02) * m, H * 0.475, min((W - M_ - x0) * 0.48, H * 0.345))
        g.finish(p.doc, "Blob")
        p.doc.layer("Type")
        for i in range(3):
            p.text(small[i], x0 + m * 0.03, H - M_ - m * 0.03 - h * 1.6 * (3 - i) + h * 0.5, h, paper)
        p.text(tiny[0], W - M_ - m * 0.03, M_ + m * 0.03, h, paper, right=True)
        p.text(tiny[1], x0 + m * 0.03, M_ + m * 0.03, h, paper)
        b._coil(p, W - M_ - m * 0.22, H - M_ - m * 0.075, W - M_ - m * 0.03, H - M_ - m * 0.03, m * 0.003, paper)
    title = f"Brutalist Poster With Giant Dithered 3D Blob And Heavy {'Repeated Echo ' if lay == 'echo' else ''}Type, Retro Pixel Shading, Modern Techno Graphic Design"
    info = _out("blob_poster", "Brutalist Blob Poster", title, ["Brutalist Blob Poster", "Dithered 3D Shape Poster", "Heavy Typography Print"], "One giant dithered blob with heavy type.",
                ["brutalism", "poster", "blob", "dither", "3d", "typography", "echo", "techno", "pixel", "retro", "print", "abstract", "y2k"], C[1:4], paper)
    info["own_page"] = True
    return p.doc, info


# ---------------------------------------------------------------- lava lamp
#        name, top of the page, bottom of the page, the wax from shadow to shine
LAVA = [("Sunset", "#1C0B45", "#B32A6B", ["#5A0F5C", "#C41F6E", "#FF4F4A", "#FF9A2E", "#FFDC6A", "#FFFBE6"]), ("Lagoon", "#071238", "#0F5C9E", ["#0B2C7A", "#1268D0", "#1FB4E4", "#5FE8CF", "#D2FFD8", "#FFFFFF"]), ("Candy", "#FFC9DE", "#8A4AD0", ["#9A1470", "#E8327F", "#FF6F8A", "#FFA97A", "#FFE1A8", "#FFFFFF"]),
        ("Slime", "#0B1C14", "#1F5A2A", ["#14501A", "#3A9A1C", "#8FDC22", "#D6F73C", "#F8FFB0", "#FFFFFF"]), ("Grape", "#FFCF3F", "#FF8A3C", ["#35106E", "#6E27CF", "#B04CF0", "#F07FE0", "#FFC4EC", "#FFFFFF"]), ("Magma", "#120714", "#5C0F1E", ["#6A0A1C", "#C41F1F", "#FF5A1F", "#FFA62E", "#FFE78A", "#FFFFF0"]),
        ("Aurora", "#12104A", "#5A35C8", ["#123A7A", "#1F8FB8", "#3BE0B0", "#A8F58A", "#F4FFB8", "#FFFFFF"]), ("Peach", "#A6E0EC", "#1F7FA6", ["#B8324A", "#F2604F", "#FF9468", "#FFC58F", "#FFEBC8", "#FFFFFF"])]


def _wax(rng, r, up):
    """A free lump of wax: balls (x, y, z, size) round (0, 0), and its half width and half height. up: which way it moves."""
    v = rng.uniform
    k = rng.choice(["ball", "ball", "egg", "drop", "drop", "neck", "string"])
    if k == "ball":
        B = [(0, 0, 0, r)]
    elif k == "egg":
        B = [(0, -0.28 * r, 0, r * 0.9), (v(-0.1, 0.1) * r, 0.42 * r, 0, r * 0.98)]
    elif k == "drop":                                                         # it pulls a tail behind it
        s = 1 if up else -1
        w = v(-0.25, 0.25)
        B = [(0, 0, 0, r)] + [(w * r * q * q, s * r * a, 0, r * b) for q, a, b in ((0.4, 0.95, 0.62), (0.8, 1.5, 0.4), (1.2, 2.0, 0.26), (1.6, 2.45, 0.17))]
    elif k == "neck":                                                         # about to come apart
        q, w = v(0.6, 0.95), v(-0.35, 0.35)
        d = r * (1 + q) * 1.28
        B = [(0, 0, 0, r), (w * r, d, 0, r * q)] + [(w * r * t, d * t, 0, r * 0.3) for t in (0.4, 0.5, 0.6)]
    else:                                                                     # a big one, a middle one, a small one
        B = [(0, 0, 0, r * 0.85), (v(-0.2, 0.2) * r, 1.55 * r, 0, r * 0.52), (v(-0.3, 0.3) * r, 2.5 * r, 0, r * 0.3)]
        if not up:
            B = [(a, -b, c, q) for a, b, c, q in B]
    x0, x1, y0, y1 = min(a - q for a, _b, _c, q in B), max(a + q for a, _b, _c, q in B), min(b - q for _a, b, _c, q in B), max(b + q for _a, b, _c, q in B)
    return [(a - (x0 + x1) / 2, b - (y0 + y1) / 2, c, q) for a, b, c, q in B], (x1 - x0) / 2, (y1 - y0) / 2


def _float(f, a=0.42, b=0.26):
    """The way of a lump from 0 to 1: it sets off slowly, drifts at one speed and settles softly. It never falls."""
    f = min(1.0, max(0.0, f))
    k = 1 / (1 - (a + b) / 2)
    return k * f * f / (2 * a) if f < a else 1 - k * (1 - f) ** 2 / (2 * b) if f > 1 - b else k * (f - a / 2)


def _lamp_live(rng, w, h, m, k, L, tall):
    """Wax in a video: balls that rise from the pool below, cool at the top and sink again, and melt together where they meet."""
    from . import anim
    v, t = rng.uniform, anim.t()
    B = []                                                                    # x, y, size
    n = max(3, round(w / (m * 0.12)))
    for i in range(-1, n + 2):                                                # the pools
        B.append((w * (i + 0.5) / n + v(-0.02, 0.02) * m, h + m * 0.02 + m * 0.016 * math.sin(TAU * (t * 2 + v(0, 1))), m * v(0.13, 0.17) * k))
        B.append((w * (i + 0.5) / n + v(-0.02, 0.02) * m, -m * 0.09 + m * 0.012 * math.sin(TAU * (t * 2 + v(0, 1))), m * v(0.12, 0.15) * k))
    from .wax import SOFT, lamp
    B += lamp(rng, w, h, m, k, 1.0, 0.03 * m * k, h - 0.12 * m * k)
    M, F, lum, gl = _melt(B, w, h, m, L, m * SOFT * m)
    ty = np.mgrid[0:h, 0:w][0] / h
    val = np.clip(0.1 + 0.36 * ty + 0.5 * lum + 0.2 * np.clip(F[1], 0, 1) * (0.3 + ty), 0, 0.84)
    return M, np.clip(val + gl * (1 - val), 0, 1)


def _shadow(g, hit, L, ramp, V, far=0.045, soft=0.014, deep=0.42):
    """The shadow of the wax on what lies behind it: the page's own colours, only deeper, mixed in by the dither."""
    b = max(1, round(g.m * soft))
    dx, dy, pad = round(-L[0] * g.m * far), round(-L[1] * g.m * far), 3 * b + 2
    s = np.clip((_soft(np.pad(hit.astype(float), pad, mode="edge"), b) - 0.1) / 0.9, 0, 1)
    s = np.pad(s, ((abs(dy), abs(dy)), (abs(dx), abs(dx))), mode="edge")[pad + abs(dy) - dy:, pad + abs(dx) - dx:][:g.rows, :g.cols]
    th = np.roll(np.tile(BAYER, (g.rows // 8 + 2, g.cols // 8 + 2)), (5, 2), (0, 1))[:g.rows, :g.cols]
    ground = mix("#0A0428", g.bg, 0.25) if luminance(g.bg) > 0.03 else "#000000"
    for lo, k in ((0.0, deep * 0.55), (0.5, deep)):                           # two depths
        g.put(s * 1.25 > lo + 0.5 * th + 0.02, 0, 0, [mix(c, ground, k) for c in ramp], V)


def _behind(rng, w, h, m, L):
    """Small lumps far behind, on their slow way up or down: the same wax as in front, smaller and slower."""
    from .wax import lamp
    B = lamp(rng, w, h, m, 0.5, 0.42, -0.12 * m, h + 0.12 * m, 0.55)
    M, _F, lum, gl = _melt(B, w, h, m, L, m * 0.0011 * m)
    return M, np.clip(0.15 + 0.35 * np.mgrid[0:h, 0:w][0] / h + 0.55 * lum + 0.3 * gl, 0, 1)


def _melt(B, w, h, m, L, soft):
    """Discs (x, y, size) that melt together into round wax; soft: how readily. -> where it is, the way it faces, light and shine."""
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    Z = np.zeros((h, w))
    for x, y, r in B:                                                         # each only as far as it reaches
        e = math.sqrt(r * r + 22 * soft)
        a, b, c, d = max(0, int(y - e)), min(h, int(y + e) + 2), max(0, int(x - e)), min(w, int(x + e) + 2)
        if a < b and c < d:
            s = (slice(a, b), slice(c, d))
            Z[s] += np.exp(np.minimum((r * r - (xx[s] - x) ** 2 - (yy[s] - y) ** 2) / soft, 60))
    z2 = np.log(Z + 1e-9) * soft
    M = z2 > 0
    if m > 60:                                                                # deep inside, the skin does not show the drops it is made of
        k = np.clip(z2 / (0.050 * m) ** 2 - 0.15, 0, 1)
        z2 = z2 + (_soft(np.maximum(z2, -(0.03 * m) ** 2), max(1, round(m * 0.026))) - z2) * k * k * (3 - 2 * k)
    H_ = np.sqrt(np.clip(z2, 0, None) + 0.3)
    for _ in range(2):                                                        # softer where two meet
        P = np.pad(H_, 1, mode="edge")
        H_ = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] + 2 * H_) / 6
    P = np.pad(H_, 1, mode="edge")
    F = np.stack([-(P[1:-1, 2:] - P[1:-1, :-2]) / 2, -(P[2:, 1:-1] - P[:-2, 1:-1]) / 2, -np.ones((h, w))])
    F /= np.sqrt((F ** 2).sum(0))
    from .geoart61 import _light
    lum, gl, _l = _light(F, L, xx / m, yy / m)
    q = _soft(H_, max(1, round(m * 0.008))) - H_                              # above nought where the skin is hollow: nothing glints in a crease
    gl = gl * np.clip(1.15 - np.maximum(q, 0) / (0.0018 * m + 1e-9), 0, 1)
    return M, F, lum, gl


def _lamp_fill(rng, w, h, m, k, L, tall=False):
    """The inside of a lamp, w x h cells: pools at both ends, wax that rises from them and lumps that float between.
    Gives where the wax is and how light, with the light coming from below as in a real lamp. m: the scale; k: size of the lumps."""
    from . import anim
    if anim.t() is not None:
        return _lamp_live(rng, w, h, m, k, L, tall)
    v = rng.uniform
    M, V, G_ = np.zeros((h, w), bool), np.zeros((h, w)), np.zeros((h, w))
    u = m * 0.3
    boxes = []

    def lay(B, x, y, hw, hh):
        """Balls in cells round (x, y)."""
        pad = m * 0.03
        x0, y0, x1, y1 = max(0, math.floor(x - hw - pad)), max(0, math.floor(y - hh - pad)), min(w, math.ceil(x + hw + pad)), min(h, math.ceil(y + hh + pad))
        if x1 - x0 < 3 or y1 - y0 < 3:
            return
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        P = np.array([((x + a - cx) / u, (y + b - cy) / u, 0.0) for a, b, _c, _q in B])
        r = np.array([q / u for *_a, q in B])
        hit, (lum, gl, _lean, N) = _march(rng, P, r, 0.16 * min(1, max(r) * 2.2) + 0.05, L, x1 - x0, y1 - y0, u)
        yy = (np.mgrid[y0:y1, x0:x1][0] + 0.5) / h
        val = 0.1 + 0.36 * yy + 0.5 * lum + 0.2 * np.clip(N[1], 0, 1) * (0.3 + yy)
        val = np.clip(val, 0, 0.84)
        val = np.clip(val + gl * (1 - val), 0, 1)
        sl = (slice(y0, y1), slice(x0, x1))
        M[sl] |= hit
        V[sl][hit] = val[hit]
    # ---- the pools, with towers that rise out of them
    for end in (1, 0):
        n = max(2, round(w / (m * 0.2)))
        s = -1 if end else 1                                                  # which way out of the pool
        base = h + m * 0.06 if end else -m * 0.08
        B = [(w * i / n + v(-0.03, 0.03) * m, base + s * v(-0.02, 0.03) * m, 0, m * v(0.12, 0.16) * k) for i in range(-1, n + 2)]
        reach = m * 0.14
        N_ = max(1, round(w / m * v(1.4, 2.2))) if not tall else rng.choice([1, 1, 2])
        for i in range(N_):
            if not end and rng.random() < 0.35:
                continue
            x, top, r = w * (i + v(0.3, 0.7)) / N_, m * v(0.2, 0.46) * (1.0 if end else 0.7), m * v(0.05, 0.085) * k
            top = min(top, h * 0.4)
            q = 0.0
            while q < top:                                                    # wide at the foot, thin in the middle, a round head
                t = q / top
                B.append((x + 0.03 * m * math.sin(t * 3 + i), base + s * q, 0, r * (1.5 - 2.2 * t + 1.5 * t * t)))
                q += r * 0.5
            B.append((x + 0.03 * m * math.sin(3 + i), base + s * top, 0, r * 1.35))
            boxes.append((x, base + s * top / 2, r * 2.6, top / 2 + r * 3))
            reach = max(reach, top + r * 1.6)
        cy = base + s * reach / 2
        lay([(a - w / 2, b - cy, c, q) for a, b, c, q in B], w / 2, cy, w / 2 + m * 0.1, reach / 2 + m * 0.14)
        boxes.append((w / 2, base, w, m * 0.24 * k))
    # ---- what floats
    want = max(3, round(w * h / (m * m) * (12 if not tall else 9)))
    F = []
    for i in range(700):
        r = m * k * ((0.115 - 0.085 * min(1, i / 420)) if not tall else (0.13 - 0.09 * min(1, i / 420))) * v(0.8, 1.15)
        up = rng.random() < 0.65
        B, hw, hh = _wax(rng, r, up)
        x, y = v(-hw * 0.2, w + hw * 0.2) if not tall else v(hw, max(hw + 1, w - hw)), v(h * 0.04, h * 0.96)
        g_ = m * 0.022
        if all(abs(x - a) > hw + c + g_ or abs(y - b) > hh + d + g_ for a, b, c, d in boxes):
            boxes.append((x, y, hw, hh))
            F.append((B, x, y, hw, hh))
            if len(F) >= want:
                break
    for q in F:
        lay(*q)
    return M, V


def _one_lamp(g, rng, x, y0, h, cols, L):
    """A lamp standing at y0 + h, its middle at x."""
    nm, top, bot, C = cols
    metal = rng.choice([["#14131C", "#4A4B5C", "#A3A6B8", "#E6E8F0", "#FFFFFF"], ["#3A1A06", "#8A4A12", "#D8952A", "#FFDA78", "#FFFBE0"], [mix(C[1], "#000000", 0.7), mix(C[1], "#000000", 0.4), C[1], mix(C[1], "#FFFFFF", 0.45), "#FFFFFF"]])
    K = [(0.0, 0.052), (0.02, 0.066), (0.15, 0.094), (0.152, 0.101), (0.17, 0.101), (0.172, 0.095), (0.40, 0.128), (0.60, 0.15), (0.70, 0.137), (0.702, 0.146), (0.725, 0.146), (0.727, 0.138), (0.845, 0.085), (0.86, 0.085), (0.985, 0.17), (1.0, 0.176)]
    H_, W_ = round(h), round(h * 0.4)
    t = (np.arange(H_) + 0.5) / H_
    half = np.interp(t, [a for a, _ in K], [b for _, b in K]) * h
    xx = np.arange(W_) + 0.5 - W_ / 2
    s = xx[None, :] / half[:, None]
    all_ = np.abs(s) <= 1
    glass = all_ & (t[:, None] > 0.171) & (t[:, None] < 0.701)
    X0 = round(x - W_ / 2)
    # the light it throws on the wall, and its shadow on the table
    yy, xg = np.mgrid[0:g.rows, 0:g.cols]
    d = np.hypot((xg - x) / (h * 0.5), (yy - y0 - h * 0.45) / (h * 0.6))
    g.V = np.clip(g.V + 0.0, 0, 1)
    E = np.clip((1 - np.hypot((xg - x) / (h * 0.23), (yy - y0 - h * 0.995) / (h * 0.03))) * 2, 0, 1)
    g.dim(E, 0, 0, 0.55)
    sg = -1 if L[0] < 0 else 1
    q = s * sg
    m_ = 0.32 + 0.62 * np.exp(-((q - 0.42) / 0.17) ** 2) + 0.3 * np.exp(-((q + 0.62) / 0.1) ** 2) - 0.3 * np.clip(np.abs(s) - 0.6, 0, 1)
    ring = ((t > 0.151) & (t < 0.171)) | ((t > 0.701) & (t < 0.726)) | (t > 0.984) | (t < 0.02)
    m_ = np.where(ring[:, None], m_ + 0.16, m_ - 0.1 * np.clip((t[:, None] - 0.73) * 4, 0, 1))
    k = max(1, round(h * 0.006))
    g.put(_fat(np.pad(all_, k + 1), k), X0 - k - 1, round(y0) - k - 1, [mix(C[0], "#000000", 0.72)] * 2)
    g.put(all_ & ~glass, X0, round(y0), metal, np.clip(m_, 0, 1))
    r0, r1 = np.where(glass.any(1))[0][[0, -1]]
    c0, c1 = np.where(glass.any(0))[0][[0, -1]]
    G = glass[r0:r1 + 1, c0:c1 + 1]
    tt = np.linspace(0, 1, G.shape[0])[:, None]
    S = s[r0:r1 + 1, c0:c1 + 1]
    dark = luminance(top) < 0.25
    juice = [mix(top, "#000000", 0.25 if dark else 0.0), mix(top, bot, 0.45), mix(bot, "#FFFFFF", 0.06), mix(bot, C[3], 0.55)]
    g.put(G, X0 + c0, round(y0) + r0, juice, np.clip(0.08 + 0.92 * tt ** 1.3 - 0.35 * np.abs(S) ** 3, 0, 1))
    M, V = _lamp_fill(rng, G.shape[1], G.shape[0], h * 0.34, 0.86, L, True)
    g.put(M & G, X0 + c0, round(y0) + r0, C, np.clip(V - 0.18 * np.abs(S) ** 4, 0, 1))
    streak = G & (np.abs(S * sg - 0.74) < 0.055) & (tt > 0.07) & (tt < 0.86) & ~((tt > 0.7) & (tt < 0.74))       # a line of light down the glass
    g.put(streak, X0 + c0, round(y0) + r0, [mix(C[4], "#FFFFFF", 0.6)] * 2)


def lava_flow(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    A = W / H
    lay = ch(["flow", "flow", "lamps", "lamps"])
    want = params.get().background
    pool = [q for q in LAVA if luminance(q[1]) < 0.1] if want == "dark" else [q for q in LAVA if luminance(q[1]) > 0.3] if want in ("white", "light") else LAVA
    nm, top, bot, C = ch(pool)
    g = Grid(W, H, top, ch([230, 260]) if lay == "flow" else 300, 130000 if lay == "flow" else 150000)
    yy, xx = np.mgrid[0:g.rows, 0:g.cols].astype(float)
    m = g.m
    L = _sun(rng)
    full = np.ones((g.rows, g.cols), bool)
    if lay == "flow":
        ty = yy / g.rows
        ground, V0 = [mix(top, "#000000", 0.4), top, mix(top, bot, 0.5), bot, mix(bot, C[3], 0.35)], np.clip(0.22 + 0.78 * ty ** 1.2, 0, 1)
        g.put(full, 0, 0, ground, V0)
        far = [mix(mix(top, bot, 0.5), c, t) for c, t in ((C[0], 0.55), (C[1], 0.4), (C[2], 0.42), (C[3], 0.4), (C[3], 0.6))]               # lumps further back, small, dim and soft
        from . import anim
        live = anim.t() is not None
        if live:                                                              # they drift as well, slower than the wax in front
            g.put(*(lambda q: (q[0], 0, 0, far, q[1]))(_behind(rng, g.cols, g.rows, m, L)))
        D = []
        for _ in range(0 if live else round(60 * g.rows * g.cols / (m * m))):
            r = m * v(0.02, 0.06)
            B, hw, hh = _wax(rng, r, True)
            x, y = v(0, g.cols), v(0.15, 0.85) * g.rows
            if any(abs(x - a) < hw + c + m * 0.03 and abs(y - b) < hh + d + m * 0.03 for a, b, c, d in D) or len(D) > 9 * g.rows * g.cols / (m * m):
                continue
            D.append((x, y, hw, hh))
            w_, h_ = math.ceil(hw * 2) + 4, math.ceil(hh * 2) + 4
            u = m * 0.3
            hit, (lum, gl, _l, N) = _march(rng, np.array([(a / u, b / u, 0.0) for a, b, _c, _q in B]), np.array([q / u for *_a, q in B]), 0.07, L, w_, h_, u)
            g.put(hit, round(x - w_ / 2), round(y - h_ / 2), far, np.clip(0.15 + 0.35 * y / g.rows + 0.55 * lum, 0, 1))
        M, V = _lamp_fill(rng, g.cols, g.rows, m, ch([0.9, 1.0, 1.15]), L)
        _shadow(g, M, L, ground, V0)
        g.put(M, 0, 0, C, V)
        bg = top
    else:
        n = max(1, round(A * 2.1)) if A < 2 else max(4, round(A * 1.9))
        rows = 2 if A < 0.6 else 1
        n = 2 if A < 0.6 else n
        bg = ch(["#2A1748", "#12263F", "#FFB84A", "#F7D9C4", "#E8506A", "#1F6F6A", "#F3E3FA", "#3A1030"]) if want == "palette" else "#14101F" if want == "dark" else "#FFFFFF" if want == "white" else "#F7EBDC" if want == "light" else top
        glow = mix(bg, "#FFE9B0" if luminance(bg) > 0.3 else C[2], 0.3)
        g.ramps[0] = [mix(bg, "#0A0420", 0.6), mix(bg, "#0A0420", 0.3), bg, mix(bg, glow, 0.5), glow]
        cw, rh = g.cols / n, g.rows / rows
        h = min(rh * 0.84, cw / 0.4)
        g.V = np.zeros((g.rows, g.cols)) + 0.5
        spots = [(cw * (i + 0.5), rh * j + (rh - h) * 0.42) for j in range(rows) for i in range(n)]
        for x, y in spots:                                                    # the wall is lit round every lamp
            g.V = np.maximum(g.V, np.clip(1.08 - 0.62 * np.hypot((xx - x) / (h * 0.42), (yy - y - h * 0.46) / (h * 0.55)), 0.5, 1))
        for j in range(rows):                                                 # the table they stand on
            y1 = round(rh * j + (rh - h) * 0.42 + h * 0.965)
            y2 = g.rows if j == rows - 1 else min(g.rows, y1 + round(h * 0.07))
            tab = ch(["#5A2E1E", "#3B2A55", "#C2643A", "#22334F"]) if luminance(bg) > 0.12 else mix(bg, "#FFFFFF", 0.16)
            T = np.zeros((g.rows, g.cols), bool)
            T[y1:y2] = True
            g.put(T, 0, 0, [mix(tab, "#000000", 0.6), mix(tab, "#000000", 0.3), tab, mix(tab, C[3], 0.35)], np.clip(0.66 + 0.4 * np.max([np.exp(-((xx - x) / (h * 0.2)) ** 2) for x, _y in spots], 0) - 0.3 * (yy - y1) / max(1, y2 - y1), 0, 1))
        sets = rng.sample(LAVA, len(LAVA))
        same = rng.random() < 0.15
        for i, (x, y) in enumerate(spots):
            _one_lamp(g, rng, x, y, h, (nm, top, bot, C) if same else sets[i % len(sets)], L)
    doc = Doc(W, H, bg)
    g.finish(doc)
    title = (f"Dithered 3D Lava Lamp Background, Glowing Wax Blobs Rising, Stretching And Dripping In {nm} Colors, Retro 70s Liquid Shapes With Pixel Gradient" if lay == "flow" else
             "Retro Lava Lamps On A Table, Glowing 3D Wax Blobs In Glass, Dithered Pixel Shading, Groovy 70s Home Decor Illustration")
    info = _out("lava_flow", "Dithered Lava Lamp" if lay == "flow" else "Retro Lava Lamps", title, ["Dithered Lava Lamp Background" if lay == "flow" else "Retro 70s Lava Lamps", "Glowing Wax Blobs", "Retro Pixel Gradient Wallpaper"], "Wax that rises, stretches and drips in dithered light.",
                ["lava lamp", "lamp", "liquid", "wax", "blob", "dither", "3d", "pixel", "gradient", "retro", "70s", "groovy", "glowing", "abstract", "psychedelic"], C[1:4], bg)
    info["own_page"] = True
    return doc, info


# ---------------------------------------------------------------- chrome and glass
def _smooth_balls(rng, kinds):
    """Shapes with an even skin, since a mirror shows every bump."""
    v = rng.uniform
    k = rng.choice(kinds)
    if k == "ring":
        q, w, p = rng.choice([2, 3]), v(0.02, 0.07), v(0, TAU)
        return [((0.62 + w * math.sin(q * a + p)) * math.cos(a), (0.62 + w * math.sin(q * a + p)) * math.sin(a), 0.0, 0.25 + 0.05 * math.sin(a + p)) for a in (TAU * i / 26 for i in range(26))], 0.16
    if k == "worm":
        a, b, p = v(0.85, 1.0), v(0.28, 0.46), v(0, TAU)
        return [(a * (i / 12 - 1), b * math.sin(i * 0.26 + p), 0.0, 0.24 + 0.07 * math.sin(i * 0.2 + p)) for i in range(25)], 0.18
    if k == "arms":
        n, B = rng.randint(3, 5), [(0, 0, 0, v(0.34, 0.42))]
        for i in range(n):
            t, L = TAU * i / n + v(-0.2, 0.2), v(0.66, 0.86)
            e = v(0.17, 0.25)
            B += [(L * q * math.cos(t), L * q * math.sin(t), 0, 0.15 + (e - 0.15) * q ** 3) for q in (0.4, 0.55, 0.7, 0.85, 1.0)]
        return B, 0.26
    if k == "drop":
        w = v(-0.035, 0.035)
        return [(0, 0.3, 0, v(0.46, 0.54))] + [(w * i * i * 0.125, 0.3 - 0.055 * i, 0, 0.47 * 0.95 ** i) for i in range(1, 23)], 0.16
    if k == "bean":
        q = v(0.32, 0.5)
        return [(-q, v(-0.1, 0.1), 0, v(0.36, 0.48)), (q, v(-0.1, 0.1), 0, v(0.34, 0.5)), (0, v(-0.12, 0.12), 0, 0.34)], 0.34
    n = rng.randint(3, 5)                                                     # a lump
    t0 = v(0, TAU)
    return [(0, 0, 0, 0.44)] + [(v(0.3, 0.48) * math.cos(t0 + TAU * i / n + v(-0.3, 0.3)), v(0.3, 0.48) * math.sin(t0 + TAU * i / n + v(-0.3, 0.3)), v(-0.1, 0.1), v(0.28, 0.42)) for i in range(n)], 0.36


def mirror_blobs(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    glass = rng.random() < 0.5
    want = params.get().background
    G_ = [("#F4EBDD", "#1D2BD6", "#FF5A36"), ("#FFFFFF", "#17131C", "#FF3D8B"), ("#15122B", "#FFD23C", "#2FD0E8"), ("#FFD23C", "#E8304A", "#17131C"), ("#BFE9F2", "#0F3FA8", "#FFFFFF"), ("#F7B8D0", "#7A1FA8", "#FFE36E"), ("#F3EFE2", "#0E7A5F", "#FF9A2E"), ("#FFC9A8", "#2A1E7A", "#FF4F6D")]
    F_ = ["#FF6A3C", "#3D5BFF", "#FF9EC6", "#C8F03C", "#15131C", "#FFD23C", "#B8A4FF", "#7FE3E0", "#F2ECE0", "#E8304A"]
    fits = lambda c: want == "palette" or (luminance(c) < 0.1 if want == "dark" else luminance(c) > 0.55)
    bg, P1, P2 = ch([q for q in G_ if fits(q[0])] or G_) if glass else (ch([q for q in F_ if fits(q)] or F_), None, None)
    if want == "white":
        bg = "#FFFFFF"
    g = Grid(W, H, bg, 290, 165000)
    yy, xx = np.mgrid[0:g.rows, 0:g.cols].astype(float)
    L = _sun(rng)
    m, A = g.m, max(g.cols, g.rows) / g.m
    if glass:
        kind, s, t = ch(["stripes", "stripes", "checks", "rings", "waves", "dots"]), m / ch([13, 16, 19]), v(0, math.pi)
        cx, cy = g.cols * v(0.3, 0.7), g.rows * v(0.3, 0.7)

        def pat(x, y):
            a, b = (x * math.cos(t) + y * math.sin(t)) / s, (-x * math.sin(t) + y * math.cos(t)) / s
            if kind == "checks":
                q = (np.floor(a) + np.floor(b)) % 2
                return np.where(q == 0, 0, np.where(np.floor(b) % 4 == 1, 2, 1)).astype(int)
            if kind == "dots":
                i, j = np.floor(a / 1.3), np.floor(b / 1.3)
                q = (a / 1.3 - i - 0.5) ** 2 + (b / 1.3 - j - 0.5) ** 2 < 0.115
                return np.where(q, np.where((i + j) % 3 == 0, 2, 1), 0).astype(int)
            q = a if kind == "stripes" else np.hypot(x - cx, y - cy) / s if kind == "rings" else (y + s * 0.9 * np.sin(x / m * 9)) / s
            q = np.floor(q * 2) % 6
            return np.where(q % 2 == 0, 0, np.where(q == 3, 2, 1)).astype(int)
        K = pat(xx, yy)
        cols3 = [bg, P1, P2]
        for i in (1, 2):
            g.put(K == i, 0, 0, [mix(cols3[i], "#120A30", 0.6), mix(cols3[i], "#120A30", 0.3), cols3[i]])
        g.ramps[0] = [mix(bg, "#120A30", 0.6), mix(bg, "#120A30", 0.3), bg]
    # ---- where they lie: well spread, whole, the first ones big
    S = []
    n = round(ch([4, 5, 7] if glass else [4, 6, 8, 11]) * min(2.2, max(1, A / 1.4)))
    r0 = m * min(0.4, 0.62 / math.sqrt(n / max(1, A / 1.2)))
    for i in range(3000):
        r = r0 * (1.12 - 0.55 * i / 3000) * v(0.85, 1.1)
        x, y = v(r * 0.95, g.cols - r * 0.95), v(r * 0.95, g.rows - r * 0.95)
        if all(math.hypot(x - a, y - b) > (r + c) * 0.98 for a, b, c in S):
            S.append((x, y, r))
            if len(S) >= n:
                break
    chrome = ch([("Chrome", ["#0E1230", "#2B3A78", "#7D93C8", "#D3E0F2", "#FFFFFF"]), ("Silver", ["#101014", "#44464F", "#9A9DA8", "#DADCE2", "#FFFFFF"]), ("Silver", ["#101014", "#44464F", "#9A9DA8", "#DADCE2", "#FFFFFF"]), ("Gold", ["#2A1204", "#7A3E08", "#D8901A", "#FFD75A", "#FFFBE0"]),
                 ("Pink Chrome", ["#2A0A3A", "#8A1F7A", "#F05AA8", "#FFC0DA", "#FFFFFF"]), ("Rose Gold", ["#3A1420", "#8E3F44", "#DE8F82", "#FBD3C2", "#FFF8F2"]), ("Purple Chrome", ["#140830", "#43209A", "#8E66F0", "#D3C2FF", "#FFFFFF"])])
    far = lambda a, b: sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))
    if not glass and far(chrome[1][2], bg) < 170:                             # a metal the colour of the page would be lost
        bg = max(F_ if want == "palette" else [bg], key=lambda c: far(c, chrome[1][2]) + v(0, 160))
        g.bg, g.ramps[0] = bg, [mix(bg, "#120A30", 0.45), mix(bg, "#1B1436", 0.24), bg]
    for x, y, r in S:
        B, k = _smooth_balls(rng, ["lump", "lump", "bean", "drop", "ring"] if glass else ["lump", "lump", "lump", "bean", "drop", "drop", "ring", "worm", "arms"])
        P, q = np.array([a[:3] for a in B], float), np.array([a[3] for a in B], float)
        t2 = v(0, TAU)
        c, s2 = math.cos(t2), math.sin(t2)
        P[:, 0], P[:, 1] = P[:, 0] * c - P[:, 1] * s2, P[:, 0] * s2 + P[:, 1] * c
        P -= ((P - q[:, None]).min(0) + (P + q[:, None]).max(0)) / 2
        f = 0.93 / max(np.hypot(P[:, 0], P[:, 1]) + q)
        n_ = round(2.1 * r)
        hit, (lum, gl, lean, N) = _march(rng, P * f, q * f, k * f, L, n_, n_, n_ / 2.1, 0.0)
        x0, y0 = round(x - n_ / 2), round(y - n_ / 2)
        z = np.clip(-N[2], 0, 1)
        g.cast(hit, x0, y0, -L[0] * r * 0.26, -L[1] * r * 0.26, max(1, round(r * 0.08)), 0.62)
        gl = np.clip(gl * 1.5 - 0.2, 0, 1)
        if not glass:
            # the way a studio shows in metal: a pale sky that ends in a bright line, dark ground below it that lightens again
            e = N[1] + 0.13 * np.sin(N[0] * 3.1 + 0.7) + 0.05 * np.sin(N[0] * 6.5)
            sky = 0.93 - 0.52 * np.clip(-e / 0.62, 0, 1) ** 0.8 + 0.42 * np.clip((-e - 0.62) / 0.4, 0, 1)
            land = 0.03 + 0.6 * np.clip(e / 0.75, 0, 1) ** 1.25
            val = np.where(e < 0, sky, land)
            val = np.where((e > -0.045) & (e <= 0.0), 1.0, val)
            g.put(hit, x0, y0, chrome[1], np.clip(val + gl, 0, 1))
            low = hit & (e > 0.66) & (gl < 0.3)                               # the page shines back from underneath
            tint = [chrome[1][1], chrome[1][2], mix(chrome[1][2], bg, 0.5), mix(bg, "#FFFFFF", 0.22) if luminance(bg) > 0.03 else chrome[1][2]]
            g.put(low, x0, y0, tint, np.clip(np.clip(land * 4 / 3, 0, 1) + 1.1 * (e - 0.66), 0, 1))
        else:                                                                 # what lies behind, bent as through a thick lens
            Y, X = np.mgrid[0:n_, 0:n_].astype(float)
            bend = r * 0.6 * (1 - 0.4 * z)
            I = pat(X + x0 - N[0] * bend, Y + y0 - N[1] * bend)
            lit = np.clip(N[0] * -L[0] + N[1] * -L[1], -1, 1)                 # light gathers on the side away from the lamp
            sh = np.clip(0.52 + 0.46 * lit * (1 - z) ** 0.6 + 0.1 * z, 0, 1) * np.clip((z + 0.06) * 3.6, 0.12, 1)
            for i in range(3):
                g.put(hit & (I == i), x0, y0, [mix(cols3[i], "#120A30", 0.72), mix(cols3[i], "#120A30", 0.2), mix(cols3[i], "#FFFFFF", 0.14 if luminance(cols3[i]) > 0.03 else 0.2), mix(cols3[i], "#FFFFFF", 0.6)], np.clip(sh, 0, 1))
            g.put(hit & (gl > 0.35), x0, y0, ["#FFFFFF"] * 2)
            g.put(hit & (z < 0.46) & (z > 0.3) & (lit > 0.5), x0, y0, [mix(bg, "#FFFFFF", 0.8)] * 2)
    doc = Doc(W, H, bg)
    g.finish(doc)
    nm = "Clear Glass" if glass else f"Liquid {chrome[0]}"
    title = f"{nm} 3D Blobs {'Bending A Bold Pattern' if glass else 'With Mirror Reflections'}, Dithered Pixel Shading, Retro Y2K Abstract Shapes Background"
    info = _out("mirror_blobs", f"{nm} Blobs", title, [f"{nm} Blobs", "Dithered Liquid Metal" if not glass else "Refracted Pattern Blobs", "Y2K 3D Shapes"], "Mirror or glass blobs in dithered light.",
                ["glass" if glass else "chrome", "liquid", "blob", "3d", "dither", "pixel", "y2k", "reflection" if not glass else "refraction", "abstract", "retro", "shiny", "metal" if not glass else "lens"], [P1, P2, bg] if glass else chrome[1][1:4], bg)
    info["own_page"] = True
    return doc, info


STYLES = {"blob_folk": "Blob creatures (retro cartoon eyes)", "blob_type": "Blob letters (puffy, melting)", "blob_poster": "Brutalist blob poster", "lava_flow": "Dithered lava lamp", "mirror_blobs": "Chrome and glass blobs"}
GENERATORS = {"blob_folk": blob_folk, "blob_type": blob_type, "blob_poster": blob_poster, "lava_flow": lava_flow, "mirror_blobs": mirror_blobs}
