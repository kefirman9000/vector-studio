"""The classic lava lamp, whole (own design): a metal cap, tall glass that is widest near its foot, a waisted metal stand with pinholes through which the
bulb shines warm, and wax that is lit from below. In a room, in the dark or before a coloured wall; smooth or dithered. In a video the wax moves."""
import math
import random

import numpy as np

from . import anim, clay, params, picks, press
from .core import Doc, Shape, mix, polygon
from .geoart61 import _out, _pixels
from .geoart62 import _melt
from .wax import SOFT, lamp

TAU = math.tau
METALS = {"auto": "Random", "silver": "Brushed silver", "black": "Black", "gold": "Gold", "copper": "Copper", "white": "White", "blue": "Blue metal", "red": "Red metal", "pink": "Pink metal", "green": "Green metal", "violet": "Violet metal", "mixed": "Every lamp its own"}
WAXES = {"auto": "Random", "purple": "Purple", "pink": "Hot pink", "red": "Red", "orange": "Orange", "green": "Green", "blue": "Blue", "teal": "Aqua", "yellow": "Yellow", "white": "White", "mixed": "Every lamp its own"}
DOTS = {"auto": "Random", "zigzag": "Warm lights, zigzag (original)", "spiral": "Warm lights, spiral", "off": "Plain base"}
ROOMS = {"auto": "Random", "room": "Cozy room", "dark": "In the dark", "color": "Colored wall", "seventies": "Seventies stripes", "panels": "Wood panels", "night": "Night lights", "checks": "Checkered floor", "waves": "Trippy rainbow waves", "swirl": "Trippy swirl", "burst": "Trippy sunburst", "melt": "Trippy melting rings"}
TRIP = ("waves", "swirl", "burst", "melt")
_TRIP = [["#FF2E88", "#FF8A00", "#FFE600", "#2BE36A", "#16C7FF", "#7A3CFF"], ["#2A0A5E", "#8A1FD0", "#FF3AB0", "#FF8A3C", "#FFE27A"], ["#06203A", "#0F6A8A", "#1FC0B0", "#C8F8D0", "#FF7A5A"], ["#1A0A2A", "#C4163A", "#FF6B8A", "#FFE6D8", "#3A5BE8", "#A8C4FF"],
         ["#0C2A16", "#1FA64A", "#C8F53A", "#FFF48A", "#FF6AC0", "#6A2AE0"], ["#FF5FA8", "#FFC2DC", "#8A7BFF", "#5AD0FF", "#FFF0B8", "#FF9A5A"], ["#12060F", "#7A1F1F", "#E8421E", "#FFA62E", "#FFE9A8"]]
MANY = {"auto": "Random", "1": "One", "2": "Two", "3": "Three", "4": "Four", "5": "Five", "6": "Six", "7": "Seven", "8": "Eight"}
LOOKS = {"auto": "Random", "smooth": "Smooth", "dither": "Dithered pixels"}
# dark, .. , light
_METAL = {"silver": ["#23242A", "#6C6E74", "#A9ABB0", "#D8DADC", "#FFFFFF"], "black": ["#030305", "#101014", "#22232A", "#4A4C58", "#C8CCD8"], "gold": ["#2E1B06", "#85601E", "#C99A3C", "#F2D27A", "#FFF9DC"],
          "copper": ["#2C1009", "#8A4126", "#C66E45", "#F0AE86", "#FFF0E2"], "white": ["#7C7A84", "#C2C0C8", "#E6E5EA", "#F8F8FA", "#FFFFFF"],
          "blue": ["#050A2C", "#122C86", "#2A5AD8", "#7AA6FF", "#EAF2FF"], "red": ["#2A0408", "#7A0E18", "#C8242C", "#FF7468", "#FFF0EA"], "pink": ["#4A0A34", "#A82A74", "#F060AC", "#FFA8D4", "#FFF2FA"], "green": ["#04200E", "#0E5A2C", "#2A9A4A", "#86E08A", "#F0FFEC"],
          "violet": ["#160634", "#421A8C", "#7A44D8", "#BC98FF", "#F6F0FF"]}
#        the wax from the top (out of the light) down to the bulb
_WAX = {"purple": ["#320C6E", "#6A1CB4", "#A32CD2", "#D43CE4", "#FF56D2", "#FFA8E4"], "pink": ["#5E0A4A", "#A3126E", "#E0208C", "#FF3F9A", "#FF78AE", "#FFC4CE"], "red": ["#4A0410", "#8E0A18", "#D01A1C", "#FF3A22", "#FF7A3A", "#FFC67A"],
        "orange": ["#6A1C04", "#B23A06", "#EC6410", "#FF8E1E", "#FFB83C", "#FFE48A"], "green": ["#06401A", "#0E7428", "#28AC2E", "#62DC34", "#A8F848", "#E6FF9A"], "blue": ["#0A1466", "#1A2CB4", "#2A56EC", "#3E90FF", "#6CC8FF", "#C2F0FF"],
        "teal": ["#04404E", "#087684", "#12ACA8", "#2ADCC0", "#74F8D0", "#D0FFE8"], "yellow": ["#7A4A04", "#BC7A08", "#F0B414", "#FFDC30", "#FFF070", "#FFFCC8"], "white": ["#6A6A8C", "#9A9ABC", "#C8C8E0", "#ECECF8", "#FFFFFF", "#FFFFFF"]}
_LIQ = {"purple": ["#E9E2F2", "#E9E2F2", "#2A5BE8"], "pink": ["#F4E4EC", "#5A2AD8"], "red": ["#F6E6DE", "#FFC23A", "#5A1C8C"], "orange": ["#F8EADA", "#D8246A"], "green": ["#E8F2E2", "#1E66D8"], "blue": ["#E2EAF6", "#18B8C8"], "teal": ["#E0F4F0", "#6A2AD8"], "yellow": ["#F6F0DC", "#E03A2A", "#1E8AD8", "#6A2AC8"], "white": ["#2A5BE8", "#D8246A", "#7A2AD8", "#18A890", "#F07A1E"]}
_WALL = ["#FF5A8A", "#FF8A3C", "#FFC52E", "#3CC8B4", "#3C7CF0", "#7A4CF0", "#F05AC8", "#A4D83C"]
# half the breadth of the lamp from top to bottom, in heights of the lamp
CAP = [(0.000, 0.043), (0.012, 0.047), (0.070, 0.0585)]
GLASS = [(0.062, 0.057), (0.085, 0.0625), (0.150, 0.0725), (0.300, 0.0945), (0.400, 0.1110), (0.450, 0.1190), (0.482, 0.1225), (0.510, 0.1215), (0.540, 0.1150), (0.590, 0.1000)]
COLLAR = [(0.572, 0.1045), (0.655, 0.0745)]
STAND = [(0.655, 0.0725), (0.940, 0.1470)]
FOOT = [(0.896, 0.1400), (0.908, 0.1500), (0.926, 0.1560), (0.950, 0.1580), (0.968, 0.1560)]
SEE = 0.15                                                                    # we look down on it a little: how round the rims are


def _rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def _ramp(C, v):
    v = np.clip(v, 0, 1) * (len(C) - 1)
    C = np.stack([_rgb(c) for c in C])
    i = np.minimum(v.astype(int), len(C) - 2)
    f = (v - i)[..., None].astype(np.float32)
    return C[i] * (1 - f) + C[i + 1] * f


def _curve(P):
    y, x = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    if len(P) < 4:
        return lambda q: np.interp(q, y, x)
    d = np.gradient(x, y)                                                     # smooth from point to point

    def at(q):
        q = np.clip(q, y[0], y[-1])
        i = np.clip(np.searchsorted(y, q) - 1, 0, len(y) - 2)
        h = y[i + 1] - y[i]
        t = (q - y[i]) / h
        return (2 * t ** 3 - 3 * t * t + 1) * x[i] + (t ** 3 - 2 * t * t + t) * h * d[i] + (3 * t * t - 2 * t ** 3) * x[i + 1] + (t ** 3 - t * t) * h * d[i + 1]
    return at


_WIDE = _curve(GLASS)


def _choice(rng, asked, of):
    c = rng.choice(of)
    q = getattr(params.get(), asked)
    return q if q in of else c


def _make(rng, W, H):
    v, ch = rng.uniform, rng.choice
    A = W / H
    metal = _choice(rng, "lamp_metal", ["silver", "silver", "silver", "black", "black", "black", "gold", "copper", "white", "blue", "red", "pink", "green", "violet", "mixed", "mixed"])
    wax = _choice(rng, "lamp_wax", ["purple", "purple", "purple", "pink", "red", "orange", "green", "blue", "teal", "yellow", "white", "mixed", "mixed"])
    dots = _choice(rng, "lamp_dots", ["zigzag", "zigzag", "zigzag", "spiral", "off"])
    room = _choice(rng, "lamp_room", ["room", "dark", "dark", "color", "color", "seventies", "seventies", "panels", "night", "night", "checks", "checks", "waves", "swirl", "burst", "melt", "waves", "swirl", "burst", "melt"])
    look = _choice(rng, "lamp_look", ["smooth", "smooth", "dither"])
    many = _choice(rng, "lamp_many", ["1", "1", "1", "2", "3", "3", "4", "5", "6", "7", "8"] if A > 1.2 else ["1", "1", "1", "1", "2", "3", "3", "4", "5"])
    params.note(lamp_metal=metal, lamp_wax=wax, lamp_dots=dots, lamp_room=room, lamp_look=look, lamp_many=many)
    n = int(many)
    size = min(0.90 * H, 0.96 * W / (n + 0.1) / 0.34)
    metals = [k for k in _METAL if k != "white"]
    rng.shuffle(metals)
    rest = [k for k in _WAX if k != wax]
    rng.shuffle(rest)
    same = n > 1 and wax != "mixed" and rng.random() < 0.3
    tall = n > 1 and rng.random() < 0.45                                      # large and small ones
    own = picks.get("back")
    d = dict(W=W, H=H, metal=metal if metal != "mixed" else metals[0], dots=dots, room=room, look=look, many=many, n=n, L=[], seed=rng.getrandbits(30), wax=wax, mixed=metal == "mixed")
    pitch = min(W / (n + 0.1), size * 0.52)
    for i in range(n):
        k = wax if wax != "mixed" and (same or i == n // 2) else rest[i % len(rest)]
        C, liq = _WAX[k], ch(_LIQ[k])
        if own:
            c = own[i % len(own)]
            C = [mix(c, "#0A0420", 0.72), mix(c, "#0A0420", 0.42), mix(c, "#0A0420", 0.12), c, mix(c, "#FFFFFF", 0.30), mix(c, "#FFFFFF", 0.70)]
        if room == "dark" and rng.random() < 0.5:
            liq = mix(C[1], "#000000", 0.4)
        d["L"].append(dict(x=W / 2 + pitch * (i - (n - 1) / 2), top=H * 0.5 - size * 0.485, S=1.0, metal=metals[i % len(metals)] if metal == "mixed" else metal, C=C, liq=liq, seed=rng.getrandbits(30), turn=v(0, TAU), at=v(0, TAU)))
    d["size"] = size
    if tall:
        for L in d["L"]:
            L["S"] = v(0.66, 1.0)
        d["L"][rng.randrange(n)]["S"] = 1.0
    foot = H * 0.5 + size * 0.485
    for L in d["L"]:                                                          # they stand on one table, some a little further back
        L["S"] *= size
        L["top"] = foot - L["S"] * 0.97 - (rng.uniform(0, 0.05) * size if n > 1 else 0)
    d["L"].sort(key=lambda L: L["top"] + 0.97 * L["S"])
    d["line"] = foot - size * v(0.17, 0.25)                       # where the table begins
    d["nm"] = ("Rainbow" if wax == "mixed" else WAXES[wax]) if not own else picks.name(own)
    wall = picks.one("page") or {"room": ch(["#CDB9A6", "#B9A79C", "#A9A39C", "#C9A78E", "#8E9A98"]), "dark": ch(["#0B0716", "#080A18", "#100812"]), "color": ch(_WALL), "seventies": ch(["#F4E2BC", "#F6D9A8", "#3A1E14"]), "panels": ch(["#6A3E22", "#7A4A2A", "#4E2C1A"]), "night": ch(["#0A1030", "#140A2E", "#08182A"]), "checks": ch(["#1A0A2E", "#0C1030", "#2A0A24", "#0A2430"])}.get(room, "#160A2A")
    d["wall"] = wall
    d["table"] = {"room": ch(["#8A5A3A", "#6A4028", "#D8D0C6", "#3E2A20"]), "dark": mix(wall, "#2A1C2E", 0.5), "color": mix(wall, "#FFFFFF", 0.32) if rng.random() < 0.5 else mix(wall, "#1A0A2A", 0.35), "seventies": ch(["#8A4A22", "#5A2E18", "#C8783A"]), "panels": ch(["#D8C8B0", "#2E1A10", "#B05A2A"]), "night": "#120E1E", "checks": "#F2EEE6"}.get(room) or ch(["#120A22", "#1A0E30", "#0C0A1E"])
    d["trip"] = (list(own) if own and len(own) > 2 else ch(_TRIP), v(0, 1), v(0, TAU), ch([-1, 1]), ch([5, 6, 8]), v(0.8, 1.25), rng.random() < 0.7)
    d["arc"] = (ch([0.0, 1.0]) * W, v(0.75, 1.05) * H, ch([["#E8622A", "#F2A02E", "#8A3A1E"], ["#D8432A", "#F08A2A", "#F6C64A", "#5A2A18"], ["#1E8A8A", "#F2A83A", "#D84A2A"], ["#B02A5A", "#F0703A", "#F6C04A", "#2A6A7A"]]), v(0.055, 0.085))
    d["spots"] = [(v(0, 1), v(0.02, 0.98), v(0.018, 0.055), ch(["#FF4FA0", "#FFB03A", "#5AC8FF", "#8A6AFF", "#FFE27A", "#FF6A4A", "#4AF0C0"]), v(0, TAU), ch([1, 2, 3])) for _ in range(34)]
    d["sun"] = ch([-1, 1])
    d["no"] = repr(d)
    return d


def _soft(M):
    """Softened once: every place with its eight neighbours. (Some rows at a time: a whole large picture would have to be fetched from far again for each of them.)"""
    P = np.pad(M.astype(np.float32), 1, mode="edge")
    h, w = P.shape[0] - 2, P.shape[1] - 2
    out, band = np.empty((h, w), np.float32), 48
    U, V = np.empty((band, w), np.float32), np.empty((band, w), np.float32)
    for y in range(0, h, band):
        Q = P[y:y + band + 2]
        n = len(Q) - 2
        o, u, v = out[y:y + n], U[:n], V[:n]
        np.add(Q[:-2, 1:-1], Q[2:, 1:-1], out=o)
        o += Q[1:-1, :-2]
        o += Q[1:-1, 2:]
        o += np.multiply(Q[1:-1, 1:-1], 2, out=u)
        np.add(Q[:-2, :-2], Q[2:, 2:], out=v)
        v += Q[:-2, 2:]
        v += Q[2:, :-2]
        v *= 0.5
        o += v
        o /= 8
    return out


def _inner(Q, n):
    """A piece of a picture softened n times, without the n places along its edge (they would need what lies beyond)."""
    Q = Q.astype(np.float32)
    size = Q.size
    O, U, V = np.empty(size, np.float32), np.empty(size, np.float32), np.empty(size, np.float32)
    for _ in range(n):
        h, w = Q.shape[0] - 2, Q.shape[1] - 2
        o, u, v = (q[:h * w].reshape(h, w) for q in (O, U, V))
        np.add(Q[:-2, 1:-1], Q[2:, 1:-1], out=o)
        o += Q[1:-1, :-2]
        o += Q[1:-1, 2:]
        o += np.multiply(Q[1:-1, 1:-1], 2, out=u)
        np.add(Q[:-2, :-2], Q[2:, 2:], out=v)
        v += Q[:-2, 2:]
        v += Q[2:, :-2]
        v *= 0.5
        o += v
        o *= 0.125
        O, Q = (Q.reshape(-1) if Q.base is None else Q.base.reshape(-1)), o
    return Q


def _softer(M, n, B=160):
    """A mask (yes or no) softened n times, tile by tile; where it is all yes or all no round a tile nothing changes."""
    out = M.astype(np.float32)
    h, w = M.shape
    for y in range(0, h, B):
        y0, y1 = max(0, y - n), min(h, y + B + n)
        row = M[y0:y1]
        if row.all() or not row.any():
            continue
        for x in range(0, w, B):
            x0, x1 = max(0, x - n), min(w, x + B + n)
            q = row[:, x0:x1]
            if q.all() or not q.any():
                continue
            if y >= n and x >= n and y + B + n <= h and x + B + n <= w:
                out[y:y + B, x:x + B] = _inner(q, n)
                continue
            for _ in range(n):
                q = _soft(q)
            out[y:y + B, x:x + B] = q[y - y0:y - y0 + B, x - x0:x - x0 + B]
    return out


def _wax(rng, h, C):
    """The wax in the glass, h pixels for a whole lamp -> its colour, how much of it there is, where the picture begins."""
    wide = _curve(GLASS)
    y0, y1, r = 0.052, 0.592, 0.1235
    gh, gw = round((y1 - y0) * h), round(2 * r * h)
    s = gh * 0.66
    Y = (np.arange(gh) + 0.5) / h + y0
    out, lie = np.zeros((gh, gw, 3), np.float32), np.zeros((gh, gw), np.float32)
    T = anim.t() or 0.0
    wave = lambda sec, p: math.sin(TAU * (T * anim.per_loop(sec) + p))
    for back in (1, 0):
        B = lamp(rng, gw, gh, s, 1.12 if not back else 0.86, 0.92 if not back else 0.55, 0.02 * s, gh - 0.03 * s, 0.9)
        k = 6
        for j in range(-1, k + 1):                                            # the pools: a low swell on the ground, a film right under the cap
            B.append((gw * (0.5 + (j + 0.5 - k / 2) / k * 0.95), gh + 0.012 * s + 0.012 * s * wave(8, j * 0.31 + back * 0.5), 0.085 * s))
            B.append((gw * (0.5 + (j + 0.5 - k / 2) / k * 0.60), 0.052 * s + 0.007 * s * wave(9, j * 0.43 + back * 0.3), 0.066 * s))
        B = [(gw / 2 + (x - gw / 2) * float((wide(min(y1, max(y0, y / h + y0))) / r) ** 0.85), y, q) for x, y, q in B]      # it keeps to the shape of the glass
        M, F, _lum, gl = _melt(B, gw, gh, s, (-0.35, 0.72, -0.60), s * SOFT * s)
        t = np.clip((Y - y0) / (y1 - y0), 0, 1)[:, None]
        face = 1 - np.abs(F[2])
        V = 0.10 + 0.66 * t ** 1.05 + 0.23 * np.clip(F[1], -0.75, 1) + 0.10 * np.clip((t - 0.82) / 0.18, 0, 1)      # the light comes from below and through it
        V = V + 0.10 * face * (F[1] > -0.2) * t
        c = _ramp(C, np.clip(V, 0.02, 0.97) * (0.80 if back else 1.0))
        g = np.clip((gl - 0.55) / 0.45, 0, 1)[..., None] * (0.0 if back else 0.55) * (0.35 + 0.65 * t[..., None])
        c = c + (1 - c) * g
        a = _soft(M)
        on = _soft(_soft(M) > 0.97) > 0.97                                                  # the edge takes its colour from the wax a little further in
        for _ in range(4):
            full = _soft(on)
            near = np.stack([_soft(c[..., q] * on) for q in range(3)], 2) / np.maximum(full, 1e-3)[..., None]
            c = np.where(on[..., None], c, np.clip(near, 0, 1))
            on = on | (full > 0.02)
        out = out * (1 - a[..., None]) + c * a[..., None]
        lie = lie + (1 - lie) * a
    return out, lie, y0, r


def _band(P, X, Y, px, top=True):
    """One turned piece of the lamp, X, Y in its heights -> how much of a pixel it covers, across it (-1 .. 1), along it (0 .. 1)."""
    f = _curve(P)
    a, b = P[0][0], P[-1][0]
    q = Y
    for _ in range(3):                                                        # the rims are round, as we look down on it
        w = f(np.clip(q, a, b))
        q = Y - SEE * np.sqrt(np.clip(w * w - X * X, 0, None))
    w = f(np.clip(q, a, b))
    cover = np.clip((w - np.abs(X)) / px + 0.5, 0, 1) * np.clip((b - q) / px + 0.5, 0, 1) * np.clip((q - a) / px + 0.5, 0, 1)
    return cover, np.clip(X / np.maximum(w, 1e-6), -1, 1), np.clip((q - a) / (b - a), 0, 1)


def _brushed(C, u, f, sun, warm=None, glow=0.0):
    """Brushed metal: long soft lights that run down the turned piece."""
    a = np.arcsin(u) * sun
    bump = lambda at, w: np.exp(-((a - at) / w) ** 2)
    val = 0.30 + 0.40 * bump(-0.42, 0.20) + 0.26 * bump(-0.46, 0.065) + 0.22 * bump(0.55, 0.26) + 0.10 * bump(0.12, 0.10) - 0.12 * bump(-0.02, 0.13) - 0.20 * bump(1.35, 0.33) - 0.16 * bump(-1.35, 0.30) + 0.05 * (0.5 - f)
    c = _ramp(C, val)
    if warm is not None:
        c = c + (warm - c) * np.clip(glow, 0, 1)[..., None] * 0.55
    return c


_KEEP = {}


def _keep(d, w, h, name, make):
    """What is the same in every picture of a video, worked out once."""
    if _KEEP.get("of") != (d["no"], w, h):
        _KEEP.clear()
        _KEEP["of"] = d["no"], w, h
    if name not in _KEEP:
        _KEEP[name] = make()
    return _KEEP[name]


def _picture(d, w, h, parts=None):
    """The whole picture. parts: a list that gets the page without the lamps, and the place of every piece of every lamp (from the back to the front)."""
    W, H = d["W"], d["H"]
    z = W / w
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = (xx + 0.5) * z, (yy + 0.5) * z
    S, T = d["size"], anim.t() or 0.0
    wall, table = _rgb(d["wall"]), _rgb(d["table"])
    dark = d["room"] in ("dark", "night", "checks")
    warm = _rgb("#FFC27A")
    # the wall and the table
    f = np.hypot((X - W / 2) / max(W, H * 0.8), (Y - H * 0.42) / H)
    page = np.broadcast_to(wall, X.shape + (3,)) + 0.0
    room = d["room"]
    if room == "seventies":                                                   # broad bands that run round a corner
        ax, ay, cols, wide = d["arc"]
        q = np.hypot(X - ax, Y - ay) / (wide * max(W, H)) - 2.0
        for i, c in enumerate(cols + cols[:1]):
            for off in (0.0, len(cols) + 3.0):
                e = np.clip(np.minimum(q - i - off, i + off + 0.86 - q) * wide * max(W, H) / z + 0.5, 0, 1)[..., None]
                page = page * (1 - e) + _rgb(c) * e
    elif room == "panels":                                                    # planks side by side, each of another brown
        pw_ = 0.115 * S
        i = np.floor(X / pw_)
        g = np.abs(X / pw_ - i - 0.5)
        page = page * (0.90 + 0.20 * ((i * 0.618) % 1.0) + 0.05 * np.sin(X / S * 95 + 3.0 * np.sin(Y / S * 2.6 + i * 1.7)))[..., None]
        page = page * (1 - 0.55 * np.clip((g - 0.480) / 0.012, 0, 1))[..., None]
    elif room == "night":                                                     # lights out of focus
        for sx, sy, sr, c, at, k_ in d["spots"]:
            q = np.hypot(X - sx * W, Y - sy * d["line"]) / (sr * min(W, H) * 1.6)
            page = page + _rgb(c) * (0.30 + 0.10 * math.sin(TAU * k_ * T + at)) * np.clip((1.0 - q) * 6, 0, 1)[..., None] * (0.72 + 0.28 * np.clip(q, 0, 1) ** 4)[..., None]
    elif room in TRIP:                                                        # colours that run and bend
        C, p0, a0, way, arms, wide, hard = d["trip"]
        m = min(W, H)
        x, y, t = (X - W / 2) / m, (Y - H * 0.40) / m, TAU * T
        if room == "waves":
            q = (x * math.cos(a0) + y * math.sin(a0)) * 1.5 * wide + 0.16 * np.sin(5.2 * y + a0 + t * way) + 0.13 * np.sin(6.4 * x + 2.2 * np.sin(2.6 * y + t) + a0)
        elif room == "melt":
            q = np.hypot(x + 0.09 * np.sin(5.0 * y + t * way), y * (1 + 0.12 * np.sin(3 * x)) + 0.09 * np.sin(6.0 * x + a0)) * 1.9 * wide + 0.05 * np.sin(9 * x + 7 * y - t)
        else:
            q = np.arctan2(y, x) / TAU * max(1, round(arms * 2 / len(C)))
            if room == "swirl":
                q = q + way * (1.15 * np.log(np.hypot(x, y) + 0.12) * wide + 0.05 * np.sin(8 * np.hypot(x, y) - t))
        go = anim.per_loop(9 if room != "burst" else 14) * T * way
        q = ((q + p0 - go) % 1.0) * len(C)
        i = np.floor(q).astype(int)
        g = q - i
        if hard or room == "burst":                                           # clean stripes: only their edges are soft
            n_ = len(C)
            far_ = lambda ax: np.abs((np.diff(q, axis=ax, append=np.take(q, [-1], axis=ax)) + n_ / 2) % n_ - n_ / 2)      # (round and round: from the last colour on to the first is no leap)
            e = np.minimum(np.hypot(far_(0), far_(1)), 0.5)
            g = np.clip((g - 1) / np.maximum(e, 1e-4) + 1.0, 0, 1)
        else:
            g = g * g * (3 - 2 * g)
        R = np.stack([_rgb(c) for c in C])
        page = R[i % len(C)] * (1 - g)[..., None] + R[(i + 1) % len(C)] * g[..., None]
        page = page * 0.90
    page = page * (1.06 - (0.75 if room == "room" else 0.42) * f * f * 1.6)[..., None]
    line = np.clip((Y - d["line"]) / z * 0.5 + 0.5, 0, 1)
    dep = np.clip((Y - d["line"]) / max(1.0, H - d["line"]), 0, 1)
    if room == "checks":                                                      # a floor of squares that runs off to the back
        far = 1 / np.maximum((Y - d["line"]) / (0.30 * S) + 0.10, 0.02)
        a, b = (X - W / 2) / S * far * 2.3, far * 2.6
        soft = np.clip(1.0 - far * 0.10, 0.10, 1)
        tile = np.clip(np.sin(math.pi * a) * np.sin(math.pi * b) / np.maximum(far * 2.6 * math.pi * 2.3 * z / S * (1 + far * 0.4), 1e-6) + 0.5, 0, 1)
        tile = 0.5 + (tile - 0.5) * soft
        table = (wall * 0.55 + tile[..., None] * (table - wall * 0.55)) * 0.62
    top = table * (0.80 + 0.26 * dep - 0.30 * f * f)[..., None]
    page = page * (1 - line[..., None]) + top * line[..., None]
    page *= (1 - 0.22 * np.exp(-np.abs(Y - d["line"]) / (0.020 * S)) * (1 - line))[..., None]
    pw = 1.0 if dark else 0.62 if d["room"] in ("room", "panels", *TRIP) else 0.40
    breath = lambda L: 1 + 0.05 * math.sin(TAU * T * anim.per_loop(6) + L["at"])
    small = 4 if min(w, h) > 500 else 1

    def glows():
        """Every lamp: its light on the wall, on the table (soft, so worked out small)."""
        ys, xs = np.mgrid[0:-(-h // small), 0:-(-w // small)].astype(np.float32)
        xs, ys, out = (xs + 0.5) * small * z, (ys + 0.5) * small * z, []
        for L in d["L"]:
            x, y = (xs - L["x"]) / L["S"], (ys - L["top"]) / L["S"]
            q = np.hypot(np.clip(np.abs(x) - 0.06, 0, None), np.clip(np.abs(y - 0.33) - 0.20, 0, None) * 0.9)
            out.append(((0.62 * np.exp(-q / 0.115) + 0.20 * np.exp(-q / 0.34)) * pw * (0.62 if dark else 0.50), 0.20 * pw * np.exp(-np.hypot(x, (y - 0.955) / 0.30) / 0.22)))
        return out
    times, plus = [1.0, 1.0], [0.0, 0.0]
    for L, (g, low) in zip(d["L"], _keep(d, w, h, "glows", glows)):
        c = _rgb(L["C"][3])
        for i, k in enumerate((1.0, 0.45)):                                   # the wall, the table
            q = g * breath(L) * k
            times[i] = times[i] * (1 - 0.35 * q)
            plus[i] = np.asarray(plus[i]) * ((1 - 0.35 * q)[..., None]) + c * (q + low * i)[..., None]

    def large(q):
        from PIL import Image
        if small == 1:
            return q[:h, :w]
        im = Image.fromarray(q.astype(np.float32))
        return np.asarray(im.resize((q.shape[1] * small, q.shape[0] * small), Image.BICUBIC))[:h, :w]
    cutl = min(h, max(0, int(d["line"] / z) - 2))
    for i, rows in enumerate((slice(0, cutl + 6), slice(cutl, h))):
        M, A = large(times[i]), np.stack([large(plus[i][..., q]) for q in range(3)], 2)
        got = page[rows] * M[rows][..., None] + A[rows]
        if i == 0:
            first = got
            rest = page[cutl:cutl + 6].copy()
            page[rows] = got
        else:
            e = line[cutl:cutl + 6][..., None]
            got[:6] = (rest * M[cutl:cutl + 6][..., None] + A[cutl:cutl + 6]) * e + first[cutl:cutl + 6] * (1 - e)
            page[rows] = got
    if d["dots"] != "off":                                                    # what falls through the pinholes, on the table
        for L in d["L"]:
            r, S = np.random.default_rng(L["seed"]), L["S"]
            for _ in range(15 if d["n"] == 1 else 8):
                a, far = r.uniform(0, TAU), r.uniform(0.22, 0.62 if d["n"] == 1 else 0.36)
                cx, cy = L["x"] + math.cos(a) * far * S, L["top"] + S * 0.955 + math.sin(a) * far * 0.30 * S
                if cy < d["line"] + 0.012 * S:
                    continue
                k = 0.012 + 0.030 * far
                e = 2.5 * k * S
                at = slice(max(0, int((cy - e) / z)), max(0, int((cy + e) / z) + 2)), slice(max(0, int((cx - e) / z)), max(0, int((cx + e) / z) + 2))
                b = (0.70 + 0.15 * math.sin(TAU * T * anim.per_loop(5) + r.uniform(0, TAU))) * (1.0 - 0.75 * far) * (1.0 if dark else 0.75)
                ux, uy = (X[at] - cx) / S, (Y[at] - cy) / S / 0.42
                if not ux.size:
                    continue
                q = np.hypot((ux * math.cos(a) + uy * math.sin(a)) / (1.9 * k), (-ux * math.sin(a) + uy * math.cos(a)) / (0.62 * k))
                page[at] = page[at] + (warm - page[at] * 0.4) * (b * line[at] * (np.clip(1.25 - q, 0, 1) ** 1.3))[..., None]
    page = np.clip(page, 0, 1).astype(np.float32)
    if d["n"] < 3:                                                             # the cords (many would be a tangle)

        def cords():
            M, A, on = np.ones((h - cutl, w), np.float32), np.zeros((h - cutl, w, 3), np.float32), line[cutl:]
            for L in d["L"]:
                s, S = d["sun"], L["S"]
                x = (X[cutl:] - L["x"]) / S * s
                y = (Y[cutl:] - L["top"]) / S
                t = np.clip(x - 0.12, 0, 9)
                want = 0.900 + 0.030 * np.sin(t * 6.0) - 0.035 * t
                slope = np.hypot(1, 0.18 * np.cos(t * 6.0) - 0.035)
                a = np.clip((0.0042 - np.abs(y - want) / slope) / (z / S) + 0.5, 0, 1) * (x > 0.10) * on
                sh = np.clip((0.010 - np.abs(y - want - 0.010) / slope) / 0.010, 0, 1) * (x > 0.10) * on
                k = (1 - 0.35 * sh * (1 - a)) * (1 - a)
                shine = np.clip(1 - np.abs(y - want + 0.0015) / 0.0014, 0, 1)[..., None] * 0.22
                M, A = M * k, A * k[..., None] + (_rgb("#0A0A0E") + shine) * a[..., None]
            return M[..., None].astype(np.float32), A.astype(np.float32)
        M, A = _keep(d, w, h, "cords", cords)
        page[cutl:] = page[cutl:] * M + A
    if parts is not None:
        parts.append(("page", 0, 0, page.copy()))
    for no, L in enumerate(d["L"]):
        r, S = np.random.default_rng(L["seed"] ^ 77), L["S"]
        a, b = max(0, int((L["x"] - 0.32 * S) / z)), min(w, int((L["x"] + 0.32 * S) / z) + 2)
        px = z / S
        C = _METAL[L["metal"]]
        glow = _rgb(L["C"][3])

        def view(lo, hi, wide):
            """The part of the page round a piece."""
            return (slice(max(0, int((L["top"] + (lo - 0.012) * S) / z)), max(0, min(h, int((L["top"] + (hi + SEE * wide + 0.012) * S) / z) + 2))),
                    slice(max(0, int((L["x"] - (wide + 0.012) * S) / z)), max(0, min(w, int((L["x"] + (wide + 0.012) * S) / z) + 2))))

        def tell(what, at, m):
            if parts is not None:
                M = np.zeros((h, b - a), np.float32)
                M[at[0], at[1].start - a:at[1].stop - a] = m
                parts.append((what, a, b, M))

        def piece(name, P, colour):
            """A turned piece of metal, laid on the page."""
            def make():
                at = view(P[0][0], P[-1][0], max(q[1] for q in P))
                x, y = (X[at] - L["x"]) / S, (Y[at] - L["top"]) / S
                m, u, f = _band(P, x, y, px)
                return at, m[..., None].astype(np.float32), colour(u, f).astype(np.float32), f
            at, m, c, f = _keep(d, w, h, (no, name), make)
            page[at] = page[at] * (1 - m) + c * m
            tell(name, at, m[..., 0])
            return at, m, f

        def under():
            at = view(0.90, 1.05, 0.29)
            q = np.hypot((X[at] - L["x"]) / S / 0.215, ((Y[at] - L["top"]) / S - 0.990) / 0.040)      # it stands on the table
            return at, (1 - 0.62 * np.clip(1.25 - q, 0, 1) ** 1.2)[..., None].astype(np.float32)
        at, q = _keep(d, w, h, (no, "under"), under)
        page[at] *= q
        # the foot: a dark rubber ring
        piece("foot", FOOT, lambda u, f: _ramp(["#050507", "#16161B", "#34353E", "#70727E"], 0.16 + 0.30 * np.exp(-((u + 0.45 * d["sun"]) / 0.22) ** 2) * (1 - f) + 0.20 * np.exp(-(f / 0.12) ** 2)))
        at, m, f = piece("stand", STAND, lambda u, f: _brushed(C, u, f, d["sun"], _rgb(d["table"]), 0.20 * f ** 3 + 0.10))
        page[at] *= 1 - 0.55 * m * np.exp(-f / 0.018)[..., None]              # the seam under the collar
        if d["dots"] != "off":
            w_ = _curve(STAND)
            if d["dots"] == "zigzag":                                         # six rows of holes run down the base, each from side to side
                holes = [(0.684 + 0.041 * i + 0.020 * (j % 2), TAU * j / 6 + math.radians(23) * (i % 2 - 0.5) + L["turn"], i, j) for j in range(6) for i in range(6 - j % 2)]
            else:
                holes = [(0.688 + 0.041 * i, TAU * (j + 0.5 * (i % 2) + 0.23 * i) / 6 + L["turn"], i, j) for i in range(6) for j in range(6)]
            for yb, an, i, j in holes:
                an = (an + math.pi) % TAU - math.pi
                if abs(an) > 1.50:
                    continue
                hw = float(w_(yb))
                cx, cy = hw * math.sin(an), yb + SEE * hw * math.cos(an)
                e = max(0.16, math.cos(an))
                k = 1 + 0.10 * math.sin(TAU * T * anim.per_loop(4 + (i + j) % 3) + i * 2.1 + j)
                at = tuple(slice(max(0, int((o + (q - 0.05) * S) / z)), max(0, int((o + (q + 0.05) * S) / z) + 2)) for o, q in ((L["top"], cy), (L["x"], cx)))
                x, y = (X[at] - L["x"]) / S, (Y[at] - L["top"]) / S
                if not x.size:
                    continue
                q = np.hypot(x - cx, y - cy)
                on = np.abs(x) < w_(np.clip(y, 0.655, 0.94)) + 0.004
                halo = (0.62 * np.exp(-(q / 0.0075) ** 2) + 0.26 * np.exp(-q / 0.0095)) * k * (0.55 + 0.45 * e) * on
                P = page[at] + (_rgb("#FFB45A") - page[at] * 0.25) * halo[..., None]
                core = np.clip((0.0034 - np.hypot((x - cx) / e, y - cy)) / px + 0.5, 0, 1) if px < 0.004 else np.exp(-(q / px) ** 2)
                page[at] = P * (1 - core[..., None]) + _rgb("#FFF6DC") * core[..., None]
        piece("collar", COLLAR, lambda u, f: _brushed(C, u, f, d["sun"], glow, 0.9 * np.exp(-f / 0.10) + 0.16))
        # the glass with what is in it
        nh = min(1500, max(160, round(S / z * 1.0)))

        def glass():
            """The liquid (so much of the room behind, so much of its own light), and what lies over the wax: the edge of the glass and its shine."""
            at = view(GLASS[0][0], GLASS[-1][0], 0.1235)
            x, y = (X[at] - L["x"]) / S, (Y[at] - L["top"]) / S
            m, u, f = _band(GLASS, x, y, px)
            t = np.clip((y - 0.07) / 0.52, 0, 1)
            see = 0.52 if dark else 0.40                                      # how much of the room shows through
            lit = (0.26 if dark else 0.62) + 0.62 * t ** 2.2 + 0.10 * (1 - t)
            A, B = np.full(x.shape, see, np.float32), _rgb(L["liq"]) * np.clip(lit, 0, 1.25)[..., None] * (1 - see) * (0.85 if dark else 1.08)
            for c, q in ((glow, 0.10 + 0.30 * np.clip((t - 0.55) / 0.45, 0, 1) ** 1.6), (_rgb(L["C"][5]), 0.55 * np.clip((t - 0.80) / 0.20, 0, 1) ** 1.8)):
                A, B = A * (1 - q), B * (1 - q)[..., None] + c * q[..., None]
            gx = np.abs(u)
            q = 1 - 0.30 * np.clip((gx - 0.70) / 0.24, 0, 1) ** 2 * (gx < 0.95)                 # its thick rim bends the room away
            A, B = A * q, B * q[..., None]
            edge = 0.72 * np.exp(-((gx - 0.965) / 0.018) ** 2) * (0.35 + 0.65 * t)
            E, F_ = 1 - edge, (_rgb(L["C"][5]) * 0.55 + 0.45) * edge[..., None]
            refl = 0.40 * (np.exp(-((u + 0.66 * d["sun"]) / 0.030) ** 2) * np.clip((f - 0.10) / 0.06, 0, 1) * np.clip((0.70 - f) / 0.10, 0, 1) + 0.5 * np.exp(-((u - 0.74 * d["sun"]) / 0.018) ** 2) * np.clip((f - 0.35) / 0.1, 0, 1) * np.clip((0.85 - f) / 0.1, 0, 1))
            E, F_ = E * (1 - refl), F_ * (1 - refl)[..., None] + refl[..., None]
            cut = np.clip((0.582 + SEE * np.sqrt(np.clip(0.102 ** 2 - x * x, 0, None)) - y) / px + 0.5, 0, 1)                   # down to the front rim of the collar
            y0, rr = 0.052, 0.1235
            iy, ix = (y[:, 0] - y0) * nh - 0.5, (x[0] + rr) * nh - 0.5
            return at, A[..., None], B.astype(np.float32), E[..., None].astype(np.float32), F_.astype(np.float32), (m * cut)[..., None].astype(np.float32), iy, ix
        at, A, B, E, F_, m, iy, ix = _keep(d, w, h, (no, "glass"), glass)
        WX, WA, _y0, _rr = _wax(random.Random(L["seed"]), nh, L["C"])
        PM = np.pad(np.concatenate([WX * WA[..., None], WA[..., None]], 2), ((1, 1), (1, 1), (0, 0)))
        PM[-1] = PM[-2]
        i0, j0 = np.clip(np.floor(iy).astype(int) + 1, 0, PM.shape[0] - 2), np.clip(np.floor(ix).astype(int) + 1, 0, PM.shape[1] - 2)
        fy, fx = np.clip(iy + 1 - i0, 0, 1)[:, None, None].astype(np.float32), np.clip(ix + 1 - j0, 0, 1)[None, :, None].astype(np.float32)
        got = PM[i0] * (1 - fy) + PM[i0 + 1] * fy
        got = got[:, j0] * (1 - fx) + got[:, j0 + 1] * fx
        inside = (page[at] * A + B) * (1 - got[..., 3:]) + got[..., :3]
        for _ in range(26):                                                   # specks that float in the liquid
            sx, sy = r.uniform(-0.8, 0.8), r.uniform(0.12, 0.56)
            sy = 0.10 + (sy - 0.10 - T * (1 if r.random() < 0.5 else 0)) % 0.46
            cx, cy = (L["x"] + sx * float(_WIDE(sy)) * S) / z - at[1].start, (L["top"] + sy * S) / z - at[0].start
            q = max(0.0011 / px, 0.6)
            e = int(3 * q) + 2
            i, j = int(cy), int(cx)
            sl = slice(max(0, i - e), max(0, i + e + 1)), slice(max(0, j - e), max(0, j + e + 1))
            if inside[sl].size:
                yy_, xx_ = np.ogrid[sl[0].start:sl[0].start + inside[sl].shape[0], sl[1].start:sl[1].start + inside[sl].shape[1]]
                inside[sl] += (1 - inside[sl]) * (0.45 * np.exp(-((xx_ + 0.5 - cx) ** 2 + (yy_ + 0.5 - cy) ** 2) / (q * q)))[..., None]
        inside = np.clip(inside * E + F_, 0, 1)
        page[at] = page[at] * (1 - m) + inside * m
        tell("glass", at, m[..., 0])
        tell("wax", at, m[..., 0] * got[..., 3])
        piece("cap", CAP, lambda u, f: _brushed(C, u, f, d["sun"], glow, 0.85 * np.exp(-(1 - f) / 0.10) + 0.05))

        def lid():
            at, w0 = view(-0.01, 0.01, CAP[0][1]), CAP[0][1]                  # the lid, seen from above
            x, y = (X[at] - L["x"]) / S, (Y[at] - L["top"]) / S
            q = np.hypot(x / w0, (y - 0.0005) / (w0 * SEE))
            return at, _ramp(C, 0.52 + 0.10 * x / w0 * d["sun"]), np.clip((1 - q) * w0 * SEE / px + 0.5, 0, 1)
        at, c, m = _keep(d, w, h, (no, "lid"), lid)
        page[at] = page[at] * (1 - m[..., None]) + c * m[..., None]
        tell("lid", at, m)
    return np.clip(page, 0, 1)


def _thin(P, tol):
    """The points of a ring that matter: none that is left out lies further than tol from the line."""
    n = len(P)
    if n < 8:
        return P
    far = int(np.argmax(((P - P[0]) ** 2).sum(1)))
    keep = np.zeros(n + 1, bool)
    Q = np.concatenate([P, P[:1]])
    keep[[0, far, n]] = True
    todo, R, hypot = [(0, far), (far, n)], Q.tolist(), math.hypot
    while todo:
        i, j = todo.pop()
        if j - i < 2:
            continue
        if j - i < 14:                                                        # a short piece: as quick by hand
            (ax, ay), (bx, by) = R[i], R[j]
            ex, ey = bx - ax, by - ay
            long = hypot(ex, ey)
            far, k = -1.0, 0
            for s in range(i + 1, j):
                x, y = R[s]
                x -= ax
                y -= ay
                u = abs(x * ey - y * ex) / long if long > 1e-9 else hypot(x, y)
                if u > far:
                    far, k = u, s
            if far > tol:
                keep[k] = True
                todo += [(i, k), (k, j)]
            continue
        a, b = Q[i], Q[j]
        e = b - a
        q = Q[i + 1:j] - a
        long = math.hypot(*e)
        dist = np.abs(q[:, 0] * e[1] - q[:, 1] * e[0]) / long if long > 1e-9 else np.hypot(q[:, 0], q[:, 1])
        k = int(np.argmax(dist))
        if dist[k] > tol:
            keep[i + 1 + k] = True
            todo += [(i, i + 1 + k), (i + 1 + k, j)]
    return Q[:-1][keep[:-1]]


STEPS_ = {"page": 130, "foot": 14, "stand": 64, "collar": 36, "glass": 64, "wax": 72, "cap": 32, "lid": 6}


def _cut(doc, d, k):
    """The picture as flat shapes: every piece for itself, in colours of its own, each cut out over the darker ones."""
    from PIL import Image

    from .geoart63 import _loops
    W, H = d["W"], d["H"]
    parts = []
    pic = _picture(d, round(W * k), round(H * k), parts)
    z = W / pic.shape[1]

    def add(f, at, top, c, least):
        d_ = []
        for ring in _loops(f, 0.5):
            P = _thin(np.asarray(ring, float), 0.10 if d["n"] < 3 else 0.17)
            if len(P) < 3 or abs(np.dot(P[:, 0], np.roll(P[:, 1], 1)) - np.dot(P[:, 1], np.roll(P[:, 0], 1))) / 2 < least:
                continue
            d_.append([((x + at) * z, (y + top) * z) for x, y in P])
        if d_:
            path = polygon(d_[0])
            for q in d_[1:]:
                path.cmds += polygon(q).cmds
            doc.add("Lamp", Shape(path, fill=c, evenodd=True))
    for no, (what, a, b, m) in enumerate(parts):
        if what == "page":
            I, on, see = m, None, None
        else:
            I = pic[:, a:b].copy()
            on = m > 0.5
            see = m > 0.97
            for _w, a2, b2, m2 in parts[no + 1:]:                             # what a piece further in front hides doesn't count
                if a2 == a and _w != "page":
                    see &= m2 < 0.03
            if not see.any():
                continue
            r0, r1 = np.flatnonzero(on.any(1))[[0, -1]]
            c0, c1 = np.flatnonzero(on.any(0))[[0, -1]]
            r0, c0, r1, c1 = max(0, r0 - 2), max(0, c0 - 2), r1 + 3, c1 + 3
            I, on, see, m = I[r0:r1, c0:c1], on[r0:r1, c0:c1], see[r0:r1, c0:c1], m[r0:r1, c0:c1]
            for _ in range(5):                                                # its edge takes the colour from a little further in
                full = _soft(see)
                near = np.stack([_soft(I[..., q] * see) for q in range(3)], 2) / np.maximum(full, 1e-3)[..., None]
                I = np.where(see[..., None], I, near)
                see = see | (full > 0.02)
            I = np.where(see[..., None], I, I[see].mean(0))
        n = 240 if what == "page" and d["n"] > 1 and d["room"] in ("dark", "night", "room", "color") else STEPS_[what] if d["n"] < 4 or what == "page" else max(6, STEPS_[what] * 2 // 3)
        q = Image.fromarray(np.clip(I * 255 + 0.5, 0, 255).astype(np.uint8)).quantize(n, Image.Quantize.MEDIANCUT, kmeans=1, dither=Image.Dither.NONE)
        pal = np.array(q.getpalette()[:n * 3]).reshape(-1, 3)
        J = np.asarray(q)
        order = [c for c in np.argsort(pal @ np.array([0.3, 0.59, 0.11])) if (J == c).any()]
        rank = np.zeros(256, int)
        rank[order] = range(len(order))
        J = rank[J]
        ink = lambda c: "#%02X%02X%02X" % tuple(int(v) for v in pal[c])
        at = 0 if what == "page" else a + c0
        top = 0 if what == "page" else r0
        if what == "page":
            doc.background = ink(order[0])
        else:
            add(m, at, top, ink(order[0]), 2)
        for i, c in enumerate(order[1:], 1):
            f = _softer(J >= i, 2)
            if what == "page" and d["room"] in ("seventies", "panels", "checks", *TRIP):
                add(np.pad(f, 3, mode="edge"), -3, -3, ink(c), 2.5)
            elif what == "page":                                              # it goes on past the edge of the page
                e = _softer(J >= i, 12)
                e[max(0, int(d["line"] / z) - 6):] = f[max(0, int(d["line"] / z) - 6):]      # the wall is all soft light, the table has things on it
                f = e
                add(np.pad(f, 3, mode="edge"), -3, -3, ink(c), 2.5)
            else:
                add(np.minimum(f, m), at, top, ink(c), 2.5)


def lava_classic(rng, W, H, pal=None):
    d = _make(rng, W, H)
    m, t = min(W, H), anim.t()
    doc = Doc(W, H, d["wall"])
    live = t is not None or anim.QUICK.get()
    C = d["L"][d["n"] // 2]["C"]
    if d["look"] == "dither":
        from .geoart99 import _set
        px = m / 300
        cols, rows = math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6)
        cl = [mix(d[q], "#000000", k / 8) for q in ("wall", "table") for k in range(7)] + [mix(d[q], C[3], k / 6) for q in ("wall", "table") for k in range(1, 5)] + (d["arc"][2] if d["room"] == "seventies" else []) + ([mix(c, k, q) for c in d["trip"][0] for k, q in (("#000000", 0.0), ("#000000", 0.25), ("#000000", 0.5))] if d["room"] in TRIP else []) + [mix(d["wall"], q[3], 0.35) for q in d["spots"][:9] if d["room"] == "night"] + [*[c for L in d["L"] for c in _METAL[L["metal"]]], "#08070C", "#FFC27A", "#FFF6DC"]
        for L in d["L"]:
            cl += L["C"] + [L["liq"]] + [mix(d[q], L["C"][3], k) for q in ("wall", "table") for k in ((0.06, 0.12, 0.20, 0.30, 0.42) if d["n"] < 4 else (0.10, 0.25))]
        cl = list(dict.fromkeys(cl))
        I = _set((_picture(d, cols, rows) * 255).astype(np.uint8), cl)
        if live:
            clay.show(doc, I, cl, px)
        else:
            _pixels(doc, "Pixels", I + 1, px, [None] + cl, W, H)
    elif live:
        z = m * 1e-4 * (1 + (t or 0.0))
        doc.add("Lamp", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=d["wall"]))

        def paint(w, h):
            from PIL import Image
            k = min(1.0, 1440 / min(w, h))
            tok = anim._T.set(t)
            try:
                a = _picture(d, round(w * k), round(h * k)) * 255
            finally:
                anim._T.reset(tok)
            yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]                     # evenly spread between two steps: no bands
            a = a + ((xx * 0.7548776662 + yy * 0.5698402910) % 1.0).astype(np.float32)[..., None]
            im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
            return im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)
        doc.paint = paint
    else:
        doc.layer("Lamp")
        _cut(doc, d, (1100 if d["n"] < 4 else 960) / m)
    kept = {}

    def part(what):
        """Where the wax is, or the rest of the lamps (effects can go on these alone)."""
        def mask(w, h):
            if (w, h) not in kept:
                k = min(1.0, 720 / min(w, h))
                a, b, P = round(w * k), round(h * k), []
                tok = anim._T.set(t)
                try:
                    _picture(d, a, b, P)
                finally:
                    anim._T.reset(tok)
                wax, all_ = np.zeros((b, a), np.float32), np.zeros((b, a), np.float32)
                for name, x0, x1, M in P[1:]:
                    all_[:, x0:x1] = np.maximum(all_[:, x0:x1], M)
                    if name == "wax":
                        wax[:, x0:x1] = np.maximum(wax[:, x0:x1], M)
                    elif name in ("foot", "stand", "collar", "cap", "glass"):      # a lamp in front hides the wax of the one behind it
                        wax[:, x0:x1] *= 1 - M
                kept.clear()
                kept[w, h] = {"logo": wax, "balls": np.clip(all_ - wax, 0, 1)}
            return kept[w, h][what]
        return mask
    if press.wanted():
        doc.parts = {"logo": part("logo"), "balls": part("balls")}
    one = d["n"] == 1
    metal = "Colorful Metal" if d["mixed"] and d["n"] > 1 else METALS[d["metal"]].title()
    where = {"room": "In A Cozy Room", "dark": "Glowing In The Dark", "color": "On A Bright Wall", "seventies": "On A Seventies Striped Wall", "panels": "On A Wood Panel Wall", "night": "With Night Lights", "checks": "On A Checkered Floor", "waves": "On A Trippy Rainbow Wave Wall", "swirl": "Before A Psychedelic Swirl", "burst": "Before A Psychedelic Sunburst", "melt": "Before Melting Psychedelic Rings"}[d["room"]]
    how = "Dithered Retro Pixel Art" if d["look"] == "dither" else "Smooth Realistic Glow"
    lights = ", Warm Pinhole Lights In The Base" if d["dots"] != "off" else ""
    title = f"{'Classic Lava Lamp' if one else ['Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight'][d['n'] - 2] + ' Classic Lava Lamps'} With {d['nm']} Wax And {metal} Base{lights}, {where}, {how}, Seventies Background"
    inf = _out("lava_classic", f"{d['nm']} Lava Lamp, {metal} Base", title, ["Classic Seventies Lava Lamp", f"{d['nm']} Wax Lamp Glow", "Retro Mood Light"], "A classic lava lamp with a metal stand, its wax lit from below.",
               ["lava lamp", "lamp", "seventies", "retro", "wax", "glow", "metal", "mood light", "vintage", "relaxing", "liquid", "groovy", "decor", "pixel art" if d["look"] == "dither" else "realistic", d["nm"].lower().split()[0]], C[2:5], d["wall"])
    inf["own_page"] = True
    return doc, inf


STYLES = {"lava_classic": "Classic lava lamps (metal base, warm light dots)"}
GENERATORS = {"lava_classic": lava_classic}
