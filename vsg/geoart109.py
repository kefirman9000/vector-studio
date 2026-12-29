"""Soft blobs that go round like a barrel on its side: the group of geoart102, but turning about a line that lies across the page. They all turn
together, as one thing, so none ever comes nearer to another; each also tumbles a little by itself. Their light and dots are those of geoart102."""
import math

import numpy as np

from . import anim, clay, params, press
from .core import Doc
from .geoart61 import _out, _pixels
from .geoart102 import _make, _show, parts

TAU = math.tau
KINDS = {"auto": "Random", "barrel": "A hollow barrel", "heap": "A loose heap", "planet": "Round a giant blob", "tornado": "Tornado (upright, spinning)", "screw": "Corkscrew (on its side)"}
_KEPT = {}


class Barrel:
    """Turns everything about the line across the middle of the page."""

    def __init__(s, S, way, yaw, tilt, a0, upright=False):
        s.upright = upright                                                   # a tornado turns about a line that stands
        s.S, s.way, s.yaw, s.tilt, s.a0 = S, way, yaw, tilt, a0

    def _round(s, T, P):
        a = TAU * s.way * anim.per_loop(5.5 if s.upright else 9.0) * T        # once round, and on, as the camera of the floating blobs goes
        c, q = math.cos(a), math.sin(a)
        if s.upright:
            return np.stack([P[..., 0] * c - P[..., 2] * q, P[..., 1], P[..., 0] * q + P[..., 2] * c], -1)
        return np.stack([P[..., 0], P[..., 1] * c - P[..., 2] * q, P[..., 1] * q + P[..., 2] * c], -1)

    def view(s, T):                                                           # the camera only sways
        a = TAU * anim.per_loop(9.0) * T + s.a0
        return s.yaw + 0.05 * math.sin(a), s.tilt + 0.03 * math.sin(a + 1.3)

    def at(s, i, T):
        return s._round(T, np.array(s.S[i][:3]))

    def drop(s, q, T):                                                        # the droplets go round with the rest
        return s._round(T, np.array(q[:3]))

    def roll(s, i, T, P):
        return s._round(T, P)


def _coil(rng, kind, half, tall):
    """Two or three strands that wind round a line. It turns as one stiff thing, and every blob is only as large as its place allows."""
    v, k, turns = rng.uniform, rng.choice([2, 2, 3]), rng.uniform(1.1, 1.5)
    n = round({2: 11, 3: 8}[k] * (min(1.5, max(0.8, half)) if kind == "screw" else min(1.4, max(1.0, tall * 0.8))))
    P, big = [], []
    for q in range(k):
        for i in range(n):
            u = (i + 0.5 * (q % 2) + 0.25) / n                                # 0 at the foot of the tornado, or at the left
            a = TAU * (turns * u + q / k)
            if kind == "tornado":
                R = 0.07 + min(0.80, half * 0.78) * u ** 1.25
                P.append((R * math.cos(a), 0.56 * tall - 1.10 * tall * u, R * math.sin(a)))
                big.append(0.055 + 0.15 * u)
            else:
                R = 0.36
                P.append(((2 * u - 1) * half * 0.96, R * math.cos(a), R * math.sin(a)))
                big.append(0.165)
    big = [r * v(0.82, 1.12) for r in big]
    for _ in range(6):
        for i in range(len(P)):
            for j in range(i):
                over = big[i] + big[j] + 0.012 - math.dist(P[i], P[j])
                if over > 0:                                                  # both give way, the larger one more
                    s = big[i] + big[j]
                    big[i], big[j] = big[i] - over * big[i] / s, big[j] - over * big[j] / s
    return [(*p, r) for p, r in zip(P, big) if r > 0.025]


def _lay(rng, W, H):
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    kind = ch(["barrel", "barrel", "barrel", "heap", "planet"] + (["tornado", "tornado", "screw"] if params.get().word_set >= 5 else []))
    kind = params.get().blob_roll if params.get().blob_roll in KINDS and params.get().blob_roll != "auto" else kind
    params.note(blob_roll=kind)
    half, wide = 0.625 * W / m, min(1.12, 0.62 * W / m)
    R = min(0.80, 0.43 * H / m)                                               # half as thick as the barrel is
    end = min(half * 0.86, 1.9)
    if kind in ("tornado", "screw"):
        S = _coil(rng, kind, half, H / m)
        return kind, S, wide, Barrel(S, ch([-1, 1]), 0.0 if kind == "tornado" else ch([-1, 1]) * v(0.08, 0.2), v(0.10, 0.22) if kind == "tornado" else v(0.04, 0.14), v(0, TAU), kind == "tornado")
    S = [(0.0, 0.0, 0.0, 0.30)] if kind == "planet" else []
    if kind == "planet":
        R = max(R, 0.52)
    many = round((9 if kind == "planet" else 15) * max(0.75, min(1.6, end * R / 0.41)))
    for i in range(many):                                                     # the big ones first, each where there is most room
        r = (0.205 - 0.095 * i / many) * v(0.92, 1.05) * (0.85 if kind == "planet" else 1)
        best = None
        for _ in range(160):
            a, d = v(0, TAU), R * (math.sqrt(v(0.02, 1)) if kind == "heap" else v(0.94, 1.04))
            q = (v(-end, end), d * math.cos(a), d * math.sin(a), r)
            room = min([math.dist(q[:3], p[:3]) - (r + p[3]) for p in S] + [9.0])
            if best is None or room > best[0]:
                best = (room, q)
        if best[0] > 0.02:
            S.append(best[1])
    return kind, S, wide, Barrel(S, ch([-1, 1]), ch([-1, 1]) * v(0.10, 0.26), v(0.04, 0.16), v(0, TAU))


SAY = {"barrel": "Barrel Of Floating Blobs Rolling Round", "heap": "Tumbling Cluster Of Soft Blobs", "planet": "Blobs Rolling Round A Giant Blob", "tornado": "Tornado Of Spinning Blobs", "screw": "Spinning Corkscrew Of Blobs"}


def blob_tumble(rng, W, H, pal=None):
    state = (rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        d = _make(rng, W, H, _lay)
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
    dots = d["net"] == "dot"
    back = {"rings": " Over Rippling Rainbow Rings", "whirl": " Over A Hypnotic Whirl", "rays": " Over Twisting Rays", "liquid": " Over Liquid Waves"}[d["field"][1]] if d["field"] else " Glowing In The Dark" if d["look"] == "glow" else ""
    title = f"3D {SAY[d['how']]}{back}, {d['nm']} Colors, {'Halftone Print' if dots else 'Pixel Dither'}, Retro Abstract Organic Shapes"
    inf = _out("blob_tumble", "Rolling Blob Barrel", title, ["Rolling Blob Barrel", "Tumbling Soft Shapes", "Blobs In Sideways Orbit"], "Soft 3D blobs that go round together like a barrel on its side.",
               ["blob", "barrel", "tumbling", "orbit", "3d", "dither", "clay", "rolling", "motion", "organic", "abstract", "retro", "halftone" if dots else "pixel", "rotation", "fluid", d["nm"].lower()] + {"tornado": ["tornado", "twister", "vortex", "spiral"], "screw": ["corkscrew", "spiral", "helix"]}.get(d["how"], []) + (["glow in the dark", "neon green"] if d["look"] == "glow" else []), (d["C"] + d["C"])[:3], d["bg"])
    inf["own_page"] = True
    return doc, inf


STYLES = {"blob_tumble": "Tumbling blobs: barrel, tornado, corkscrew (3D)"}
GENERATORS = {"blob_tumble": blob_tumble}
