"""Dream hills (own designs): a wide swell under a deep blue sky with white things afloat in it, in lime green, blue and white - but made of other stuff than
grass and air: stripes, checks, little domes, terraces or a stirred liquid below, and rings, stars, blobs or bubbles in place of clouds. Light and shade
wander over the ground, and the ground itself rolls slowly."""
import math

import numpy as np

from . import anim, clay, params, picks
from .core import Doc, Shape, mix, polygon
from .geoart61 import _out, _pixels
from .geoart103 import _shapes

TAU = math.tau
_KEPT = {}
STUFF = {"stripes": "Striped", "checks": "Checkered", "domes": "Bubble Covered", "steps": "Terraced", "goo": "Swirled Liquid", "bands": "Ribbon Banded"}
# (name, sky at the top, at the horizon, clouds, their shade, ground bright, ground, ground dark, the other colour of the ground, spots)
SETS = [("Lime And Blue", "#1450E0", "#A9D6FA", "#FFFFFF", "#8FB4EE", "#A6E800", "#5DB010", "#17480A", "#F4FFE0", "#FFE600"),
        ("Lime And Blue", "#1148DA", "#8EC4F8", "#FFFFFF", "#7FA6EA", "#98E000", "#4C9F0E", "#123C08", "#1F63E8", "#FFE600"),
        ("Lime And Blue", "#1E5CEB", "#B8E0FC", "#FFFFFF", "#9ABBF0", "#B4F000", "#64B80C", "#1B500A", "#0E3A08", "#FFF04A"),
        ("Lime And Blue", "#0F3FCF", "#7FB8F6", "#FFFFFF", "#86ABEC", "#8FDC04", "#3F9412", "#0F3A0C", "#FFE81A", "#FFFFFF")]


def _rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def _make(rng, W, H):
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    d = dict(W=W, H=H, wide=W / m, high=H / m, set=list(ch(SETS)), stuff=ch(["stripes", "stripes", "checks", "checks", "domes", "steps", "goo", "goo", "bands"]), look=ch(["smooth", "smooth", "dither"]),
             float=ch(["ring", "star", "flower", "blob", "blob", "ball", "plus", "heart", "mixed", "mixed"]), skin=ch(["gloss", "gloss", "clay", "chrome", "bubble"]), seed=rng.getrandbits(30))
    if picks.get("back"):                                                     # ground, its other colour, sky, clouds
        C = picks.spread(picks.get("back"), 4)
        s = d["set"]
        d["set"] = [picks.name(picks.get("back")), picks.one("page") or C[2], mix(picks.one("page") or C[2], "#FFFFFF", 0.62), mix(C[3], "#FFFFFF", 0.7), mix(C[3], C[2], 0.5),
                    mix(C[0], "#FFFFFF", 0.22), mix(C[0], "#000000", 0.18), mix(C[0], "#000000", 0.72), C[1], s[9]]
    elif picks.one("page"):
        d["set"][1:3] = picks.one("page"), mix(picks.one("page"), "#FFFFFF", 0.62)
    side = ch([-1, 1])
    w = d["wide"]
    # the swells: where, how far off, how broad, how high on the picture their tops come
    z = v(4.2, 6.0)
    S = [(side * v(0.10, 0.34) * w * z, z, v(0.42, 0.62) * w * z, v(1.3, 2.1), v(0.02, 0.15))]
    z = v(8.5, 12.0)
    S.append((-side * v(0.18, 0.42) * w * z, z, v(0.25, 0.42) * w * z, v(2.0, 3.0), v(-0.02, 0.09)))
    if rng.random() < 0.6:
        z = v(15, 20)
        S.append((side * v(-0.3, 0.45) * w * z, z, v(0.12, 0.2) * w * z, v(2, 3), v(0.0, 0.07)))
    d["swell"] = S
    d["low"] = v(-0.09, -0.04)                                                # where the plain ends
    d["roll"] = [(v(0.5, 1.1), v(-0.4, 0.4), v(0, TAU), v(0.035, 0.07)) for _ in range(3)]
    d["shade"] = [(v(0.20, 0.55) / w * 1.78, v(0.35, 0.9), v(0, TAU), ch([-1, 1])) for _ in range(4)]
    d["turn"] = v(-0.6, 0.6)
    d["size"] = v(0.8, 1.25)
    if d["skin"] == "chrome" and d["float"] == "blob":
        d["float"] = "ball"
    if d["skin"] == "bubble":
        d["float"] = ch(["ball", "ball", "ring", d["float"]])
    # what floats up there: small things low, large ones high up
    top, L = d["high"] / 2, []
    many = ch([5, 7, 9, 12])
    size = {5: 1.45, 7: 1.2, 9: 1.0, 12: 0.85}[many]
    kinds = {"mixed": ["ring", "star", "flower", "blob", "ball", "plus", "moon", "heart"]}.get(d["float"], [d["float"]])
    for i in range(900):
        y = v(0.12, top + 0.02)
        z = (0.030 + 0.100 * (y / top) ** 1.2) * v(0.75, 1.3) * size
        x = v(-w / 2 - 0.02, w / 2 + 0.02)
        if all(math.hypot(x - q[0], y - q[1]) > (z + q[2]) * 1.22 + 0.015 for q in L):
            L.append((x, y, z, kinds[len(L) % len(kinds)], v(0, TAU), v(0.012, 0.030) * (0.5 + y / top), ch([-1, 1]), [(v(-0.42, 0.42), v(-0.42, 0.42), v(0.34, 0.58), v(0, TAU)) for _ in range(5)]))
        if len(L) >= many:
            break
    d["things"] = L
    d["balls"] = [(v(-0.46, 0.46) * w, v(-top * 0.55, top * 0.5), v(0.010, 0.026), v(0, TAU), v(0, TAU)) for _ in range(ch([5, 7, 9]))] if rng.random() < 0.55 else []
    keep = []
    for q in d["balls"]:
        if all(math.hypot(q[0] - o[0], q[1] - o[1]) > 0.14 for o in keep):
            keep.append(q)
    d["balls"] = keep
    d["sun"] = -side
    return d


def _ground(d, x, z, T):
    """How high the ground is at (x, z)."""
    k = anim.per_loop(9)
    h = np.zeros(np.broadcast(x, z).shape, np.float32)
    for x0, z0, sx, sz, top in d["swell"]:
        h += (1 + z0 * top + 0.02) * np.exp(-((x - x0) / sx) ** 2 - ((z - z0) / sz) ** 2)
    for a, b, p, c in d["roll"]:
        h += c * np.sin(a * x + (a + b) * z * 0.9 + p + TAU * k * T) * np.minimum(1, z / 3)
    return h


def _shine(d, x, z, T):
    """The light the clouds let through, 0..1."""
    k = anim.per_loop(11)
    f = 0
    for a, b, p, s in d["shade"]:
        f = f + np.sin(a * x + b * z + p + s * TAU * k * T + 0.7 * np.sin(b * x * 0.6 - a * z + p * 2))
    q = np.clip(0.5 + 0.42 * f, 0, 1)
    return q * q * (3 - 2 * q)


def _soft(v, w):
    """A wave of stripes -1..1 with even edges w wide (they turn grey where they get too fine)."""
    s = np.abs((v % 2.0) - 1.0) - 0.5
    return np.clip(s / np.maximum(w, 1e-4), -1, 1) * np.clip(1.6 - w * 2.2, 0, 1)


def _land(d, U, V, T, tint):
    """The ground: (which places are ground, their colours)."""
    h, w = V.shape[0], U.shape[1]
    Z = np.geomspace(0.55, 26, 520).astype(np.float32)
    k = 2 if w > 700 else 1                                                   # the outline is smooth: every other column will do
    u = np.append(U[0, ::k], U[0, -1]) if k > 1 else U[0]
    P = (_ground(d, u[None] * Z[:, None], Z[:, None], T) - 1.0) / Z[:, None]
    P = np.maximum(P, -1.0 / Z[:, None])
    P = np.maximum.accumulate(P, 0)
    P = np.minimum(P, np.maximum(P[-1:], d["low"]))
    e = np.arange(len(Z)) * 1e-7
    top = P[-1]
    v = V[::-1, 0]                                                            # rising
    q = np.stack([np.interp(v, P[:, i] + e, np.log(Z)) for i in range(len(u))], 1)[::-1]
    if k > 1:
        at = np.minimum(np.arange(w) / k, len(u) - 1)
        i = np.minimum(at.astype(int), len(u) - 2)
        f = (at - i).astype(np.float32)
        near = np.abs(q[:, i + 1] - q[:, i]) < 0.25                           # (not across the edge of a hill)
        q = np.where(near, q[:, i] * (1 - f) + q[:, i + 1] * f, np.where(f < 0.5, q[:, i], q[:, i + 1]))
        top = top[i] * (1 - f) + top[i + 1] * f
    z = np.exp(q).astype(np.float32)
    x = U * z
    cover = np.clip((top[None] - V) * h / d["high"] + 0.5, 0, 1)
    px = d["high"] / h * z                                                    # the size of a pixel there
    s = 0.02 + 0.004 * z
    hx = (_ground(d, x + s, z, T) - _ground(d, x - s, z, T)) / (2 * s)
    hz = (_ground(d, x, z + s, T) - _ground(d, x, z - s, T)) / (2 * s)
    steep = np.sqrt(1 + hz * hz) * px * 0.45 * np.clip(1 / np.maximum(np.abs(V - 0.0) + 0.06 + np.maximum(-hz, 0), 0.05), 1, 14)     # and how far one reaches into the depth
    go = T * 2 * max(1, round(anim.per_loop(2.5)))                            # whole rounds of the pattern: it comes towards us
    c, sn = math.cos(d["turn"]), math.sin(d["turn"])
    a, b = x * c + z * sn, z * c - x * sn
    g, stuff = d["size"], d["stuff"]
    bright, mid, dark, other = (tint[k] for k in (5, 6, 7, 8))
    ln = np.sqrt(hx * hx + hz * hz + 1)
    nx, ny, nz = -hx / ln, 1 / ln, -hz / ln
    bump = 0.0
    mark = np.zeros_like(z)
    if stuff == "stripes":
        mark = _soft(a * 2.6 * g + 0.55 * np.sin(b * 0.8 + d["seed"] % 7), (px * abs(c) + steep * abs(sn)) * 2.6 * g * 0.9)
    elif stuff == "checks":
        r = 1.7 * g
        mark = _soft(a * r, (px * abs(c) + steep * abs(sn)) * r) * _soft(b * r + go / 2 * 2, (steep * abs(c) + px * abs(sn)) * r)
    elif stuff == "goo":                                                      # one colour stirred into the other
        k = TAU * anim.per_loop(8) * T
        A, B = a * 0.75 * g, b * 0.62 * g
        f = 0
        for i, (_a, _b, p, s_) in enumerate(d["shade"]):
            A, B = A + 0.62 * np.sin(1.25 * B + p + s_ * k), B + 0.62 * np.sin(1.35 * A - 1.7 * p + 0.8)
        lev = 1.25 * A + 0.5 * np.sin(B)
        mark = _soft(lev, np.minimum(np.abs(np.gradient(lev, axis=0)) + np.abs(np.gradient(lev, axis=1)), 1.5))
    elif stuff in ("steps", "bands"):
        lev = _ground(d, x, z, T) * (9 if stuff == "steps" else 5.5) + 0.35 * z
        fine = np.abs(np.gradient(lev, axis=0)) + np.abs(np.gradient(lev, axis=1))
        if stuff == "bands":
            mark = _soft(lev + go, np.minimum(fine, 1.5))
        else:
            f = (lev + go / 2) % 1.0
            fade = np.clip(1.4 - fine * 2.5, 0, 1)
            bump = (np.clip((f - 0.78) / 0.22, 0, 1) * -0.55 + np.clip((0.20 - f) / 0.20, 0, 1) * 0.40) * fade
    elif stuff == "domes":
        r = 2.3 * g
        A, B = a * r, b * r + go / 2
        row = np.floor(B)
        i, j = (A + 0.5 * (row % 2)) % 1.0 - 0.5, B % 1.0 - 0.5
        q = np.hypot(i, j) / 0.47
        fade = np.clip(1.5 - steep * r * 2.2, 0, 1)
        on = np.clip((1 - q) * 0.47 / np.maximum((px + steep) * r * 0.7, 1e-4), 0, 1) * fade
        nx, ny, nz = nx + on * i * 1.7, ny * (1 - 0.35 * on * q), nz + on * j * 1.7
        ln = np.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = nx / ln, ny / ln, nz / ln
        bump = -0.42 * (1 - on) * fade
        mark = on * 2 - 1
    sx, sy, sz = 0.62 * d["sun"], 0.66, -0.42
    lit = np.clip(nx * sx + ny * sy + nz * sz, 0, 1)
    sun = _shine(d, x, z, T)
    L = lit * (0.40 + 0.72 * sun) + 0.05 + bump * (0.4 + 0.4 * sun)
    L = np.clip(L * 1.12 - 0.02, 0, 1)[..., None]
    col = np.where(L < 0.5, dark + (mid - dark) * L * 2, mid + (bright - mid) * (L * 2 - 1))
    if stuff in ("stripes", "checks", "bands", "goo"):
        if other.min() > 0.7:                                                 # white is blue in the shade, yellow is orange: never grey
            low = tint[4] * 0.86
        elif other[0] > 0.7 and other[2] < 0.5:
            low = other * np.array([0.93, 0.52, 0.2], np.float32)
        else:
            low = other * 0.52
        f = np.clip(L * 1.35, 0, 1)
        two = low + (other - low) * f * f * (3 - 2 * f)
        k_ = np.clip(mark * 0.5 + 0.5, 0, 1)[..., None]
        col = col * (1 - k_) + np.clip(two, 0, 1) * k_
    if stuff in ("goo", "domes"):                                             # what mirrors the sky, and the glint of the sun
        ex, ey, ez = x, 1.0 - _ground(d, x, z, T), z
        ln = np.sqrt(ex * ex + ey * ey + ez * ez)
        ex, ey, ez = -ex / ln, ey / ln, -ez / ln
        dot = np.clip(nx * ex + ny * ey + nz * ez, 0, 1)
        fres = (0.05 + 0.60 * (1 - dot) ** 3)[..., None] * 0.45
        col = col * (1 - fres) + tint[2] * fres
        hx_, hy_, hz_ = ex + sx, ey + sy, ez + sz
        ln = np.sqrt(hx_ * hx_ + hy_ * hy_ + hz_ * hz_)
        spec = np.clip((nx * hx_ + ny * hy_ + nz * hz_) / ln, 0, 1)
        spec = (np.clip((spec - 0.955) / 0.03, 0, 1) * 0.55 if stuff == "domes" else np.clip((spec - 0.968) / 0.012, 0, 1) * 0.92)[..., None] * (0.3 + 0.7 * sun[..., None])
        col = col + (1 - col) * spec
    far = np.clip((np.log(z) - 1.9) / 1.6, 0, 1)[..., None] * 0.55            # far off it turns to the blue of the air
    return cover, col * (1 - far) + (tint[2] * 0.75 + tint[1] * 0.25) * far


def _form(kind, x, y, lobes, T):
    """How deep inside the form (x, y) lies, its size being 1 (below 0: outside), and how deep it can get."""
    r = np.hypot(x, y)
    if kind == "ring":
        return 0.30 - np.abs(r - 0.68), 0.30
    if kind == "star":                                                        # five points, all rounded
        a = np.abs((np.arctan2(x, y) + math.pi / 5) % (TAU / 5) - math.pi / 5)
        px, py = r * np.sin(a), r * np.cos(a)
        ax, ay, bx, by = 0.0, 0.86, 0.45 * math.sin(math.pi / 5), 0.45 * math.cos(math.pi / 5)
        ex, ey = bx - ax, by - ay
        t = np.clip(((px - ax) * ex + (py - ay) * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.hypot(px - ax - t * ex, py - ay - t * ey)
        return np.where((px - ax) * ey - (py - ay) * ex > 0, d, -d) + 0.12, 0.42
    if kind == "flower":
        a = np.abs((np.arctan2(y, x)) % (TAU / 6) - math.pi / 6)
        px, py = r * np.cos(a), r * np.sin(a)
        p = 0.33 - np.hypot(px - 0.60, py)
        c = 0.42 - r
        k = np.clip(0.5 + 0.5 * (p - c) / 0.10, 0, 1)
        return c * (1 - k) + p * k + 0.10 * k * (1 - k), 0.33
    if kind == "plus":
        a, b = np.abs(x), np.abs(y)
        a, b = np.maximum(a, b), np.minimum(a, b)
        return 0.30 - np.hypot(np.maximum(a - 0.62, 0), b), 0.30
    if kind == "moon":
        return np.minimum(0.92 - r, np.hypot(x - 0.46, y - 0.10) - 0.68), 0.34
    if kind == "heart":
        x, y = np.sqrt(x * x + 0.0012) / 1.52, (y + 0.86) / 1.52
        up = np.hypot(x - 0.25, y - 0.75) - math.sqrt(2) / 4
        q = 0.5 * np.maximum(x + y, 0)
        low = np.sqrt(np.minimum(x * x + (y - 1) ** 2, (x - q) ** 2 + (y - q) ** 2)) * np.sign(x - y)
        return -np.where(x + y > 1, up, low) * 1.52 + 0.03, 0.50
    if kind == "blob":
        F = 0
        for i, (a, b, s, p) in enumerate(lobes):
            k = TAU * anim.per_loop(5) * T
            F = F + s * s * 0.62 / ((x - a - 0.10 * math.sin(k + p)) ** 2 + (y - b - 0.10 * math.cos(k * (1 if i % 2 else -1) + p)) ** 2 + 0.012)
        return (1 - 1 / np.sqrt(np.maximum(F, 1e-3))) * 0.62, 0.40
    return 0.95 - r, 0.95


def _thing(d, q, U, V, T, tint, page):
    """One of the things that float: blown up like a balloon, white, of chrome or as a bubble."""
    x0, y0, r, kind, p, move, way, lobes = q
    H, W = V.shape[0], U.shape[1]
    s = W / d["wide"]
    x0 += move * math.sin(TAU * anim.per_loop(9) * T + p)
    y0 += move * 1.1 * math.sin(TAU * anim.per_loop(6) * T + 2 * p)
    a, b = max(0, int((x0 - 1.15 * r + d["wide"] / 2) * s)), min(W, int((x0 + 1.15 * r + d["wide"] / 2) * s) + 2)
    c, e = max(0, int((d["high"] / 2 - y0 - 1.15 * r) * s)), min(H, int((d["high"] / 2 - y0 + 1.15 * r) * s) + 2)
    if b - a < 3 or e - c < 3:
        return
    X, Y = (U[:, a:b] - x0) / r, (V[c:e] - y0) / r
    swing = 0.55 * math.sin(TAU * anim.per_loop(8) * T + p)                    # it turns a little, and to and fro
    lean = swing * 0.7 if kind in ("heart", "moon") else 0.4 * way + swing
    ct, st = math.cos(lean), math.sin(lean)
    slim = 0.80 + 0.20 * math.cos(TAU * anim.per_loop(7) * T + 2 * p) if kind not in ("ball", "blob") else 1.0
    x, y = (X * ct + Y * st) / slim, Y * ct - X * st
    D, deep = _form(kind, x, y, lobes, T)
    D = np.broadcast_to(D, (e - c, b - a)).astype(np.float32)
    f = np.clip(D / deep, 0, 1)
    h = np.sqrt(np.clip(1 - (1 - f) ** 2, 0, 1)) * deep * (1.0 if kind == "ball" else 0.95)
    gy, gx = np.gradient(h, 1 / (s * r))
    ln = np.sqrt(gx * gx + gy * gy + 1)
    nx, ny, nz = -gx / ln, gy / ln, 1 / ln
    if kind == "ball":
        nx, ny, nz = X * 1.05, Y * 1.05, np.sqrt(np.clip(1 - 1.1 * (X * X + Y * Y), 0, 1))
    cover = np.clip(D * r * s * min(1.0, slim + 0.1) + 0.5, 0, 1)[..., None]
    sun = d["sun"]
    L = np.clip(0.42 * sun * nx + 0.62 * ny + 0.46 * nz + 0.10, 0, 1)
    L = (L * L * (3 - 2 * L))[..., None]
    glint = np.clip((0.40 * sun * nx + 0.62 * ny + 0.675 * nz - 0.955) / 0.02, 0, 1)[..., None]
    shade, white, skin = tint[4], tint[3], d["skin"]
    at = page[c:e, a:b]
    if skin == "chrome":                                                      # the scene seen in it: ground below, sky above, a bright line between
        k = ny + 0.10 * nx * sun
        up, low = np.clip(k * 1.5, 0, 1)[..., None], np.clip(-k * 1.5, 0, 1)[..., None]
        col = np.where(k[..., None] > 0, white + (tint[1] - white) * up ** 0.7, tint[6] + (tint[5] - tint[6]) * low)
        col = col + (white - col) * np.clip((up - 0.86) / 0.14, 0, 1) * 0.8
        k = np.clip(1 - np.abs(k[..., None]) / 0.05, 0, 1)
        col = col * (1 - 0.35 * k * (k > 0)) + glint * (1 - col) * 0.95
    elif skin == "bubble":
        rim = (1 - np.clip(nz, 0, 1))[..., None] ** 1.6
        col = at * (1 - 0.78 * rim) + (white * 0.75 + tint[2] * 0.25) * 0.78 * rim
        sheen = np.stack([0.5 + 0.5 * np.sin(5 * nx + 4 * ny + q_) for q_ in (0.0, 2.1, 4.2)], -1).astype(np.float32)
        col = col + (sheen - col) * rim * 0.28
        col = col + (1 - col) * glint
    else:
        low = shade * (0.80 if skin == "gloss" else 0.92)
        col = low + (white - low) * np.clip(L * 1.10, 0, 1)
        col = col + (tint[5] - col) * np.clip(-ny - 0.35, 0, 1)[..., None] * 0.45        # the green from below
        if skin == "gloss":
            col = col + (1 - col) * glint
    at += (col - at) * cover


def _picture(d, w, h):
    """The scene of this moment, h x w x 3, 0..1."""
    T = anim.t() or 0.0
    tint = [None] + [_rgb(c) for c in d["set"][1:]]
    U = ((np.arange(w, dtype=np.float32) + 0.5) / w - 0.5)[None] * d["wide"]
    V = (0.5 - (np.arange(h, dtype=np.float32) + 0.5) / h)[:, None] * d["high"]
    top = d["high"] / 2
    up = np.clip((V + 0.02) / (top + 0.02), 0, 1) + 0.24 * U / d["wide"] * -d["sun"]
    up = np.clip(up, 0, 1)[..., None]
    up = up * up * (3 - 2 * up)
    page = (tint[2] * (1 - up) + tint[1] * up).astype(np.float32)
    page = np.array(np.broadcast_to(page, (h, w, 3)))
    for q in sorted(d["things"], key=lambda q: q[2]):
        _thing(d, q, U, V, T, tint, page)
    cover, land = _land(d, U, V, T, tint)
    page += (land - page) * cover[..., None]
    for x, y, r, p, g in d["balls"]:                                          # small balls that hover in front
        x, y = x + 0.012 * math.sin(TAU * anim.per_loop(8) * T + p), y + 0.030 * math.sin(TAU * anim.per_loop(5) * T + g)
        s = w / d["wide"]
        a, b, c, e = int((x - 1.1 * r + d["wide"] / 2) * s), int((x + 1.1 * r + d["wide"] / 2) * s) + 2, int((top - y - 1.1 * r) * s), int((top - y + 1.1 * r) * s) + 2
        a, c = max(0, a), max(0, c)
        if b - a < 2 or e - c < 2 or a >= w or c >= h:
            continue
        gx, gy = (U[:, a:b] - x) / r, (V[c:e] - y) / r
        D = np.hypot(gx, gy)
        nz = np.sqrt(np.clip(1 - D * D, 0, 1))
        L = np.clip(0.45 * d["sun"] * gx + 0.60 * gy + 0.50 * nz + 0.25, 0, 1)[..., None]
        low = tint[4] * 0.86 if tint[9].min() > 0.7 else tint[9] * np.array([0.90, 0.50, 0.2], np.float32)
        col = low + (tint[9] - low) * L
        col = np.clip(col + np.clip((0.5 * d["sun"] * gx + 0.6 * gy + 0.6 * nz - 0.93) / 0.04, 0, 1)[..., None] * 0.8, 0, 1)
        at = page[c:e, a:b]
        at += (col - at) * np.clip((1 - D) * r * s + 0.5, 0, 1)[..., None]
    return np.clip(page, 0, 1)


def dream_hills(rng, W, H, pal=None):
    state = (rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        _KEPT.clear()
        _KEPT.update(d=_make(rng, W, H), after=rng.getstate(), key=state)
    d = _KEPT["d"]
    rng.setstate(_KEPT["after"])
    s, m, t = d["set"], min(W, H), anim.t()
    doc = Doc(W, H, s[2])
    live = t is not None or anim.QUICK.get()
    if d["look"] == "dither":
        from .geoart99 import _set
        px = m / 270
        cols, rows = math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6)
        cl = list(dict.fromkeys([s[7], s[6], s[5], s[1], mix(s[1], s[2], 0.5), s[2], s[3], s[4], s[8], s[9], mix(s[6], s[7], 0.5), mix(s[8], "#000000", 0.5), "#EE8A00"]))
        I = _set((_picture(d, cols, rows) * 255).astype(np.uint8), cl)
        if live:
            clay.show(doc, I, cl, px)
        else:
            _pixels(doc, "Pixels", I + 1, px, [None] + cl, W, H)
    elif live:
        z = m * 1e-4 * (1 + (t or 0.0))
        doc.add("Hills", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=s[2]))

        def paint(w, h):
            from PIL import Image
            k = min(1.0, 1080 / min(w, h))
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
        k = 900 / m
        doc.background = _shapes(doc, _picture(d, round(W * k), round(H * k)) * 255, W, H, 48)
    what, how = STUFF[d["stuff"]], "Dithered Pixel" if d["look"] == "dither" else "Smooth 3D"
    puffs = {"clay": "Soft White", "gloss": "Glossy White", "chrome": "Liquid Chrome", "bubble": "Soap Bubble"}[d["skin"]] + " " + {"ring": "Rings", "star": "Puffy Stars", "flower": "Puffy Flowers", "blob": "Blobs", "ball": "Balls", "plus": "Plus Signs", "heart": "Puffy Hearts", "mixed": "Shapes"}[d["float"]]
    title = f"{what} Hill With Floating {puffs} In A Bright Sky, {s[0]} Colors, {how} Surreal Dreamy Landscape, Y2K Retro Wallpaper Background"
    inf = _out("dream_hills", f"{what} Dream Hill", title, ["Surreal Rolling Hills", "Dreamcore Landscape", "Y2K Hill And Sky"], f"A wide {what.lower()} hill with sun and shade wandering over it, and things afloat in a deep blue sky.",
               ["hill", "floating", "sky", "landscape", "dreamcore", "surreal", "y2k", "retro", "wallpaper", "green", "blue", "nostalgia", "dither" if d["look"] == "dither" else "3d", "liminal", what.split()[0].lower()], [s[5], s[1], s[3]], s[2])
    inf["own_page"] = True
    return doc, inf


STYLES = {"dream_hills": "Dream hills under a blue sky"}
GENERATORS = {"dream_hills": dream_hills}
