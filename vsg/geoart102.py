"""A group of soft clay blobs afloat in space, with the camera going round them: every blob has its own place, hovers and changes shape
there, and swells and shrinks as it passes in front and behind. One ordered dither, or one set of printing inks, for the whole page."""
import math
import random

import numpy as np

from . import anim, clay, params, picks, press
from .core import Doc, luminance, mix
from .geoart61 import INKS, SHEEN, SOFT, _balls, _blend, _march, _nets, _out, _pixels

TAU = math.tau
TRIP = [("Acid Rave", "#0E0818", ["#C8FF2E", "#FF2E9A", "#22D8FF", "#FF8A1E", "#9A4CFF"], ["#FF2E88", "#FF8A00", "#FFE600", "#2BE36A", "#16C7FF", "#7A3CFF"]),
        ("Night Swirl", "#14102E", ["#FF4F8A", "#5AE0C8", "#FFD23A", "#8A6AFF", "#FF7A3A"], ["#14102E", "#3A1E7A", "#7A2EA8", "#1E3A9A"]),
        ("Bubblegum", "#FFD0E8", ["#FF4FA0", "#7A5CFF", "#22C8E8", "#FFB02E", "#38C86A"], ["#FF9AD0", "#B8A0FF", "#8AE8FF", "#FFF0A0"]),
        ("Tomato Swirl", "#F0483A", ["#FFE0B0", "#2E3A8A", "#FFB01E", "#5AD0C0", "#FF9AC0"], ["#F0483A", "#FF8A4A", "#C02A4A", "#FFC06A"]),
        ("Ink Swirl", "#0C0A14", ["#FF3E7A", "#FFC21E", "#1EC8F0", "#F4F0FF", "#7A4CFF"], ["#0C0A14", "#4A4560", "#F4F0E6", "#8A84A0"])]
MIXES = [(1, 0.12, 0), (0.1, 1, 0.1), (0, 0.2, 1), (0, 0.9, 1), (1, 0, 0.95), (0.9, 0.85, 0), (0, 0.5, 1), (0.6, 0, 0.9), (0.1, 0.75, 0.3)]
GROUPS = {"auto": "Random", "heap": "A loose heap", "planet": "Round a giant blob", "ring": "A ring", "helix": "Upright spiral (tornado)"}
_KEPT = {}


def _places(rng, how, wide):
    """Where they are in space: [(x, y, z, half size)], the middle of it all at 0. wide: how far out they may go along the ground."""
    v, S = rng.uniform, []

    def free(q, gap=0.92):
        return all(math.dist(q[:3], p[:3]) > (q[3] + p[3]) * gap for p in S)
    if how in ("planet", "ring"):
        n, R = rng.choice([7, 8, 9]), wide * 0.86
        if how == "planet":
            S.append((0.0, 0.0, 0.0, 0.40))
        a0, lean = v(0, TAU), v(0.10, 0.24)
        for i in range(n):
            a = a0 + TAU * (i + v(-0.16, 0.16)) / n
            S.append((R * math.cos(a), lean * math.sin(a + 1.0) + v(-0.05, 0.05), R * math.sin(a), min(0.24, R * math.sin(math.pi / n) * v(0.72, 1.0))))
    elif how == "helix":
        n = rng.choice([12, 14])
        for i in range(n):
            u = (i // 2 + 0.5) / (n / 2)
            a = TAU * 0.85 * u + math.pi * (i % 2)
            S.append((0.52 * math.cos(a), (u - 0.5) * 1.05, 0.52 * math.sin(a), v(0.15, 0.20)))
    else:                                                                     # a loose heap, the big ones first
        for i in range(2500):
            f = (i / 2500) ** 0.6
            r = (0.36 * (1 - f) + 0.12 * f) * v(0.85, 1.05)
            a, d = v(0, TAU), wide * 0.98 * math.sqrt(v(0, 1))
            q = (d * math.cos(a), v(-0.42, 0.42), d * math.sin(a), r)
            if free(q, 0.98):
                S.append(q)
                if len(S) >= 15:
                    break
    return S


def _make(rng, W, H, lay=None):
    """lay(rng, W, H): another way to place and move them (geoart109): how it is called, their places, how wide, and what tells where they go."""
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    look = ch(["clay", "clay", "clay", "trip", "trip", "trip", "sheen", "cmyk", "cmyk"])
    how = ch(["heap", "heap", "planet", "planet", "ring", "helix"])
    how = params.get().blob_group if params.get().blob_group in GROUPS and params.get().blob_group != "auto" else how
    if not lay:
        params.note(blob_group=how)
    lit_up = clay.glows(rng)
    look = "glow" if lit_up else look
    want = params.get().background
    if want in ("dark", "white", "light") and look == "trip":
        look = "clay"
    if look == "cmyk" and (picks.get("back") or picks.one("page")):
        look = "clay"
    run = None
    if look == "trip":
        nm, bg, C, run = ch(TRIP)
    elif look == "cmyk":
        nm, bg, C = "CMYK", ch(["#FFFFFF", "#F6F2E9", "#FBF6EA"]) if want != "white" else "#FFFFFF", INKS[:3]
    else:
        of = SHEEN if look == "sheen" else SOFT
        if want == "dark":
            of = [q for q in of if luminance(q[1]) < 0.1]
        elif want in ("white", "light"):
            of = [q for q in of if luminance(q[1]) > 0.3]
        nm, bg, C = ch(of)
        bg = "#FFFFFF" if want == "white" else bg
    nm, bg, C = picks.dress((nm, bg, C)) if not lit_up else (lit_up[0], lit_up[1][0], lit_up[2])
    run = picks.spread(picks.get("back"), len(run)) if run and picks.get("back") else run
    net = "pixel" if look != "cmyk" else ch(["pixel", "dot"])
    fine = ch([200, 225, 250]) if net == "pixel" else 330
    px = m / fine
    cols, rows = math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6)
    wide = min(1.12, 0.62 * W / m)
    lead = None
    if lay:
        how, S, wide, lead = lay(rng, W, H)
    else:
        S = _places(rng, how, wide)
    B = []
    last = None
    for i, _q in enumerate(S):
        while True:
            b, k, kind = _balls(rng)
            if kind in ("lump", "pebble", "arms") if how == "planet" and i == 0 else True:
                break
        P, r = np.array([q[:3] for q in b], float), np.array([q[3] for q in b], float)
        a, z = v(0, TAU), v(-0.8, 0.8)
        for u, p, q in ((z, 1, 2), (a, 0, 1)):
            c, s = math.cos(u), math.sin(u)
            P[:, p], P[:, q] = P[:, p] * c - P[:, q] * s, P[:, p] * s + P[:, q] * c
        last = ch([j for j in range(len(C) if look != "cmyk" else len(MIXES)) if j != last])
        B.append((P - ((P - r[:, None]).min(0) + (P + r[:, None]).max(0)) / 2, r, k * 1.25, last, ch([-1, 0, 0, 1]), v(0, TAU), rng.randrange(10 ** 9)))
    dust = []                                                                 # droplets all about: they show best that the camera moves
    for _ in range(ch([0, 26, 34, 44])):
        a, d = v(0, TAU), v(0.35, 1.25) * wide
        q = (d * math.cos(a), v(-0.62, 0.62), d * math.sin(a), v(0.018, 0.045))
        if all(math.dist(q[:3], p[:3]) > (q[3] + p[3]) * 1.1 for p in S):
            dust.append((q, rng.randrange(len(C) if look != "cmyk" else len(MIXES)), v(0, TAU)))
    field = None
    if run:
        from .geoart99 import _field
        field = _field(rng, W, H)
    q = math.sqrt(0.5 ** 2 + 0.62 ** 2 + 0.75 ** 2)
    s = ch([-1, 1])
    return dict(look=look, how=how, nm=nm, bg=bg, C=C, run=run, net=net, px=px, cols=cols, rows=rows, S=S, B=B, dust=dust, field=field, L=(-0.5 * s / q, -0.62 / q, -0.75 / q),
                a0=v(0, TAU), way=ch([-1, 1]), high=v(0.16, 0.34), seed=rng.randrange(10 ** 9), cell=max(5.0, fine / 60), glow=ch([True, True, False]), wide=wide, lead=lead, dark=lit_up and lit_up[1])


def _hex(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def _between(C, v):
    """The colour at v (0 .. len(C) - 1) of a run of colours, without steps."""
    L = np.array([_hex(c) for c in C])
    v = np.clip(v, 0, len(C) - 1)
    i = np.minimum(v.astype(int), len(C) - 2)
    return L[i] + (L[i + 1] - L[i]) * (v - i)[..., None].astype(np.float32)


def _larger(c, X, Y, size):
    """A blob as it was drawn, twice as large, at (X, Y)."""
    from PIL import Image
    _x, _y, g, was, hit, lit, gl = c
    k = max(2, round(size / max(was, 1e-6)))
    up = lambda A: np.asarray(Image.fromarray(A.astype(np.float32), "F").resize((g * k, g * k), Image.BICUBIC))
    on, on1 = up(hit), np.maximum(up(hit), 0.05)
    soft = np.where(on > 0.5, 1.0, 0.0)
    return X, Y, g * k, size, soft > 0, np.clip(up(lit * hit) / on1, 0, 1) * soft, np.clip(up(gl * hit) / on1, 0, 1) * soft


def _show(d, W, H, plain=False):
    """The pixels of this moment: (numbers, colours, whose each of them is). plain: without any dots, (picture, whose) - for effects on single blobs."""
    t, rows, cols, L = anim.t(), d["rows"], d["cols"], d["L"]
    T, inks = t or 0.0, d["look"] == "cmyk"
    m = min(rows, cols)
    yaw = d["a0"] + d["way"] * TAU * anim.per_loop(9.0) * T                    # once round, and on: it never turns back
    pitch = d["high"] + 0.10 * math.sin(TAU * anim.per_loop(9.0) * T + d["a0"])
    lead = d["lead"]
    if lead:
        yaw, pitch = lead.view(T)
    far = 1.5 + 1.3 * d["wide"]                                               # how far off the camera is
    zoom = 0.80 * m * far

    def turn(P):
        c, s = math.cos(yaw), math.sin(yaw)
        x, y, z = P[..., 0] * c - P[..., 2] * s, P[..., 1], P[..., 0] * s + P[..., 2] * c
        c, s = math.cos(pitch), math.sin(pitch)
        return np.stack([x, y * c + z * s, -y * s + z * c], -1)               # seen from a little above: the far ones stand higher
    # ---- everything there is, with its place as the camera sees it
    now = []
    for i, ((x, y, z, r), b) in enumerate(zip(d["S"], d["B"])):
        P, q, k, col, spin, ph, own = b
        n = anim.per_loop(4.2)
        at = np.array([x + 0.022 * math.sin(TAU * n * T + ph * 2), y + 0.045 * math.sin(TAU * n * T + ph), z])      # it hovers
        if t is not None:
            P, q = clay.squeeze(P, q)
        a = ph + spin * TAU * T * anim.per_loop(14)
        c, s = math.cos(a), math.sin(a)
        P = np.stack([P[:, 0] * c - P[:, 2] * s, P[:, 1], P[:, 0] * s + P[:, 2] * c], -1)
        if lead:                                                              # it goes its own way, and tumbles as it goes
            at, P = lead.at(i, T), lead.roll(i, T, P)
        now.append((turn(at), r, turn(P), q, k, col, own))
    for (x, y, z, r), col, ph in d["dust"]:
        now.append((turn(lead.drop((x, y, z), T) if lead else np.array([x, y + 0.03 * math.sin(TAU * anim.per_loop(5.0) * T + ph), z])), r, None, None, None, col, 0))
    now = sorted((q for q in now if q[0][2] > -far + 0.25), key=lambda q: -q[0][2])
    if inks:
        PG = clay.Tones(rows, cols, 5)
    else:
        PG = clay.Tones(rows, cols, 1)
    was = d.get("cast") if plain else None                                    # drawn already for this moment, half as fine: made larger instead of drawn again
    was = was[1] if was and was[0] == t and len(was[1]) == len(now) else None
    whose = np.zeros((rows, cols), np.int64)                                  # 0 the page, -1 a droplet, else the own number of the blob
    cast = []
    for no, (at, r, P, q, k, col, own) in enumerate(now):                                      # (what they look like, before one of them is laid down)
        f = zoom / (far + at[2])
        size = r * f
        X, Y = cols / 2 + at[0] * f, rows / 2 + at[1] * f
        if X + size * 1.4 < 0 or X - size * 1.4 > cols or Y + size * 1.4 < 0 or Y - size * 1.4 > rows:
            cast.append(None)
            continue
        if was and was[no] and P is not None:
            cast.append(_larger(was[no], X, Y, size))
            continue
        if P is None:
            g = max(5, math.ceil(2 * size) + 2)
            u = (np.arange(g) + 0.5 - g / 2) / max(size, 1.2)
            x, y = np.meshgrid(u, u)
            dd = x * x + y * y
            hit = dd < 1
            z = np.sqrt(np.clip(1 - dd, 0, 1))
            lit = np.clip((x * L[0] + y * L[1] - z * L[2]) * 0.62 + 0.22, 0, 0.95)
            gl = np.zeros_like(lit)
            if d["look"] == "glow":
                lit = 0.20 + 0.62 * z ** 1.25
        else:
            s = 0.93 / max(np.hypot(np.hypot(P[:, 0], P[:, 1]), P[:, 2]) + q)
            g = max(12, round(2.7 * size))
            hit, pics = _march(random.Random(own), P * s, q * s, k * s, L, g, g, g / 2.7)
            lit, gl, lean = pics[:3]
            if d["look"] == "sheen":
                lit = np.clip(0.1 + 0.62 * lean * (0.35 + 0.65 * np.clip(lit * 1.5, 0, 1)) + 0.26 * lit, 0, 0.9)
            elif d["look"] == "glow":                                         # it shines by itself: brightest where it faces us
                lit = np.clip(0.12 + 0.58 * np.clip(-pics[3][2], 0, 1) ** 1.25 + 0.24 * lit, 0, 0.95)
        cast.append((X, Y, g, size, hit, lit, gl))
    if not plain:
        d["cast"] = t, cast
    span = d["wide"] + 0.3
    for i, (it, c) in enumerate(zip(now, cast)):
        if c is None:
            continue
        at, r, P, _q, _k, col, own = it
        X, Y, g, size, hit, lit, gl = c
        X0, Y0 = X - g / 2, Y - g / 2
        lit = lit.copy()
        if P is not None:                                                     # the shadows of those that stand between it and the light
            for j in range(i + 1, len(now)):
                o, e = now[j], cast[j]
                if e is None or o[2] is None or d["look"] == "glow":
                    continue
                s = float(np.dot(o[0] - at, L))
                if s <= 0:
                    continue
                p = o[0] - s * np.array(L)
                f = zoom / (far + at[2])
                x, y, z = cols / 2 + p[0] * f - X0, rows / 2 + p[1] * f - Y0, o[1] * f
                if x + z < 0 or x - z > g or y + z < 0 or y - z > g:
                    continue
                yy, xx = np.mgrid[0:g, 0:g] + 0.5
                soft = z * (0.25 + 0.5 * min(1.0, s))
                lit *= 1 - 0.62 * np.clip((z * 0.92 - np.hypot(xx - x, yy - y)) / soft + 0.5, 0, 1) * max(0.0, 1 - 0.55 * s)
        away = min(1.0, max(0.0, (at[2] + span) / (2 * span)))                 # 0 the nearest, 1 the farthest
        lit = np.clip(lit * (1.10 - 0.38 * away), 0, 1)
        val = np.clip(lit + gl * (1 - lit) * (1 - 0.4 * away), 0, 1)
        if inks:
            dark, shine = np.clip((0.86 - lit) / 0.72, 0, 1), 1 - gl
            c3 = MIXES[col]
            I = np.stack([np.clip(c3[k] * (0.45 + 0.75 * dark) + 0.45 * np.clip(dark - 0.62, 0, 1), 0, 1) * shine for k in range(3)] + [np.clip(dark * 1.5 - 1.0, 0, 0.7)])
            I = I * (1 - 0.25 * away)
        else:
            I = val[None] * (0.86 if d["look"] not in ("sheen", "glow") else 1) + gl[None] * 0.1
        q = PG.at(np.concatenate([hit[None], np.clip(I, 0, 1) * hit]), X0, Y0)
        if q:
            on = q[1][0] > 0.5
            for k in range(len(I)):
                PG.D[k][q[0]] = np.where(on, q[1][1 + k] / np.maximum(q[1][0], 1e-3), PG.D[k][q[0]])
            PG.R[q[0]] = np.where(on, col + 1, PG.R[q[0]])
            whose[q[0]] = np.where(on, own or -1, whose[q[0]])
    yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    glow = np.clip(1.15 - np.hypot((xx - cols / 2) / cols * 1.5, (yy - rows / 2) / rows * 1.5) ** 1.5, 0, 1)
    if inks:
        net = _nets(rows, cols, [], d["net"], d["cell"])
        if d["glow"]:                                                         # a breath of ink towards the corners
            bare = PG.R == 0
            PG.D[0][bare], PG.D[1][bare] = (0.42 * (1 - glow))[bare], (0.10 * (1 - glow))[bare]
        if plain:
            a = np.ones((rows, cols, 3), np.float32) * _hex(d["bg"])
            for k in range(4):
                a *= 1 - np.clip(PG.D[k], 0, 1)[..., None] * (1 - _hex(INKS[k]) / 255)
            return a, whose
        return sum((PG.D[k] > net[k][:rows, :cols]).astype(int) << k for k in range(4)), [d["bg"]] + [_blend(d["bg"], INKS, k, "multiply") for k in range(1, 16)], whose
    th = clay.screen(rows, cols)
    if d["look"] == "glow":
        cl = list(d["dark"])
        v = clay.halo(rows, cols, [(c[0], c[1], c[3] * 0.8) for c in cast if c]) * (len(cl) - 1) * 0.92
        under = _between(cl, v) if plain else None
        I = np.clip(np.floor(v + th * 0.998), 0, len(cl) - 1).astype(int)
    elif d["field"]:
        from .geoart76 import _gone
        from .geoart98 import N, _paint
        from .geoart99 import _ring, _set

        class Bare:
            pass
        Bare.W, Bare.H, Bare.m, Bare.kind, Bare.kinds = cols * d["px"], rows * d["px"], min(W, H), "glass", ["glass"] * 64
        cl = list(dict.fromkeys(d["run"]))
        under = np.asarray(_paint(("orbit", d["seed"]), d["field"][0], _ring(d["run"]), d["run"][0], [], Bare, 0.0 if t is None else _gone(t, anim.seconds()) / N, cols, rows))
        I = None if plain else _set(under, cl).astype(int)
    else:
        bg = d["bg"]
        night = luminance(bg) < 0.1
        cl = [mix(bg, d["C"][-1], 0.0), mix(bg, "#5A3CFF" if night else "#FFFFFF", 0.22), mix(bg, "#7A5CFF" if night else "#FFFFFF", 0.42)] if night else [mix(bg, "#3A1E7A", 0.22), mix(bg, "#3A1E7A", 0.08), bg]
        under = _between(cl, glow * 2 if d["glow"] else np.full((rows, cols), 0.0 if night else 2.0)) if plain else None
        I = np.clip(np.floor(glow * 2 + th * 0.998), 0, 2).astype(int) if d["glow"] else np.full((rows, cols), 0 if night else 2)
    ramps = [d["C"]] * 9 if d["look"] in ("sheen", "glow") else [[mix(mix(c, "#2A0F5C", 0.62), "#000000", 0.12), mix(c, "#4A1470", 0.26), c, mix(c, "#FFFFFF", 0.42), mix(c, "#FFFFFF", 0.9)] for c in d["C"]]
    cl = list(cl)
    if plain:
        under = under.astype(np.float32)
    for k, ramp in enumerate(ramps):
        on = PG.R == k + 1
        if plain:
            under[on] = _between(ramp, PG.D[0][on] * (len(ramp) - 1))
        elif on.any():
            I[on] = (np.clip(np.floor(PG.D[0] * (len(ramp) - 1) + th * 0.998), 0, len(ramp) - 1).astype(int) + len(cl))[on]
            cl += ramp
    return (under, whose) if plain else (I, cl, whose)


def parts(doc, d, W, H, whose):
    """Tell the effects (blobfx) which blobs there are: whose each pixel is, and the same moment without dots, twice as fine."""
    k = 2
    big = dict(d, px=d["px"] / k, cols=math.ceil(W * k / d["px"] - 1e-6), rows=math.ceil(H * k / d["px"] - 1e-6))
    far = 1.5 + 1.3 * d["wide"]
    seen = lambda q: not d["lead"] or abs(q[0]) < 0.6 * W / min(W, H) * (far + q[2]) / far       # rows go on past the page
    doc.parts = {"blobs": [(b[6], q[3], seen(q)) for q, b in zip(d["S"], d["B"])], "whose": (whose, d["px"]), "soft": lambda: (*_show(big, W, H, True), big["px"]), "seed": d["seed"]}


def blob_orbit(rng, W, H, pal=None):
    state = (rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        d = _make(rng, W, H)
        _KEPT.update(key=state, d=d, after=rng.getstate())
    d = _KEPT["d"]
    rng.setstate(_KEPT["after"])
    I, cl, whose = _show(d, W, H)
    doc = Doc(W, H, d["bg"] if d["look"] == "cmyk" else cl[0])
    if anim.t() is not None or anim.QUICK.get():
        clay.show(doc, I, cl, d["px"])
    else:
        _pixels(doc, "Pixels", I, d["px"], cl, W, H)
    if press.wanted():
        parts(doc, d, W, H, whose)
    say = {"heap": "Floating Cluster Of Soft Blobs", "planet": "Blobs Orbiting A Giant Blob", "ring": "Ring Of Floating Blobs", "helix": "Spiral Of Floating Blobs"}[d["how"]]
    grain = "Halftone Print" if d["net"] == "dot" else "Pixel Dither"
    back = {"rings": "Over Rippling Rainbow Rings", "whirl": "Over A Hypnotic Whirl", "rays": "Over Twisting Rays", "liquid": "Over Liquid Waves"}[d["field"][1]] if d["field"] else "Glowing In The Dark" if d["look"] == "glow" else "In Space"
    title = f"3D {say} {back}, {d['nm']} Colors, {grain}, Retro Abstract Organic Shapes With Depth"
    inf = _out("blob_orbit", "Floating Blob Group", title, ["Floating Blob Cluster", "Blobs In Orbit", "Soft Shapes In Space"], "Soft 3D blobs floating in space round one another, near ones large and far ones small.",
               ["blob", "orbit", "space", "3d", "dither", "clay", "floating", "depth", "organic", "abstract", "retro", "halftone" if d["net"] == "dot" else "pixel", "cluster", "fluid", d["nm"].lower()] + (["glow in the dark", "neon green"] if d["look"] == "glow" else []), (d["C"] + d["C"])[:3], d["bg"])
    inf["own_page"] = True
    return doc, inf


STYLES = {"blob_orbit": "Floating blobs, camera going round (3D)"}
GENERATORS = {"blob_orbit": blob_orbit}
