"""Soft light, foil and streaks (own designs):
  soft_orbs    - blurry balls of colour with soft shadows, dithered
  foil_letters - puffed foil letters pressed into a cushion
  streak_discs - discs, rings and moons that run off in fine streaks
  beam_dots    - fields of dots that shoot out of the dark towards us
  ink_mirror   - mirrored blots in bands of colour
  light_peaks  - peaks of light in a frame"""
import math

import numpy as np
import pyclipper as pc

from . import anim, params
from .core import Doc, Shape, circle, luminance, mix, polygon
from .geoart import AND, _out, _put
from .geoart5 import _letter, _off
from .geoart61 import _pixels
from .geoart67 import LOOPS, _loop, _turn
from .geoart68 import _page, _word
from .overprint import SC, _clip, _polys, _union
from .retro3d import BAYER

TAU = math.tau


def _rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0


def _hex(r, g, b):
    return "#%02X%02X%02X" % (int(r), int(g), int(b))


# ---------------------------------------------------------------- areas out of a field of heights
_WAYS = {1: ((3, 0),), 2: ((0, 1),), 3: ((3, 1),), 4: ((1, 2),), 5: ((3, 0), (1, 2)), 6: ((0, 2),), 7: ((3, 2),), 8: ((2, 3),), 9: ((2, 0),), 10: ((0, 1), (2, 3)), 11: ((2, 1),), 12: ((1, 3),), 13: ((1, 0),), 14: ((0, 3),)}
_A69, _B69 = (np.array([[_WAYS[c][q][w] if c in _WAYS and len(_WAYS[c]) > q else 4 for c in range(16)] for q in (0, 1)]) for w in (0, 1))


def _areas(F, level, step, x0=0.0, y0=0.0):
    """Where F lies above the level, as clipper polygons with smooth edges. F[j, i] stands at (x0 + i step, y0 + j step)."""
    G = np.pad(F - level, 1, constant_values=-1e-3)
    G = np.where(np.abs(G) < 1e-9, 1e-9, G)
    up = (G > 0).view(np.uint8)
    A, B, C, D = up[:-1, :-1], up[:-1, 1:], up[1:, 1:], up[1:, :-1]
    code = A + B * 2 + C * 4 + D * 8
    J, I = np.divmod(np.flatnonzero((code - np.uint8(1)) < 14), code.shape[1])
    if not len(J):
        return []
    # the sides of a cell: 0 above, 1 right, 2 below, 3 left; the area lies to the right of the way round
    W2 = 2 * G.shape[1]
    S = np.array([0, 3, 2 * W2, 1, 0])                                        # where the sides of a cell are, counted from its corner
    c, s = code[J, I], 2 * (J * W2 + I)
    a, b = s + S[_A69[0][c]], s + S[_B69[0][c]]
    two = np.flatnonzero((c == 5) | (c == 10))
    if len(two):
        a, b = np.insert(a, two + 1, s[two] + S[_A69[1][c[two]]]), np.insert(b, two + 1, s[two] + S[_B69[1][c[two]]])
    by = np.argsort(a)
    after = by[np.minimum(np.searchsorted(a, b, sorter=by), len(a) - 1)].tolist()      # from every side to the next one
    down = (a & 1).astype(bool)
    j, i = np.divmod(a >> 1, W2)
    small = G.size < 4e5 or G.dtype == np.float64
    p, q = G[j, i], G[j + down, i + ~down]
    if small:
        p, q = p.astype(float), q.astype(float)
    t = p / (p - q)
    if small:
        X, Y = x0 + (i - 1 + np.where(down, 0, t)) * step, y0 + (j - 1 + np.where(down, t, 0)) * step
        P = list(zip((X * SC).astype(np.int64).tolist(), (Y * SC).astype(np.int64).tolist()))
    else:                                                                     # (a large one is reckoned as coarsely as it is kept)
        P = [(int((x0 + (i_ - 1 + (0 if d else t_)) * step) * SC), int((y0 + (j_ - 1 + (t_ if d else 0)) * step) * SC)) for i_, j_, t_, d in zip(i.tolist(), j.tolist(), t, down.tolist())]
    out, done = [], bytearray(len(after))
    for s in range(len(after) - 1, -1, -1):
        if done[s]:
            continue
        R = []
        while not done[s]:
            done[s] = 1
            R.append(P[s])
            s = after[s]
        if len(R) > 3:
            out.append(R)
    return out


# ---------------------------------------------------------------- balls of soft light
ORBS = [("Sunset", "#0B0714", ["#FF3A5E", "#FF9A3C", "#7A2BFF", "#FFE0A0"]), ("Aurora", "#050B14", ["#1FE0B0", "#2A6BFF", "#B03CFF", "#D8FFF0"]), ("Peach", "#F7E6DC", ["#FF6A4A", "#FFB07A", "#E03A8A", "#FFF2D8"]), ("Sky", "#DCE8F6", ["#2A6BFF", "#7AC8FF", "#FF7AB8", "#FFFFFF"]),
        ("Candy", "#F6DCEC", ["#FF3C9A", "#FFB03C", "#8A5BFF", "#FFF0F8"]), ("Ember", "#100504", ["#FF2A14", "#FF9A1E", "#8A0F3A", "#FFE8B0"]), ("Lagoon", "#E2F2EA", ["#0FA98A", "#8AE0C0", "#2A7AE8", "#FFF6C8"]), ("Night", "#070818", ["#3A3CFF", "#FF4AC8", "#19C8FF", "#F0E8FF"]), ("Lemon", "#F8F0CC", ["#FFB01E", "#FF6A3C", "#8AD83C", "#FFFBE0"])]
SAYO = {"one": "One Glowing Orb", "trio": "Three Soft Orbs", "stack": "Stacked Orbs", "eclipse": "Color Eclipse", "grid": "Rows Of Soft Orbs", "cluster": "Floating Orbs"}


def _orbs(rng, W, H, glass=None):
    ch, v = rng.choice, rng.uniform
    want = params.get().background
    P = [q for q in ORBS if (luminance(q[1]) < 0.05 if want == "dark" else luminance(q[1]) > 0.4 if want in ("white", "light") else True)]
    nm, bg, C = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    dark = luminance(bg) < 0.1
    px = max(min(W, H) / 225, math.sqrt(W * H / 82000))
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    m = min(cols, rows)
    Y, X = np.mgrid[0:rows, 0:cols].astype(float) + 0.5
    X, Y = X / m, Y / m
    w, h = cols / m, rows / m
    side = None
    if glass:
        X, Y, side = glass(X, Y, w, h)
    T = TAU * _turn(10)
    how = ch(["one", "trio", "trio", "stack", "eclipse", "eclipse", "grid", "cluster", "cluster"])
    O = []                                                                    # x, y, r, sharpness of the edge
    if how in ("one", "eclipse"):
        O = [(w / 2, h * (0.47 if how == "one" else 0.5), 0.33 if how == "one" else 0.31, 0.06)]
    elif how == "trio":
        k = max(w, h) / 3.0
        r = min(0.30, k * 0.44)
        O = [((w / 2 + (i - 1) * k * 0.92, h / 2) if w >= h else (w / 2, h / 2 + (i - 1) * k * 0.92)) + (r, (0.03, 0.14, 0.32)[i]) for i in range(3)]
        O = O if rng.random() < 0.5 else [(a, b, c, 0.08) for a, b, c, _d in O]
    elif how == "stack":
        n = 3
        r = [0.18, 0.135, 0.095]
        y = h * 0.93 - (h - 2 * sum(r)) * 0.32
        for i in range(n):
            O.append((w / 2, y - r[i], r[i], 0.05))
            y -= 2 * r[i] * 0.97
        if w > 1.3:
            O += [(w * f, h * 0.93 - (h - 2 * sum(r)) * 0.32 - z, z, 0.05) for f, z in ((0.18, 0.13), (0.82, 0.10))]
    elif how == "grid":
        ny = max(2, round(h * ch([2, 3])))
        d = h / ny
        nx = max(2, int(w / d))
        O = [(w / 2 + (i - (nx - 1) / 2) * d, d * (j + 0.5), d * 0.36, 0.05 + 0.25 * i / max(1, nx - 1)) for j in range(ny) for i in range(nx)]
    else:
        for _ in range(500):
            r = v(0.08, 0.25)
            x, y = v(r * 0.8, w - r * 0.8), v(r * 1.0, h - r * 1.1)
            if all(math.hypot(x - a, y - b) > (r + c) * 1.12 for a, b, c, _d in O):
                O.append((x, y, r, v(0.03, 0.2)))
                if len(O) >= 9:
                    break
    ground = _rgb(bg)
    glow = [_rgb(c) for c in C]
    # the page: a breath of colour on it
    a0 = v(0, TAU)
    s = 0.5 + 0.5 * np.sin((X * math.cos(a0) + Y * math.sin(a0)) * 2.6 + T)
    I = ground[None, None] + (glow[1] - ground)[None, None] * (0.05 + 0.10 * s)[..., None]
    lx = v(-0.35, 0.35)
    for q, (x, y, r, soft) in enumerate(O):
        if how in ("cluster", "trio"):
            y = y + 0.02 * math.sin(T + q * 2.1)
        if not dark and how != "eclipse":                                     # a soft shadow under it
            sx, sy = x - lx * r * 0.5, y + r * 1.02
            k = np.exp(-(((X - sx) / (r * 0.95)) ** 2 + ((Y - sy) / (r * 0.34)) ** 2) ** 0.9)
            I = I * (1 - 0.50 * k[..., None] * (1 - 0.6 * glow[0][None, None]))
    p0 = v(0, TAU)
    for q, (x, y, r, soft) in enumerate(O):
        if how in ("cluster", "trio"):
            y = y + 0.02 * math.sin(T + q * 2.1)
        u, z = (X - x) / r, (Y - y) / r
        d = np.hypot(u, z)
        a = p0 + q * 1.3 + T
        c = [glow[(i + q) % 4] if how != "one" else glow[i] for i in range(4)]
        if how == "eclipse":
            ang = np.arctan2(z, u)
            lit = 0.5 + 0.5 * np.cos(ang - a)
            lit2 = 0.5 + 0.5 * np.cos(ang - a - 2.2)
            halo = np.exp(-np.abs(d - 1) * 4.2) * (0.25 + 0.75 * lit)
            rim = np.exp(-((d - 1) / 0.055) ** 2) * (0.15 + 0.85 * lit)
            hue = c[0][None, None] * lit[..., None] + c[2][None, None] * (1 - lit)[..., None]
            hue = hue * (1 - 0.6 * lit2[..., None]) + c[1][None, None] * 0.6 * lit2[..., None]
            k = np.clip(halo * 0.95 + rim * 0.6, 0, 1)[..., None]
            I = I * (1 - k) + hue * k
            k = (np.clip(rim * 0.8, 0, 1) * lit)[..., None]
            I = I * (1 - k) + c[3][None, None] * k
            k = (1 / (1 + np.exp((d - 0.965) * 60)))[..., None]
            body = (ground * (0.35 if dark else 1.0))[None, None] * (1 - 0.16 * (d[..., None] ** 6)) + (c[2] - ground)[None, None] * 0.10 * d[..., None] ** 4
            I = I * (1 - k) + body * k
            continue
        if dark:
            k = (np.exp(-np.clip(d - 0.9, 0, None) * 3.6) * 0.42)[..., None]
            I = I * (1 - k) + c[0][None, None] * k
        parts = [np.exp(-((u - 0.62 * math.cos(a)) ** 2 + (z - 0.62 * math.sin(a)) ** 2) / 0.55), np.exp(-((u - 0.62 * math.cos(a + 2.3)) ** 2 + (z - 0.62 * math.sin(a + 2.3)) ** 2) / 0.60),
                 np.exp(-((u - 0.66 * math.cos(a + 4.2)) ** 2 + (z - 0.66 * math.sin(a + 4.2)) ** 2) / 0.50), 0.95 * np.exp(-((u - lx) ** 2 + (z + 0.42) ** 2) / 0.16)]
        F = np.stack(parts) ** 1.5 + 1e-6
        F /= F.sum(0)
        body = sum(F[i][..., None] * c[i][None, None] for i in range(4))
        body = body * (1 - 0.20 * np.clip(d, 0, 1)[..., None] ** 4 * np.clip(z, 0, 1)[..., None])
        k = np.clip((1 + soft - d) / (2 * soft), 0, 1)
        k = (k * k * (3 - 2 * k))[..., None]
        I = I * (1 - k) + body * k
    if side is not None:                                                      # every rib bright on one side and dark on the other
        k = (np.clip(side * 2, 0, 1) ** 2.4 * 0.38)[..., None]
        I = I * (1 - k) + (1.0 if not dark else 0.62) * k
        k = (np.clip(-side * 2, 0, 1) ** 2.4 * 0.42)[..., None]
        I = I * (1 - k) + ground[None, None] * 0.25 * k
    return _dots(W, H, I, px), (how, nm, bg, C)


def _dots(W, H, I, px, hole=None):
    """A picture in square dots: few steps in each colour, dithered between them. Where hole is true the page stays free."""
    rows, cols = I.shape[:2]
    n = 8
    th = np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2))[:rows, :cols] * 0.996 + 0.002
    Q = np.clip(np.floor(np.clip(I, 0, 1) * n + th[..., None]), 0, n).astype(int)
    key = Q[..., 0] * 81 + Q[..., 1] * 9 + Q[..., 2]
    U, idx = np.unique(key, return_inverse=True)
    idx = idx.reshape(rows, cols) + 1
    table = [None] + [_hex(*(np.array([k // 81, k // 9 % 9, k % 9]) * 255 / n).round()) for k in U.tolist()]
    base = int(np.bincount(idx.ravel()).argmax())
    doc = Doc(W, H, table[base])
    if hole is None:
        idx[idx == base] = 0
    else:
        idx[hole] = 0
    _pixels(doc, "Light", idx, px, table, W, H)
    return doc


def soft_orbs(rng, W, H, pal=None):
    doc, (how, nm, bg, C) = _orbs(rng, W, H)
    title = f"{SAYO[how]} In {nm} Gradient Colors, Dithered Blurry Light Sphere, Soft Aura Glow, Modern Minimal Abstract Background"
    inf = _out("soft_orbs", f"{SAYO[how]} {nm}", title, [f"{SAYO[how]} {nm}", "Dithered Gradient Sphere", "Soft Aura Light"], "Blurry balls of colour whose light turns slowly inside them.",
               ["orb", "sphere", "gradient", "aura", "glow", "dither", "blur", "soft", "light", "minimal", "modern", "abstract", "circle", "colorful", "background", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- foil
FOILS = [("Gold", ["#2E1403", "#7A4306", "#C4841A", "#EDB948", "#FFE9A6", "#FFFFFF"]), ("Gold", ["#2E1403", "#7A4306", "#C4841A", "#EDB948", "#FFE9A6", "#FFFFFF"]), ("Silver", ["#12151C", "#4A5262", "#8E98A8", "#C8D0DA", "#EEF2F6", "#FFFFFF"]), ("Rose Gold", ["#33100E", "#8A3F38", "#CE7F72", "#EDB3A2", "#FFE2D6", "#FFFFFF"]),
         ("Pink", ["#3A0426", "#A01062", "#EE3C9A", "#FF86C2", "#FFD2E8", "#FFFFFF"]), ("Blue", ["#04103A", "#0F3CA8", "#2A7CF0", "#74B8FF", "#D0EAFF", "#FFFFFF"]), ("Green", ["#03200F", "#0A6A35", "#22B060", "#74DE92", "#D4FADC", "#FFFFFF"]), ("Red", ["#2A0204", "#8A0A12", "#E0242A", "#FF6E5E", "#FFCFC0", "#FFFFFF"])]
CLOTH = [("Cream", ["#6E604E", "#A89880", "#D6C8B2", "#EFE6D6", "#FBF6EC", "#FFFFFF"]), ("Silver", ["#343A46", "#7A8494", "#B4BCC8", "#DDE2E8", "#F4F6F8", "#FFFFFF"]), ("Pink", ["#7A2450", "#C4568A", "#F08CB6", "#FBBCD6", "#FFE2EE", "#FFFFFF"]), ("Blue", ["#0C2466", "#2A52B0", "#5C8AE0", "#9CBEF6", "#DCEAFF", "#FFFFFF"]),
         ("Black", ["#000000", "#0C0C12", "#1C1C26", "#343442", "#70708A", "#D8D8F0"]), ("Lilac", ["#3C2A78", "#7458B8", "#A890E0", "#CEBEF4", "#EEE6FF", "#FFFFFF"]), ("Mint", ["#0E5A48", "#3C9A80", "#7CCCB2", "#B4E8D6", "#E4FAF0", "#FFFFFF"]), ("Red", ["#4A0408", "#9A0E18", "#D4242C", "#F0564E", "#FFA898", "#FFF0E8"])]
_PUFF = {}


def _ramp(C, f):
    f = min(1.0, max(0.0, f)) * (len(C) - 1)
    i = min(len(C) - 2, int(f))
    return mix(C[i], C[i + 1], f - i)


def _puff(M):
    """How high a cushion stands that is held down along the edges of M (0..1): slowly from a coarse net to a fine one."""
    nets = [M]
    while min(nets[-1].shape) > 24:
        A = nets[-1]
        A = A[:A.shape[0] // 2 * 2, :A.shape[1] // 2 * 2]
        nets.append((A[::2, ::2] + A[1::2, ::2] + A[::2, 1::2] + A[1::2, 1::2]) / 4)
    U = np.zeros_like(nets[-1])
    for lv in range(len(nets) - 1, -1, -1):
        A, s = nets[lv], 4.0 ** lv
        if U.shape != A.shape:
            U = np.repeat(np.repeat(U, 2, 0), 2, 1)
            U = np.pad(U, ((0, max(0, A.shape[0] - U.shape[0])), (0, max(0, A.shape[1] - U.shape[1]))), mode="edge")[:A.shape[0], :A.shape[1]]
        K = np.clip(A * 2 - 0.6, 0, 1)
        for _ in range(70):
            V = np.pad(U, 1)
            U = K * ((V[:-2, 1:-1] + V[2:, 1:-1] + V[1:-1, :-2] + V[1:-1, 2:]) / 4 + s / 4)
    return U


def _blur(A, n):
    for _ in range(n):
        V = np.pad(A, 1, mode="edge")
        A = (V[1:-1, 1:-1] * 2 + V[:-2, 1:-1] + V[2:, 1:-1] + V[1:-1, :-2] + V[1:-1, 2:]) / 6
    return A


def _round(P, d):
    """P wider (or, below 0, narrower) by d, with round corners."""
    c = pc.PyclipperOffset(2.0, SC * 0.2)
    c.AddPaths(P, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    return c.Execute(d * SC)


def _lines(word, A):
    lines = word.split()
    if A < 0.9:
        lines = [t[i:i + k] for t in lines for k in (len(t) if len(t) < 5 else math.ceil(len(t) / 2),) for i in range(0, len(t), k)]
    elif A > 1.4 and len(lines) == 1 and len(word) > 6:
        lines = [word[:math.ceil(len(word) / 2)], word[math.ceil(len(word) / 2):]]
    return lines


def _tone(U, steep, shiny, ph, a):
    """How bright a cushion of the heights U is under a light that stands at the angle a."""
    U = _blur(U, 2)
    gy, gx = np.gradient(U)
    gx, gy = gx * steep, gy * steep
    n = np.sqrt(gx * gx + gy * gy + 1)
    nx, ny, nz = -gx / n, -gy / n, 1 / n
    L = (math.sin(a) * 0.62, -0.62 * math.cos(a), 0.62)
    d = nx * L[0] + ny * L[1] + nz * L[2]
    up = -(ny * math.cos(a) - nx * math.sin(a))
    hx, hy, hz = L[0] / 1.55, L[1] / 1.55, (L[2] + 1) / 1.85
    s = np.clip(nx * hx + ny * hy + nz * hz, 0, 1)
    if shiny:                                                                 # a room in it: light above, a dark edge, a warm floor
        t = 0.36 + 0.34 * d + 0.26 * np.sin(up * 4.6 + ph) * (1 - nz * 0.35) + 0.70 * s ** 30 - 0.50 * (1 - nz) ** 3
        return t + 0.34 * np.exp(-((up + 0.80) / 0.13) ** 2)
    return 0.36 + 0.44 * d + 0.16 * s ** 16 - 0.22 * (1 - nz) ** 2


def _foil(doc, W, H, parts, C, a, seen):
    """Puffed foil: parts = [(shapes, ramp of colours)]. C: the ramp of the cushion they are pressed into (None: they float)."""
    from PIL import Image, ImageDraw
    m = min(W, H)
    step = max(m / 230, math.sqrt(W * H / 90000))
    cols, rows = math.ceil(W / step) + 1, math.ceil(H / step) + 1
    G = [r for R, _f in parts for r in R]
    seen = (seen, W, H, C is None)
    if seen not in _PUFF:
        im = Image.new("L", (cols * 4, rows * 4), 0)
        d = ImageDraw.Draw(im)
        for r in sorted(G, key=lambda r: -abs(pc.Area(r))):
            d.polygon([((a / SC / step + 0.5) * 4, (b / SC / step + 0.5) * 4) for a, b in r], fill=255 if pc.Orientation(r) else 0)
        M = np.asarray(im, float).reshape(rows, 4, cols, 4).mean((1, 3)) / 255
        lo = None
        if C is not None:
            E = 1 - M
            rim = max(2, round(m * 0.012 / step))
            E[:rim], E[-rim:], E[:, :rim], E[:, -rim:] = 0, 0, 0, 0
            lo = np.sqrt(_puff(E) + 0.02)
        if len(_PUFF) > 3:
            _PUFF.clear()
        _PUFF[seen] = (M, np.sqrt(_puff(M) + 0.02), lo)
    M, hi, lo = _PUFF[seen]
    page, levels = _page(W, H), (64 if len(parts) < 2 else 44) if anim.t() is None else 44
    doc.fine = anim.t() is not None
    doc.layer("Cushion")
    doc.layer("Letters")
    if C is not None:                                                         # the cushion, in many fine steps
        T = _tone(lo, 1.05, False, 0.0, a)
        drop = _blur(np.roll(M, (round(m * 0.012 / step), round(-m * 0.010 * math.sin(a) / step)), (0, 1)), 14)
        T = _blur(T - 0.20 * drop, 2)
        for q in range(1, levels):
            f = q / levels
            R = _areas(T, f, step, 0.0, 0.0)
            if R:
                _put(doc, "Cushion", _clip(R, page, AND), _ramp(C, f + 0.5 / levels))
            elif q > 6 and T.max() < f:
                break
        low = int(max(0, min(levels - 1, math.floor(T.min() * levels))))
        doc.background = _ramp(C, (low + 0.5) / levels)
    # the foil: its light carries on a little past the edge, then the true outline cuts it
    T = _tone(hi, 1.55, True, 0.9, a)
    K = (M > 0.55) * 1.0
    for _ in range(5):
        V, N = np.pad(T * K, 1), np.pad(K, 1)
        S = V[:-2, 1:-1] + V[2:, 1:-1] + V[1:-1, :-2] + V[1:-1, 2:]
        Z = N[:-2, 1:-1] + N[2:, 1:-1] + N[1:-1, :-2] + N[1:-1, 2:]
        T = np.where(K > 0, T, S / np.maximum(Z, 1))
        K = np.maximum(K, Z > 0)
    T = np.where(K > 0, _blur(T, 1), 0)
    for R, F in parts:
        _put(doc, "Letters", _clip(_off(R, m * 0.0035), page, AND), mix(F[0], (C or F)[0], 0.5))
        _put(doc, "Letters", _clip(R, page, AND), _ramp(F, 0.02))
    for q in range(1, levels):
        f = q / levels
        Q = _areas(T, f, step, 0.0, 0.0)
        for R, F in parts if Q else ():
            _put(doc, "Letters", _clip(Q, R, AND), _ramp(F, f + 0.5 / levels))


def _set_words(word, key, W, H, gap=0.17, lead=0.17, tall=1.95, wide=0.84, room=0.80, narrow=0.5, broad=1.35, top=0.5):
    """The letters of a word, set as large as the page allows: [(shapes, x, y, width, height)]."""
    A = W / H
    lines = _lines(word, A)
    wid = lambda t: sum(_letter(q, key)[1] / 1000 for q in t) + gap * (len(t) - 1)
    wide, room = W * wide, H * room
    hs = [min(wide / wid(t) * tall, room / len(lines)) for t in lines]
    k = min(1.0, room / (sum(hs) + lead * sum(hs[:-1])))
    hs = [q * k for q in hs]
    y = (H - sum(hs) - lead * sum(hs[:-1])) * top
    out = []
    for t, h in zip(lines, hs):
        s = min(broad, max(narrow, wide / (wid(t) * h)))
        x = (W - wid(t) * h * s) / 2
        for q in t:
            R, w = _letter(q, key)
            out.append(([[(int(a / 1000 * h * s + x * SC), int(b / 1000 * h + y * SC)) for a, b in r] for r in R], x, y, w / 1000 * h * s, h))
            x += (w / 1000 + gap) * h * s
        y += h * (1 + lead)
    return out


def _fat(G, h):
    """Rounder and a little fatter, as if blown up."""
    return _round(_round(G, -h * 0.0245), h * 0.0525)


def foil_letters(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    word = _word(rng)
    fn, F = ch(FOILS)
    want = params.get().background
    cloth = [c for c in CLOTH if c[0] != fn and (c[0] == "Black" if want == "dark" else c[0] in ("Cream", "Silver") if want in ("white", "light") else True)] or CLOTH[:1]
    cn, C = ch(cloth)
    key = ch(["fredoka", "fredoka", "montserrat_bold"])
    L = _set_words(word, key, W, H)
    G = _fat([r for q in L for r in q[0]], min(q[4] for q in L))
    a = v(-0.5, 0.5) + 0.75 * math.sin(TAU * _turn(8))
    doc = Doc(W, H, _ramp(C, 0.5))
    _foil(doc, W, H, [(G, F)], C, a, (word, key))
    nice = word.title()
    title = f"{nice} In Puffy {fn} Foil Balloon Letters On A Soft {cn} Cushion, Inflated 3D Metallic Typography, Shiny Embossed Lettering"
    inf = _out("foil_letters", f"{fn} Foil Letters {nice}", title, [f"{nice} {fn} Foil Letters", f"{nice} Inflated Metal Type", "Puffy 3D Lettering"], f"The word {nice} in puffed foil, pressed into a cushion.",
               ["typography", "3d letters", "foil", "balloon", "inflated", "puffy", "metallic", fn.lower(), "shiny", "embossed", "lettering", "luxury", "word"] + word.lower().split(), [F[2], F[3], C[3]], doc.background)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- streaks
def streak_discs(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    want = params.get().background
    paper = want in ("white", "light") or (want == "palette" and rng.random() < 0.2)
    bg = ("#FFFFFF" if want == "white" else "#F6F1E6") if paper else ch(["#050509", "#0A0A16", "#12060E", "#04120F"])
    nm, C = ch([("Neon", ["#5A6BFF", "#14B04A", "#FF1F57"]), ("Sunset", ["#FFB02A", "#FF4A3C", "#B01F9A"]), ("Ice", ["#E8F6FF", "#4AC8FF", "#3A3CFF"]), ("Candy", ["#FF5FB4", "#FFD23C", "#2FC4FF"]), ("Violet", ["#F4E8FF", "#A05BFF", "#3A1FE0"]), ("Tropic", ["#19D3A2", "#FFE04A", "#FF5A3C"])])
    C = [mix(c, "#5A6BFF", 0.75) if paper and luminance(c) > 0.7 else c for c in C]
    kind = ch(["discs", "discs", "discs", "moon", "moon", "rings", "eye", "bars"])
    turn = {"down": 0.0, "left": math.pi / 2, "right": -math.pi / 2, "slant": ch([-1, 1]) * 0.6}[ch(["down", "down", "left", "right", "slant"]) if kind != "bars" else "down"]
    ca, sa = math.cos(turn), math.sin(turn)
    S = []                                                                    # middle, radius, inner radius, colour
    if kind == "discs":
        n = 3 if A < 1.3 else ch([3, 5])
        r = min(m * (0.33 if n == 3 else 0.29), max(W, H) / (1.45 * (n - 1) + 2.3))
        for i in range(n):
            o = (i - (n - 1) / 2) * r * 1.45
            S.append(((W / 2 + o, H * (0.42 if turn == 0 else 0.5)) if A > 0.9 else (W / 2, H * 0.47 + o), r, 0.0, C[i % 3]))
    elif kind == "moon":
        S = [((W / 2, H * 0.46), m * 0.37, 0.0, C[0])]
    elif kind == "rings":
        S = [((W / 2, H * 0.46), m * r, m * (r - 0.055), C[i % 3]) for i, r in enumerate((0.40, 0.30, 0.20))] + [((W / 2, H * 0.46), m * 0.09, 0.0, C[0])]
    elif kind == "eye":
        S = [((W / 2, H * 0.45), m * 0.40, m * 0.25, C[2]), ((W / 2, H * 0.45), m * 0.21, 0.0, C[1]), ((W / 2, H * 0.45), m * 0.085, 0.0, mix(C[0], "#FFFFFF", 0.4))]
    else:
        n = max(3, round(4 * A))
        for i in range(n):
            S.append(((W * (i + 0.5) / n, H * (0.27 + 0.10 * math.sin(i * 1.7 + v(0, 0.4)))), W / n * 0.45, 0.0, C[i % 3]))
    doc = Doc(W, H, bg)
    doc.layer("Streaks")
    page = _page(W, H)
    t = TAU * _turn(7)
    glare = {"discs": 0.0, "moon": 0.85}.get(kind, 0.55)
    deep, bodies, coats = 26, [], []
    for q, ((cx, cy), r, hole, c) in enumerate(S):
        N = max(36, round(r / m * 330))
        waves = [(v(1.5, 4.0), v(0, TAU), 0.5), (v(6, 11), v(0, TAU), 0.32), (v(17, 29), v(0, TAU), 0.26)]
        fine, ph = [rng.random() for _ in range(N)], [v(0, TAU) for _ in range(N)]
        L = []
        for i in range(N):
            f = (i + 0.5) / N
            z = 0.5 + sum(k * math.sin(TAU * f * a * 0.5 + b + math.sin(t + b) * 2.0) for a, b, k in waves) * 0.5
            z = max(0.0, min(1.0, z)) * 0.72 + 0.28 * fine[i] ** 2
            L.append(r * (0.08 + (1.25 if kind != "bars" else 3.2) * z ** 1.6) * (0.80 + 0.42 * math.sin(t + ph[i])))
        spin = lambda x, y: (cx + x * ca - y * sa, cy + x * sa + y * ca)
        body = None
        for k in range(deep):                                                 # long and dim at the back, short and bright in front
            g = k / (deep - 1)
            reach = (1 - g) ** 1.35
            P = [(r * math.cos(math.pi + math.pi * e / 48), r * math.sin(math.pi + math.pi * e / 48)) for e in range(49)]
            for i in range(N - 1, -1, -1):
                x0, x1 = -r + 2 * r * i / N, -r + 2 * r * (i + 1) / N
                y0, y1 = math.sqrt(max(0.0, r * r - x0 * x0)), math.sqrt(max(0.0, r * r - x1 * x1))
                far = (y0 + y1) / 2 + L[i] * reach
                w = (x1 - x0) * 0.10
                P += [(x1, y1 - r * 0.02), (x1 - w, max(y1, far * 0.97 + y1 * 0.03)), ((x0 + x1) / 2, far + r * 0.012 * reach), (x0 + w, max(y0, far * 0.97 + y0 * 0.03)), (x0, y0 - r * 0.02)]
            R = _union(_polys([[spin(x, y) for x, y in P]]))
            if hole:
                h0 = [(hole * math.cos(TAU * e / 90), hole * math.sin(TAU * e / 90)) for e in range(90)]
                # the inner edge runs down as well
                H0 = [(x, y + (L[min(N - 1, max(0, int((x + r) / (2 * r) * N)))] * reach * 0.0)) for x, y in h0]
                R = _clip(R, _polys([[spin(x, y) for x, y in H0]]), pc.CT_DIFFERENCE)
            R = _clip(R, page, AND)
            col = mix(bg, c, 0.10 + 0.90 * g ** 1.25)
            coats.append((k, R, col))
            body = R
        bodies.append((body, c))
        if hole:
            continue
        for k in range(1, 23):                                                # its own light, brightest away from the streaks
            g = k / 22
            z = r * (1 - 0.88 * g)
            x, y = spin(0, -r * 0.62 * g * 0.18)
            coats.append((deep, _clip(_polys([[(x + z * math.cos(TAU * e / 80), y + z * math.sin(TAU * e / 80)) for e in range(80)]]), page, AND), mix(c, "#FFFFFF", glare * g ** 1.3)))
    for k, R, col in sorted(coats, key=lambda q: q[0]):                       # all streaks lie behind all discs
        _put(doc, "Streaks", R, col)
    if kind == "discs":                                                       # where two meet their light adds up
        for (a, c), (b, d) in zip(bodies, bodies[1:]):
            x = _rgb(c), _rgb(d)
            z = 1 - (1 - x[0]) * (1 - x[1]) if not paper else x[0] * x[1]
            _put(doc, "Streaks", _clip(a, b, AND), _hex(*(z * 255).round()))
    say = {"discs": "Color Discs", "moon": "Melting Moon", "rings": "Target Rings", "bars": "Falling Light Drops", "eye": "Streaked Eye"}[kind]
    title = f"{say} Running Off In Fine Streaks, {nm} Colors, Pixel Sorting Glitch Art Circle, Dripping Light, Modern Abstract Poster"
    inf = _out("streak_discs", f"Streaked {say} {nm}", title, [f"Streaked {say}", "Dripping Light Circles", "Pixel Sort Abstract"], "Discs of colour that run off in fine streaks of light.",
               ["circle", "streaks", "drip", "melting", "pixel sorting", "glitch art", "light", "abstract", "modern", "poster", "gradient", "neon", "motion", nm.lower()], C, bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- beams
def beam_dots(rng, W, H, pal=None, loops=None, inside=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    nm, C = ch(loops or LOOPS)
    black = ch(["#000000", "#05050C", "#0A0412", "#02100E"])
    doc = Doc(W, H, black)
    doc.layer("Beams")
    lay = ch(["grid", "hex", "rings", "wave", "wave"])
    form = ch(["dot", "dot", "dot", "square", "square", "ring"])
    d = m / ch([7, 9, 11])
    if inside:                                                                # a figure needs small dots
        lay, form, d = ch(["grid", "hex"]), ch(["dot", "dot", "square"]), m / ch([15, 18, 21])
    P = []
    t = TAU * _turn(6)
    p0, big = v(0, TAU), v(0.27, 0.36)
    if lay == "rings":
        for q in range(0, math.ceil(math.hypot(W, H) / 2 / d) + 1):
            n = max(1, 6 * q)
            for i in range(n):
                a = TAU * i / n + q * 0.12
                P.append((W / 2 + q * d * math.cos(a), H / 2 + q * d * math.sin(a), 0.5 + 0.5 * math.sin(q * 0.9 - t + p0)))
    else:
        dy = d * (0.866 if lay == "hex" else 1)
        for j in range(-math.ceil(H / dy / 2) - 1, math.ceil(H / dy / 2) + 2):
            for i in range(-math.ceil(W / d / 2) - 1, math.ceil(W / d / 2) + 2):
                x, y = W / 2 + (i + (0.5 if lay == "hex" and j % 2 else 0)) * d, H / 2 + j * dy
                P.append((x, y, 0.5 + 0.5 * math.sin(x / m * 4.2 + math.sin(y / m * 3.4 + p0) * 1.4 - t) if lay == "wave" else 0.5 + 0.5 * math.sin((x + y) / m * 2.4 - t)))
    if inside:                                                                # large where a figure lies, small round it
        P = [(x, y, inside((x - W / 2) / m, (y - H / 2) / m, s)) for x, y, s in P]
    vx, vy = W * v(0.25, 0.75) + m * 0.20 * math.cos(t + p0), H * v(0.3, 0.7) + m * 0.16 * math.sin(t + p0)
    reach, K = v(0.35, 0.60), 74 if not inside else 36
    hue, span = v(0, 1) + _turn(9), v(0.5, 0.9)
    for k in range(K):
        g = k / (K - 1)
        z = (1 - reach) + reach * g ** 0.9                                    # 1 = at the front
        for x, y, s in P:
            r = d * big * (0.45 + 0.75 * s) * z
            X, Y = vx + (x - vx) * z, vy + (y - vy) * z
            if not (-r < X < W + r and -r < Y < H + r):
                continue
            c = _loop(C, hue + span * 0.5 * math.hypot(x - W / 2, y - H / 2) / m + 0.35 * (1 - g))
            c = mix(c, "#FFFFFF", 0.18) if luminance(c) > 0.08 else mix(c, "#FFFFFF", 0.42)
            c = c if not inside else _loop(C, hue + 0.30 * math.hypot(x - W / 2, y - H / 2) / m + 0.35 * (1 - g))
            c = mix(black, c, 0.90 * g ** 1.7)
            if k == K - 1:
                c = mix(c, "#FFFFFF", 0.82 if not inside else 0.10)
            if form == "square":
                S = polygon([(X - r * 0.86, Y - r * 0.86), (X + r * 0.86, Y - r * 0.86), (X + r * 0.86, Y + r * 0.86), (X - r * 0.86, Y + r * 0.86)])
            else:
                S = circle(X, Y, r)
            doc.add("Beams", Shape(S, fill=c))
    if form == "ring":                                                        # open at the front: one looks into the tubes
        for x, y, s in P:
            r = d * big * (0.45 + 0.75 * s)
            if not (-r < x < W + r and -r < y < H + r):
                continue
            for e in range(12):
                q = 1 - e / 11 * 0.05
                doc.add("Beams", Shape(circle(vx + (x - vx) * q, vy + (y - vy) * q, r * 0.70 * (1 - e * 0.03)), fill=mix(_loop(C, hue + 0.4 + span * 0.5 * math.hypot(x - W / 2, y - H / 2) / m), black, 0.30 + 0.70 * e / 11)))
    fm = {"dot": "Dots", "square": "Squares", "ring": "Tubes"}[form]
    title = f"3D Light Beams Of {fm} In {nm} Colors, Glowing Rods Shooting Out Of The Dark, Perspective Zoom Grid, Futuristic Abstract Background"
    inf = _out("beam_dots", f"Light Beam {fm} {nm}", title, [f"Glowing Beam {fm}", "Zooming Light Grid", "3D Rod Field"], "A field of light rods that shoot out of the dark towards us.",
               ["beams", "light", "dots", "3d", "zoom", "perspective", "grid", "glow", "neon", "futuristic", "abstract", "technology", "background", "gradient", nm.lower()], C[:3], black)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- mirrored blots
BLOTS = [("Prism", "#0B0608", ["#E8281E", "#FF8A1E", "#FFD83A", "#FFFFFF", "#5AD8D0", "#3C50E0", "#B03CC8"]), ("Retro", "#17110E", ["#F0501E", "#F4B43C", "#FFF0D0", "#2FA8A0", "#17505A"]), ("Acid", "#0A1408", ["#1FA64A", "#C8F53A", "#FFFFFF", "#FF5FC0", "#6A2AE0"]), ("Ice", "#060A18", ["#2A3CFF", "#19B8FF", "#C8F6FF", "#FFFFFF", "#8A6AFF"]),
         ("Paper", "#F6EDE0", ["#FF5A3C", "#FFC23C", "#0FA98A", "#1F4BC8", "#14142A"]), ("Bloom", "#FFE3EC", ["#FF5FA8", "#C81F7A", "#5A1F8A", "#FF9A3C", "#FFF0C0"]), ("Forest", "#0C1A12", ["#0F6A4A", "#5AC86A", "#F4E89A", "#FF7A4A", "#C42A4A"])]


def ink_mirror(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    P = [q for q in BLOTS if (luminance(q[1]) < 0.05 if want == "dark" else luminance(q[1]) > 0.5 if want in ("white", "light") else True)]
    nm, bg, C = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    step = max(m / 210, math.sqrt(W * H / 75000))
    cols, rows = math.ceil(W / step) + 1, math.ceil(H / step) + 1
    Y, X = np.mgrid[0:rows, 0:cols].astype(float)
    X, Y = (X * step - W / 2) / m, (Y * step - H / 2) / m
    how = ch(["two", "four", "four", "five", "eight", "tiles", "tiles"])
    r, a = np.hypot(X, Y), np.arctan2(-X, Y)
    if how == "two":
        U, V = np.abs(X), Y
    elif how == "four":
        U, V = np.abs(X), np.abs(Y)
    elif how == "tiles":
        k = ch([0.5, 0.36])
        U, V = np.abs((X + k / 2) % k - k / 2), np.abs((Y + k / 2) % k - k / 2)
    else:
        n = 5 if how == "five" else 8
        b = np.abs((a + math.pi / n) % (TAU / n) - math.pi / n)
        U, V = r * np.cos(b), r * np.sin(b)
    t = TAU * _turn(12)
    F, sc = np.zeros_like(U), 1.0 if how != "tiles" else 1.7
    # soft corners where the halves meet
    U, V = np.sqrt(U * U + 0.0012), (np.sqrt(V * V + 0.0012) if how != "two" else V)
    for _ in range(7):
        fx, fy, p = v(7, 17) * sc * ch([-1, 1]), v(7, 17) * sc * ch([-1, 1]), v(0, TAU)
        F = F + np.sin(U * fx + V * fy + p + ch([-1, 1]) * t * ch([0, 1]) + 0.9 * np.sin(U * fy * 0.6 - V * fx * 0.6 + p * 1.7 + 0.6 * math.sin(t + p))) / 7 * 1.6
    F = _blur(F, 2) / 0.42                                                    # (about -2 .. 2)
    alone = how != "tiles" and rng.random() < 0.55
    if alone:                                                                 # one figure in the middle
        F = F * 0.75 + 1.15 - (r / (0.45 if how != "two" else 0.42)) ** 4 * 2.6
    doc = Doc(W, H, bg)
    doc.layer("Ink")
    page = _page(W, H)
    n = len(C)
    rounds = 2 if n < 7 else 1
    lv = np.linspace(-0.25 if alone else -0.7, 2.0 if alone else 1.5, n * rounds)
    for i, f in enumerate(lv):
        R = [z for z in _areas(F, float(f), step) if len(z) > 6]
        if R:
            _put(doc, "Ink", _clip(R, page, AND), C[i % n])
    say = {"two": "Mirrored Ink Blot", "four": "Fourfold Ink Figure", "five": "Fivefold Ink Flower", "eight": "Eightfold Ink Mandala", "tiles": "Mirrored Ink Pattern"}[how]
    title = f"{say} In {nm} Color Bands, Symmetrical Psychedelic Liquid Shapes, Kaleidoscope Fluid Art, Flat Retro Abstract Background"
    inf = _out("ink_mirror", f"{say} {nm}", title, [f"{say} {nm}", "Psychedelic Mirror Shapes", "Kaleidoscope Liquid Art"], "A flowing blot, mirrored, in bands of colour.",
               ["symmetry", "mirror", "ink blot", "psychedelic", "kaleidoscope", "liquid", "fluid", "abstract", "retro", "bands", "colorful", "trippy", "flat", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- peaks
FRAMES = {"hexagon": "Hexagon", "diamond": "Diamond", "circle": "Circle", "arch": "Arch", "slab": "Slanted Frame", "triangle": "Triangle"}


def _frame(kind, R):
    if kind == "hexagon":
        return [(R * math.sin(TAU * i / 6), -R * math.cos(TAU * i / 6)) for i in range(6)]
    if kind == "diamond":
        return [(0, -R), (R, 0), (0, R), (-R, 0)]
    if kind == "circle":
        return [(R * 0.94 * math.cos(TAU * i / 120), R * 0.94 * math.sin(TAU * i / 120)) for i in range(120)]
    if kind == "arch":
        w = R * 0.66
        return [(w * math.cos(math.pi + math.pi * i / 50), -R * 0.32 + w * math.sin(math.pi + math.pi * i / 50)) for i in range(51)] + [(w, R * 0.96), (-w, R * 0.96)]
    if kind == "slab":
        return [(-R * 0.62, -R * 0.94), (R * 0.62, -R * 0.94), (R * 0.62, R * 0.44), (-R * 0.62, R * 0.96)]
    return [(0, -R * 0.98), (R * 0.98, R * 0.76), (-R * 0.98, R * 0.76)]


def light_peaks(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    A = W / H
    want = params.get().background
    paper = want in ("white", "light") or (want == "palette" and rng.random() < 0.2)
    bg = ("#FFFFFF" if want == "white" else "#F6F1E6") if paper else ch(["#050508", "#0A0A1C", "#12080A"])
    LIGHT = ["#2A3CFF", "#19B8FF", "#5CF0E0", "#FFFFFF", "#FFE24A", "#FF7A1E", "#FF2A2A"]
    nm, C = ch([("Spectrum", LIGHT), ("Spectrum", LIGHT), ("Dusk", ["#3A1FA0", "#8A3CE0", "#FF5FB4", "#FFE8D0", "#FFB43C", "#FF5A2A", "#C81F3C"]), ("Lagoon", ["#0A4A6A", "#128AA0", "#3CD8B8", "#F4FFE8", "#D8F05A", "#5AC83C", "#0F8A4A"]), ("Retro", ["#17505A", "#2FA8A0", "#8AD8C0", "#FFF0D0", "#F4B43C", "#F0701E", "#C8321E"])])
    if paper:
        C = C[:3] + ["#14142A"] + C[4:]
    kinds = list(FRAMES)
    rng.shuffle(kinds)
    n = 1 if A < 1.25 else 2 if A < 2.0 else 3
    if A < 0.8 and rng.random() < 0.5:
        spots = [(W / 2, H * (0.27 + 0.46 * i), min(W * 0.42, H * 0.21)) for i in range(2)]
    else:
        spots = [(W * (i + 0.5) / n if n > 1 else W / 2, H / 2, min(W / n * 0.45, H * 0.43)) for i in range(n)]
    doc = Doc(W, H, bg)
    for L in ("Peaks", "Frames", "Orbs"):
        doc.layer(L)
    page = _page(W, H)
    for q, (cx, cy, R) in enumerate(spots):
        kind = kinds[q % len(kinds)]
        F = _polys([[(cx + x, cy + y) for x, y in _frame(kind, R)]])
        slip, side = R * v(0.045, 0.07), ch([-1, 1])
        t = TAU * _turn(6) + q
        for k, c in zip((-1, 1, 0), (C[0], C[-1], "#FFFFFF" if not paper else "#14142A")):   # the frame, in light that does not quite meet
            Z = [[(a + int(k * slip * side * SC), b + int(k * slip * 0.8 * SC)) for a, b in r] for r in F]
            Z = _off(Z, R * 0.012)
            _put(doc, "Frames", _clip(_clip(Z, _off(Z, -R * 0.024), pc.CT_DIFFERENCE), page, AND), c)
        inner = _off(F, -R * 0.05)
        hills = [(v(-0.8, 0.8), v(0.05, 0.16), v(0.25, 0.75), v(0, TAU)) for _ in range(9)] + [(v(-0.3, 0.3), v(0.10, 0.2), v(0.75, 0.95), v(0, TAU))]
        rough = [(ch([9, 13, 17, 23]), v(0, TAU), v(0.012, 0.032)) for _ in range(4)]
        low = 0.42 if kind not in ("triangle", "arch") else 0.50
        N = 150

        def top(x, lift, shift):
            y = 0.0
            for a, w, h, p in hills:
                y = max(y, 0) + h * math.exp(-abs((x - a - shift - 0.07 * math.sin(t + p)) / w) ** 1.45) * (0.72 + 0.42 * math.sin(t + p * 2)) * 0.62
            y += sum(k * math.sin(f * x + p + math.sin(t + p)) for f, p, k in rough)
            return low - lift - 1.12 * math.tanh(y * 0.80)
        for k, c in enumerate(C):                                             # blue and tall behind, white and then fire in front
            lift = 0.17 - 0.115 * k if k < 4 else -0.17 - 0.12 * (k - 3) * 1.0
            wob = side * 0.030 * (3 - k)
            if k < 4:
                E = [(-1.05 + 2.1 * i / N, top(-1.05 + 2.1 * i / N, lift, wob)) for i in range(N + 1)]
            else:                                                             # the ground: bands that follow the lower edge
                E = [(-1.05 + 2.1 * i / N, low + 0.16 + 0.105 * (k - 4) + 0.030 * math.sin((-1.05 + 2.1 * i / N) * 5 + t + k * 0.5)) for i in range(N + 1)]
            Z = _polys([[(cx + x * R, cy + y * R) for x, y in E] + [(cx + 1.1 * R, cy + 1.2 * R), (cx - 1.1 * R, cy + 1.2 * R)]])
            _put(doc, "Peaks", _clip(_clip(Z, inner, AND), page, AND), c)
        # three discs of light, near the frame's upper corner
        z = R * v(0.12, 0.17)
        ox, oy = cx + side * R * (0.62 if kind not in ("triangle",) else 0.55), cy - R * (0.60 if kind != "triangle" else 0.42)
        ring = [_polys([[(ox + z * math.cos(TAU * e / 60), oy + k * z * (0.42 + 0.12 * math.sin(t)) + z * math.sin(TAU * e / 60)) for e in range(60)]]) for k in (-1, 0, 1)]
        for k, c in zip((0, 2, 1), (C[0], C[-1], C[3])):
            _put(doc, "Orbs", _clip(ring[k], page, AND), c)
        _put(doc, "Orbs", _clip(ring[0], ring[1], AND), C[2])
        _put(doc, "Orbs", _clip(ring[2], ring[1], AND), C[4])
        _put(doc, "Orbs", _clip(_clip(ring[0], ring[1], AND), ring[2], AND), C[3])
    say = f"Light Peaks In A {FRAMES[kinds[0]]}" if len(spots) == 1 else "Framed Light Peaks"
    title = f"{say}, Sound Wave Mountains In {nm} Colors, Geometric Badge With Prism Edges, Retro Futuristic Abstract Landscape"
    inf = _out("light_peaks", f"{say} {nm}", title, [f"{say} {nm}", "Spectrum Mountain Badge", "Sound Wave Landscape"], "Peaks of light in a frame, blue and tall behind, white in front, fire underneath.",
               ["mountains", "sound wave", "geometric", "frame", "badge", "spectrum", "prism", "retro", "futuristic", "landscape", "abstract", "equalizer", "music", nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"soft_orbs": "Soft dithered orbs of light", "foil_letters": "Puffy foil letters (type a word)", "streak_discs": "Discs that run off in streaks", "beam_dots": "Light beams out of the dark", "ink_mirror": "Mirrored ink in color bands", "light_peaks": "Peaks of light in a frame"}
GENERATORS = {"soft_orbs": soft_orbs, "foil_letters": foil_letters, "streak_discs": streak_discs, "beam_dots": beam_dots, "ink_mirror": ink_mirror, "light_peaks": light_peaks}
