"""Grindcore that drips, thick like honey (own designs): the second engine for liquid letterings, beside the one of vsg/geoart104.py.

Every drop is reckoned, not drawn along a curve: it gathers at the end of a strand until it is too heavy, is held back by a thread that gets
thinner the longer it is, tears off, falls as things fall, and goes into the pool with a splash and rings. What is left of the thread
springs back, and small drops are left where it tore. The shapes are kept as distances and run together with a round fillet; the surface is
puffed up from the outline as a skin would be, mirrors a studio with two lamps, and bends what is seen through it."""
import functools
import math
import random

import numpy as np

from . import anim, params

TAU = math.tau
G = 1.7                                                                       # how hard things fall, in short sides a second a second


def plan(rng, wide, more=1.0):
    v, ch = rng.uniform, rng.choice
    return dict(mode="pour", to="down", many=max(1, round(ch([9, 11, 14]) * wide ** 0.6 * more)), beat=v(4.5, 6.0), fat_=v(0.027, 0.037), pool=v(0.045, 0.085), kind=ch(["gloss", "gloss", "clear", "clear", "chrome", "wax", "glow"]))


@functools.lru_cache(maxsize=256)
def _fall(R, way, sticky):
    """The life of a drop of size R once it is too heavy, step by step: (when the thread tears, how long it was, how fast the drop was, when it has gone the whole way)."""
    dt, L, u, t = 1 / 240, 0.9 * R, 0.0, 0.0
    A0, path = 0.42 * R, [0.0]
    torn = None
    while t < 6 and L < way + 0.9 * R:
        thin = A0 * math.sqrt(0.9 * R / L)                                    # the thread keeps its volume: longer is thinner
        hold = 0.0 if torn else sticky * (thin / R) ** 2 * u / L
        u += (G - hold) * dt
        L += u * dt
        t += dt
        path.append(L - 0.9 * R)
        if not torn and L > 6.5 * R + 0.05:
            torn = (t, L, u)
    return torn or (t, L, u), t, np.array(path, np.float32)


def _join(S, Q, box, k):
    """Q joins S inside the box, with a round fillet of k where they meet."""
    j0, j1, i0, i1 = box
    P = S[j0:j1, i0:i1]
    h = np.clip(k - np.abs(P - Q), 0, None) / k
    S[j0:j1, i0:i1] = np.maximum(P, Q) + h * h * k * 0.25


def orbits(d, ask, mode):
    """Which blobs go round the word: d["balls"] = [(ring, where on it, size, how far out, wobble)]. (Dice of its own: nothing else changes.)"""
    g = random.Random(d["seed"] + 9)
    how = ask.lq_orbit if ask.lq_orbit in ("none", "few", "some", "many") else g.choice(["none", "few", "some", "some", "many"]) if mode == "pour" else "none"
    path = ask.lq_path if ask.lq_path in ("ring", "cross", "through") else g.choice(["ring", "cross", "cross", "through"])
    n = {"none": 0, "few": 3, "some": 6, "many": 10}[how]
    rings = 1 if path == "ring" else 2
    d["path"], d["tilt"], d["round"] = path, g.uniform(0.18, 0.42) * g.choice([-1, 1]), g.uniform(10, 13)
    d["balls"] = [(i % rings, (i // rings + g.uniform(-0.16, 0.16)) / max(1, math.ceil(n / rings)) + (i % rings) * 0.13, g.uniform(0.038, 0.072) * (0.86 if n > 8 else 1) * ask.lq_ball, g.uniform(0.92, 1.10), g.uniform(0, 1)) for i in range(n)]


def where(d, T):
    """The blobs at this moment, in page lengths: [(x, y, size, the way it goes x, y, how far it is drawn out)]."""
    from .metalfin import bounds
    from .overprint import SC
    if not d["balls"]:
        return []
    m = min(d["W"], d["H"])
    x0, y0, x1, y1 = (q / SC / m for q in bounds(d["U"]))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = min((x1 - x0) / 2 + 0.05, d["W"] / m * 0.46), min((y1 - y0) / 2, 0.42 * d["H"] / m)
    k = anim.per_loop(d["round"] / d["speed"])

    def at(ring, p, far, z, t):
        a = TAU * (p + (k * t if ring == 0 else -k * t))
        if d["path"] == "through":                                            # a loop that comes through the middle of the word twice
            u, v = far * rx * math.cos(a), 0.62 * far * ry * math.sin(2 * a)
            v = v if ring == 0 else -v
        else:
            flat = 0.62 if d["path"] == "ring" else 0.72
            u, v = far * rx * math.cos(a), far * ry * flat * math.sin(a)
        c = d["tilt"] if ring == 0 else -d["tilt"]
        near = 1 + 0.20 * math.sin(a)                                         # it comes towards us below and goes away above
        return cx + u * math.cos(c) - v * math.sin(c), cy + u * math.sin(c) + v * math.cos(c) + 0.012 * math.sin(TAU * (2 * k * t + z)), near
    out = []
    for ring, p, r, far, z in d["balls"]:
        (x, y, near), (x2, y2, _n) = at(ring, p, far, z, T), at(ring, p, far, z, T + 1e-3)
        u, v = x2 - x, y2 - y
        q = math.hypot(u, v) + 1e-9
        out.append((x, y, r * near, u / q, v / q, 1.10 + 0.22 * min(1.0, q * 1e3 / 4) + 0.05 * math.sin(TAU * (3 * k * T + z))))
    return out


class Sheet:
    """The page as distances to the edge of the liquid (above 0: inside)."""

    def __init__(o, S, x, y):
        o.S, o.x, o.y, o.m = S, x, y, 1 / (y[1, 0] - y[0, 0])

    def cone(o, ax, ay, ra, bx, by, rb, k):
        """A round stick from a to b, ra and rb thick."""
        if max(ra, rb) < 0.0004:
            return
        r = max(ra, rb) + 0.058                                               # (well beyond the widest fillet: its rim must never be seen)
        i0, i1 = np.searchsorted(o.x[0], (min(ax, bx) - r, max(ax, bx) + r))
        j0, j1 = np.searchsorted(o.y[:, 0], (min(ay, by) - r, max(ay, by) + r))
        if i1 <= i0 or j1 <= j0:
            return
        x, y = o.x[:, i0:i1] - ax, o.y[j0:j1] - ay
        dx, dy = bx - ax, by - ay
        q = np.clip((x * dx + y * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        _join(o.S, ra + (rb - ra) * q - np.hypot(x - q * dx, y - q * dy), (j0, j1, i0, i1), k)

    def ball(o, x, y, r, k, tall=1.0):
        if r > 0.0004:
            e = r * (tall - 1)
            o.cone(x, y - e, r / math.sqrt(tall), x, y + e * 0.4, r / tall ** 0.25, k)


def _strands(d, H, origins):
    """What stays the same about every place where it drips."""
    if "strands" not in d:
        g = random.Random(d["seed"] + 5)
        d["strands"] = [dict(x=x, y=(H - y if d["up"] else y) - 0.006, ph=ph, R=d["fat_"] * big, long=(g.uniform(0.0, 0.05) if g.random() < 0.45 else g.uniform(0.07, 0.26)), slow=g.uniform(0.8, 1.35), sticky=g.uniform(5, 13),
                             bits=[(g.uniform(0.15, 0.9), g.uniform(0.10, 0.20)) for _ in range(g.choice([1, 2, 2, 3]))], spray=[(g.choice([-1, 1]) * g.uniform(0.08, 0.32), g.uniform(0.32, 0.62), g.uniform(0.10, 0.2)) for _ in range(g.choice([2, 3, 4]))])
                        for x, y, _wx, _wy, ph, big in origins]
    return d["strands"]


def _liquid(d, D, x, y, wide, H, T):
    """All of it at one moment, as distances; and how much of the letters' colour has gone out of them (0..1)."""
    from .geoart104 import _origins, _shift
    m = 1 / (y[1, 0] - y[0, 0])
    lip = max(1, round(0.007 * min(1.6, d["fat_"] / 0.024) * m))              # it hangs a little under every edge
    low = np.full_like(D, -1.0)
    low[lip:] = D[:-lip] - 0.35 * lip / m
    k = 0.006
    h = np.clip(k - np.abs(D - low), 0, None) / k
    S = (np.maximum(D, low) + h * h * k * 0.25).astype(np.float32)
    sheet = Sheet(S, x, y)
    level = H - d["pool"] if d["pools"][1] else None
    a, b, pa, pb = d["wob"]
    k6 = anim.per_loop(6 / d["speed"])
    lift = 0.005 * np.sin(a * x[0] + pa + TAU * k6 * T) + 0.003 * np.sin(1.9 * b * x[0] + pb - TAU * 2 * k6 * T)
    soaked = np.zeros_like(S)
    for q in _strands(d, H, _origins(d, wide, H)):
        R, x0, y0 = q["R"], q["x"], q["y"]
        n = anim.per_loop(d["beat"] * q["slow"] / d["speed"])
        per = anim.seconds() / n * d["speed"]
        room = (level if level is not None else H + 4 * R) - y0
        long = min(q["long"], max(0.0, room - 5 * R))
        ye = y0 + long                                                        # the end of the strand
        way = max(2 * R, room - long)
        home = x0, ye
        ox, oy = _shift(d, x0, H - y0 if d["up"] else y0)                     # the word is turned: what hangs from it goes with it
        oy = -oy if d["up"] else oy
        x0, y0, ye = x0 + ox, y0 + oy, ye + oy
        (tt, Lt, ut), ti, path = _fall(round(R, 4), round(way, 3), q["sticky"])
        grow = max(1.2, per - ti - 0.9)                                       # gathers for as long as there is time
        rate = max(1.0, (grow + ti + 0.9) / per)
        s = ((n * T + q["ph"]) % 1.0) * per * rate
        fat = 0.40 * R
        near = np.exp(-(((x - x0) / 0.045) ** 2 + ((y - y0 + 0.02) / 0.06) ** 2))
        np.maximum(soaked, near, out=soaked)
        full = min(1.0, s / grow)
        back = math.exp(-max(0.0, s - grow - tt) / 0.22) if s > grow + tt else 1.0
        swing = 0.10 * R * math.sin(TAU * (T * k6 + q["ph"]))
        # ---- the strand, with a bead that slides down it while the next drop gathers
        sheet.cone(x0, y0 - 0.4 * R, fat * 1.25, x0 + swing, ye, fat * 0.72, 0.022)
        if long > 0.05 and full < 0.8:
            z = (full / 0.8) ** 1.6
            sheet.ball(x0 + swing * z, y0 + long * z, R * 0.62 * math.sin(math.pi * min(1, z * 0.9 + 0.1)) ** 0.5, 0.014, 1.5)
        if s <= grow:
            e = full * full * (3 - 2 * full)
            r = R * (0.46 + 0.54 * e ** (1 / 3))
            sheet.ball(x0 + swing, ye + 0.9 * R * e, r, 0.016, 1 + 0.12 * e)
        else:
            f = s - grow
            L = float(np.interp(f * 240, np.arange(len(path)), path))
            free = min(1.0, max(0.0, L / way))                                # (a drop that falls forgets it on its way)
            hang, x0, yd = x0, x0 - ox * free, ye + 0.9 * R + L - oy * free
            if f < tt:                                                        # held by its thread
                thin = 0.42 * R * math.sqrt(0.9 * R / (L + 0.9 * R)) * (1 - 0.75 * (f / tt) ** 5)
                mid = (ye + yd) / 2
                sheet.cone(hang + swing, ye, fat * (1 - 0.25 * f / tt), x0, mid, thin, 0.016)
                sheet.cone(x0, mid, thin, x0, yd - 0.6 * R, thin * 1.5, 0.010)
                sheet.ball(hang + swing, ye, R * (0.60 - 0.12 * f / tt), 0.014)
                sheet.ball(x0, yd, R, 0.022, 1.15)
            else:
                g = f - tt
                rest = 0.42 * Lt * math.exp(-g / 0.07) * abs(math.cos(min(g, 0.5) * 9))        # springs back
                sheet.cone(hang + swing, ye, fat * 0.8, hang + swing, ye + rest, fat * 0.45, 0.014)
                sheet.ball(hang + swing, ye + rest * back, R * (0.46 + 0.05 * math.exp(-g / 0.2) * math.sin(22 * g)), 0.014)
                if f < ti:
                    tail = 0.5 * Lt * math.exp(-g / 0.06)
                    sheet.cone(x0, yd - tail - 0.8 * R, 0.10 * R, x0, yd - 0.2 * R, 0.75 * R, 0.012)
                    sheet.ball(x0, yd, R, 0.012, 1 + 0.16 * math.exp(-g / 0.25) * math.cos(16 * g))      # it wobbles as it falls
                for at, w in q["bits"]:                                       # small drops where the thread tore
                    yb = ye + at * Lt * 0.8 + 0.25 * ut * at * g + G / 2 * g * g
                    if yb < (level if level is not None else H) + R:
                        sheet.ball(x0, yb, R * w * min(1, g / 0.05), 0.005)
        x0 = home[0]
        # ---- into the pool: a dent, a jet that jumps back, rings that run away, and a little spray
        if level is not None and s > grow + ti:
            g = s - grow - ti
            size = R / 0.026
            far = np.abs(x[0] - x0)
            die = math.exp(-g / 0.45) * max(0.0, 1 - g / 1.6)
            lift += size * die * (0.030 * math.sin(9.5 * g) * np.exp(-(far / 0.022) ** 2) * (1 if g > 0.33 else -0.6) + 0.011 * np.exp(-((far - 0.42 * g) / 0.028) ** 2) - 0.007 * np.exp(-((far - 0.42 * g + 0.055) / 0.030) ** 2))
            for vx, vy, w in q["spray"]:
                yb = level - vy * size ** 0.5 * g + G / 2 * g * g
                if yb < level + 0.02 and g > 0.02:
                    sheet.ball(x0 + vx * g, yb, R * w, 0.006)
    if level is not None:
        j0 = max(0, int((level - 0.12) * m))
        _join(S, np.clip(y[j0:] - level + lift[None], -1, 0.08), (j0, S.shape[0], 0, S.shape[1]), 0.026)
    if d["pools"][0]:
        j1 = int(0.16 * m)
        top = 0.032 + 0.012 * np.sin(b * x[0] + pb - TAU * k6 * T) + 0.02 * (0.5 + 0.5 * np.sin(2.3 * a * x[0] + pa)) ** 3
        _join(S, np.clip(top[None] - y[:j1], -1, 0.08), (0, j1, 0, S.shape[1]), 0.026)
    B = None
    if d["balls"]:                                                            # the blobs that go round: one body among themselves, then one with all the rest
        B = np.full_like(S, -1.0)
        blobs = Sheet(B, x, y)
        for bx, by, r, ux, uy, long in where(d, T):
            if d["up"]:
                by, uy = H - by, -uy
            e = r * (long - 1) * 1.5
            blobs.cone(bx - ux * e, by - uy * e, r * 0.90, bx + ux * e * 0.7, by + uy * e * 0.7, r, 0.055)
        _join(S, B, (0, S.shape[0], 0, S.shape[1]), 0.034)                    # it reaches out for the letters before it touches them, and lets go late
    return S, soaked, B


def _blur(M, s):
    if s < 0.3:
        return M
    try:
        import cv2
        f = max(1, int(s / 6))                                                # (a wide blur is as good on a smaller picture)
        if f > 1:
            h, w = M.shape
            q = cv2.resize(M, (max(2, w // f), max(2, h // f)), interpolation=cv2.INTER_AREA)
            q = cv2.resize(cv2.GaussianBlur(q, (0, 0), s / f, borderType=cv2.BORDER_REPLICATE), (w, h), interpolation=cv2.INTER_LINEAR)
            return cv2.GaussianBlur(q, (0, 0), 0.6 * f, borderType=cv2.BORDER_REPLICATE)
        return cv2.GaussianBlur(M, (0, 0), s, borderType=cv2.BORDER_REPLICATE)
    except ImportError:
        n = max(1, int(round(s)))
        for ax in (0, 1):
            for _ in range(3):
                P = np.pad(M, [(n + 1, n) if q == ax else (0, 0) for q in (0, 1)], mode="edge").cumsum(ax, dtype=np.float64)
                M = ((P[2 * n + 1:] - P[:-2 * n - 1]) if ax == 0 else (P[:, 2 * n + 1:] - P[:, :-2 * n - 1])) / (2 * n + 1)
        return M.astype(np.float32)


_step = lambda v, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((v - a) / (b - a), 0, 1))


def show(d, w, h):
    """This moment on w x h places, as geoart104._show tells it: (how much is covered, its light, how much is the letters', how near, its shadow)."""
    from .geoart104 import _far_now
    m, H, wide = min(w, h), h / min(w, h), w / min(w, h)
    T = anim.t() or 0.0
    D = _far_now(d, w, h)
    D = D[::-1].copy() if d["up"] else D
    x = (np.arange(w, dtype=np.float32)[None] + 0.5) / m
    y = (np.arange(h, dtype=np.float32)[:, None] + 0.5) / m
    S, soaked, B = _liquid(d, D, x, y, wide, H, T)
    if params.get().fx_bare == "balls":                                       # the letters alone
        S, soaked, B = D.astype(np.float32).copy(), soaked * 0, None
    if d["up"]:
        S, D, soaked, B = S[::-1], D[::-1], soaked[::-1], None if B is None else B[::-1]
    cover = np.clip(S * m + 0.5, 0, 1).astype(np.float32)
    # ---- puffed up: a skin over the outline, steep at the rim and flat over wide places
    Z = np.zeros_like(cover)
    for s, a in ((0.004, 0.6), (0.010, 1.0), (0.024, 1.1)):
        Z += a * s * np.clip(2 * _blur(cover, s * m) - 1, 0, None)
    Z = _blur(np.sqrt(Z * 0.030) * cover, max(0.6, 0.0016 * m)) * 1.9 * d["high"]
    inside = 0.0 if B is None else _step(B, -0.034, 0.002)
    if B is not None:                                                         # inside a blob the letters still stand out, as ridges under its skin
        Z = Z + inside * _blur((1 - np.exp(-np.clip(D, 0, None) / 0.008)).astype(np.float32), 0.0020 * m) * 0.030 * d["high"]
    gy, gx = np.gradient(Z)
    nx, ny = -gx * m, -gy * m
    n = 1 / np.sqrt(nx * nx + ny * ny + 1)
    nx, ny = nx * n, ny * n
    rx, ry, rz = 2 * n * nx, 2 * n * ny, 2 * n * n - 1                        # where the eye is led to
    su, b = d["sun"], d["shine"]
    lit = np.clip(0.48 * su * nx - 0.60 * ny + 0.64 * n, 0, 1)
    rim = (1 - n) ** 2.2
    box = _step(0.20 - np.abs(rx - 0.42 * su), -0.035, 0.035) * _step(0.15 - np.abs(ry + 0.56), -0.035, 0.035)     # a window, and a long lamp on the other side
    lamp = _step(0.07 - np.abs(rx + 0.74 * su), -0.04, 0.04) * _step(0.42 - np.abs(ry - 0.05), -0.15, 0.15)
    floor = _step(ry, 0.35, 0.95)
    hollow = 1 - 0.9 * _step(_blur(Z, 0.007 * m) - Z, 0.0, 0.0018 * d["high"])           # where it is hollow, as at the foot of a drop in the pool, no lamp shines
    if d["pools"][1]:                                                         # (nor in hard patches on the mounds in the pool)
        v = y[::-1] if d["up"] else y
        hollow = hollow * (1 - 0.8 * _step(v, H - d["pool"] - 0.035, H - d["pool"] - 0.005))
    box, lamp = box * hollow, lamp * hollow
    thin = np.exp(-Z / 0.012)

    def light(how):
        if how == "chrome":
            sky = 0.93 - 0.50 * _step(-ry, 0.0, 0.85)
            land = 0.05 + 0.62 * _step(ry, 0.05, 0.75)
            e = np.where(ry < 0, sky, land)
            e = e * _step(np.abs(ry - 0.015), 0.0, 0.05) + 0.10 * (1 - _step(np.abs(ry - 0.015), 0.0, 0.05))
            return (e + (0.52 - e) * _step(rz, 0.965, 0.9995)) * (0.72 + 0.28 * lit) + 0.7 * b * box + 0.35 * b * lamp
        if how == "glow":
            return 0.34 + 0.32 * (1 - thin) * n + 0.10 * lit + 0.55 * b * box
        if how == "wax":
            return 0.18 + 0.50 * lit + 0.13 * thin + 0.10 * floor + 0.32 * b * _step(0.48 * su * nx - 0.60 * ny + 0.64 * n, 0.86, 1.02) + 0.10 * b * box
        if how == "clear":
            return 0.34 + 0.24 * lit + 0.34 * floor * (1 - 0.4 * rim) - 0.16 * rim + 0.95 * b * box + 0.45 * b * lamp
        return 0.10 + 0.50 * lit + 0.20 * floor + 0.95 * b * box + 0.42 * b * lamp + 0.06 * rim
    L = light(d["finish"])
    o = np.clip(1 + D / 0.045, 0, 1)                                          # the letters' colour runs out into the strands
    o = o * o * (3 - 2 * o) * (1 - d["soak"] * soaked * _step(-D, -0.020, 0.0))
    if B is not None:                                                         # there they keep to their own outline, and its colour soaks into them on the way
        o = o * (1 - inside) + _step(D, -0.007, 0.002) * (1 - 0.55 * d["soak"] * _step(B, 0.0, 0.05)) * inside
    if d["skin"] != d["finish"]:
        L = L * (1 - o) + light(d["skin"]) * o
    if "clear" in (d["finish"], d["skin"]):
        see = np.clip(0.36 + 0.26 * (1 - np.exp(-Z / 0.045)) + 0.55 * rim + 0.9 * b * box + 0.4 * lamp * b, 0, 1)
        a = np.clip((o - 0.35) / 0.3, 0, 1)
        d["thick"] = ((see if d["finish"] == "clear" else 1.0) * (1 - a) + (see if d["skin"] == "clear" else 1.0) * a + 0 * see).astype(np.float32)
    dy, dx = round(0.020 * m), round(-0.013 * m * su)
    sh = np.pad(cover, ((dy, 0), (abs(dx), abs(dx))), mode="edge")
    sh = np.roll(sh, (dy, dx), (0, 1))[dy:, abs(dx):abs(dx) + w]
    d["bend"] = (nx, ny, n, Z, rim)
    return cover, np.clip(L, 0, 1).astype(np.float32), o.astype(np.float32), np.exp(np.clip(S / 0.020, -9, 1)).astype(np.float32), sh


def smooth(d, w, h):
    from .geoart104 import _behind, _between, _ramp, _rgb, _tone
    cover, L, own, A, sh = show(d, w, h)
    d["now"] = cover, L, own, A
    m = min(w, h)
    nx, ny, n, Z, rim = d.pop("bend")
    back = _behind(d, w, h)
    J, I = np.mgrid[0:h, 0:w]
    seen = lambda k: back[np.clip(J + (ny * k * m), 0, h - 1).astype(np.int32), np.clip(I + (nx * k * m), 0, w - 1).astype(np.int32)]
    o = np.clip(own, 0, 1)[..., None]
    a, b, ab = _ramp(d, d["a"]), _ramp(d, d["b"]), _ramp(d, _between(d["a"], d["b"]))
    mine = _tone(a, L * 1.05 + 0.015) if d.get("apart") else None             # (an effect on one of the two: each keeps its own colour right up to the other)
    c = _tone(b, L) if d.get("apart") else np.where(o < 0.5, _tone(b, L) * (1 - 2 * o) + _tone(ab, L) * 2 * o, _tone(ab, L) * (2 - 2 * o) + _tone(a, L * 1.05 + 0.015) * (2 * o - 1))
    if d["finish"] in ("gloss", "chrome", "clear") or d["skin"] in ("gloss", "chrome", "clear"):                    # the rims mirror what lies about
        r = np.clip(rim * (0.55 if d["finish"] != "chrome" else 0.75), 0, 0.6)[..., None]
        c = c * (1 - r) + seen(0.16) * r
        mine = None if mine is None else mine * (1 - r) + seen(0.16) * r
    if "thick" in d:                                                          # what is behind is seen bent, and dyed by what it is seen through
        k = np.clip(d["thick"], 0, 1)[..., None]
        through = lambda dye: np.clip(seen(-0.11) * np.exp(-(1.05 - dye) * (Z * 26)[..., None]) * 1.12, 0, 1) * (1 - k)
        c = c * k + through(_rgb(d["b"]) if mine is not None else _rgb(d["b"]) * (1 - o) + _rgb(d["a"]) * o)
        mine = None if mine is None else mine * k + through(_rgb(d["a"]))
    soft = _blur(sh, 0.007 * m)
    if "thick" in d:
        soft = soft * 0.7
    back = back * (1 - min(1.0, 0.62 * d["shade"]) * soft[..., None])
    back = back * (1 - min(0.9, 0.30 * d["shade"]) * _blur(cover, 0.018 * m)[..., None])
    if d["finish"] == "glow":
        g = np.clip(_blur(cover * (1 - own), 0.03 * m) * 0.75, 0, 1)[..., None]
        back = back + (_rgb(d["b"]) - back) * g
    k = cover[..., None]
    if mine is not None:
        d["front"] = np.clip(back * (1 - k) + mine * k, 0, 1) * 255
    return np.clip(back * (1 - k) + c * k, 0, 1) * 255
