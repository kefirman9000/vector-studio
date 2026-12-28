"""A tunnel that bends away (own designs): its wall is a net of panes, checks, dots or bricks that wind round it, bright close by and lost in the dark
of the bend. All flat shapes. In a video we fly through it without end, and the bend slowly wanders."""
import math

import numpy as np
import pyclipper as pc

from . import anim, picks
from .core import Doc, Shape, mix
from .geoart import AND, _clip
from .geoart61 import _out
from .overprint import SC, _to_path

TAU = math.tau
WALLS = {"panes": "Glowing Panes", "checks": "Checkerboard Walls", "dots": "Round Holes", "bricks": "Brick Windows", "rounds": "Hoops", "darts": "Triangles"}
# (name, the dark, the panes: near ... far, or a round of colours)
SETS = [("Cream And Black", "#0D0908", ["#FFEFD2"]), ("Cream And Black", "#0D0908", ["#FFEFD2"]), ("Black And White", "#08080A", ["#FFFFFF"]), ("Toxic Green", "#04100A", ["#C8FF2E", "#23C552"]),
        ("Sunset", "#12060F", ["#FFD27A", "#FF7A2B", "#FF2E88", "#7A3CFF"]), ("Acid Rainbow", "#0A0614", ["#FF2E88", "#FF8A00", "#FFE600", "#2BE36A", "#16C7FF", "#7A3CFF"]),
        ("Electric Blue", "#04081C", ["#BFF3FF", "#16C7FF", "#1746FF"]), ("Blood Red", "#120205", ["#FFD9C8", "#FF3B30", "#A8121C"]), ("Pink And Violet", "#0E0620", ["#FFE3F6", "#FF5CC8", "#8A3BFF"])]
ROUND = ("Acid Rainbow",)


def _make(rng, W, H):
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    nm, dark, C = ch(SETS)
    if picks.get("back"):
        C, nm = picks.get("back"), picks.name(picks.get("back"))
    dark = picks.one("page") or dark
    n = ch([24, 28, 32, 36, 40])
    wall = ch(["panes", "panes", "panes", "checks", "checks", "dots", "bricks", "rounds", "darts"])
    return dict(nm=nm, dark=dark, C=C, n=n if wall != "darts" else ch([20, 24, 28]), wall=wall, big=v(1.9, 4.6), way=v(0, TAU), long=ch([0.8, 1.0, 1.0, 1.35]), fill=v(0.56, 0.70), twist=ch([-1, 1]) * ch([0, 0.5, 0.9, 1.4]), f=v(0.62, 0.95) * m,
                turn=v(0.50, 0.85), sway=v(0.12, 0.30), run=ch([5.0, 6.0, 7.5]), dim=v(0.42, 0.62), off=v(-0.10, 0.10))


def _spot(d, W, H, T, th, ph):
    """Where the place at the angle th along the bend and ph round the tube falls on the page, and how far off it is."""
    big = d["big"] * (1 + 0.16 * math.sin(TAU * anim.per_loop(10) * T))
    c = big - np.cos(ph)
    x, y, z = big - c * np.cos(th), np.sin(ph), np.sin(th) * c
    a = d["turn"] * math.acos((big - 1) / big)                                # we look into the bend
    x, z = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)
    y = y + d["off"]
    q = np.maximum(z, 0.06)
    way = d["way"] + d["sway"] * math.sin(TAU * anim.per_loop(12) * T)
    u, w = d["f"] * x / q, d["f"] * y / q
    return W / 2 + u * math.cos(way) - w * math.sin(way), H / 2 + u * math.sin(way) + w * math.cos(way), np.sqrt(x * x + y * y + z * z), z


def bend_tunnel(rng, W, H, pal=None):
    d = _make(rng, W, H)
    T, n, big = anim.t() or 0.0, d["n"], d["big"]
    step = TAU / n * d["long"] / big                                          # from ring to ring along the bend
    pair = 2 if d["wall"] in ("checks", "bricks") else 1                      # after so many rings the wall is the same again
    go = (T * pair * max(1, round(anim.per_loop(d["run"]) * 10 / pair))) % pair
    most = math.acos((big - 1) / big) + math.acos((big - 1) / (big + 1)) + 0.12
    first = -4 if anim.t() is None else -5
    N = min(math.ceil(most / step) + 2, 150)
    doc = Doc(W, H, d["dark"])
    doc.layer("Tunnel")
    ink = lambda P: [[(int(a * SC), int(b * SC)) for a, b in zip(*q)] for q in P]
    m = min(W, H)
    lim = 6 * max(W, H)
    see = ink([([-9, W + 9, W + 9, -9], [-9, -9, H + 9, H + 9])])
    ph0 = np.linspace(0, TAU, 145)[:-1]
    wind = lambda s: d["twist"] * s * step * big * 0.35 + 0.0                 # the net winds round the tube
    f = d["fill"]
    out = {}
    for i in range(first, N):
        s = i - go                                                            # (rings come towards us)
        if s * step > most or not see:
            break
        if s * step < -0.42:
            continue
        cells = []
        g, no = (1 - f) / 2, i % pair
        k = 5
        e = np.linspace(0, 1, k + 1)
        for j in range(n if d["wall"] != "rounds" else 1):
            if d["wall"] == "checks":
                if (j + no) % 2:
                    continue
                a0, a1, b0, b1 = 0, 1, 0, 1
            elif d["wall"] == "bricks":
                a0, a1, b0, b1 = g * 0.8, 1 - g * 0.8, 0.5 * no + g * 0.6, 0.5 * no + 1 - g * 0.6
            else:
                a0, a1, b0, b1 = g, 1 - g, g, 1 - g
            if d["wall"] == "rounds":
                q = np.linspace(0, 1, 121)
                S, F = np.concatenate([np.full(121, g), np.full(121, 1 - g)]), np.concatenate([q * n, q[::-1] * n])
            elif d["wall"] == "dots":
                q = np.linspace(0, TAU, 27)[:-1]
                S, F = 0.5 + 0.40 * np.cos(q), j + 0.5 + 0.40 * np.sin(q)
            elif d["wall"] == "darts":
                S = np.concatenate([a0 + (a1 - a0) * e, a1 - (a1 - a0) * e[1:], np.full(k - 1, a0)])
                F = j + np.concatenate([b0 + (0.5 - b0) * e, 0.5 + (b1 - 0.5) * e[1:], b1 + (b0 - b1) * e[1:-1]])
            else:
                S = np.concatenate([np.full(k + 1, a0), a0 + (a1 - a0) * e[1:], np.full(k, a1), a1 - (a1 - a0) * e[1:-1]])
                F = j + np.concatenate([b0 + (b1 - b0) * e, np.full(k, b1), b1 - (b1 - b0) * e[1:], np.full(k - 1, b0)])
            x, y, far, z = _spot(d, W, H, T, (s + S) * step, F / n * TAU + wind(s + S))
            if z.max() < 0.08 or x.max() < 0 or y.max() < 0 or x.min() > W or y.min() > H or np.ptp(x) + np.ptp(y) < 0.0016 * m:
                continue
            cells.append((float(far.mean()), j, (np.clip(x, -lim, lim), np.clip(y, -lim, lim))))
        groups = {}
        for far, j, q in cells:
            t = min(1.0, max(0.0, 1.10 * math.exp(-max(0.0, far - 1.0) * d["dim"]) - 0.02))
            C = d["C"]
            if d["nm"] in ROUND and len(C) > 1:                               # its colours go round the tube
                u = j / n * len(C)
                c = mix(C[int(u) % len(C)], C[(int(u) + 1) % len(C)], u % 1.0)
            else:
                u = min(1.0, max(0.0, (far - 1.0) / 5.0)) * (len(C) - 1)
                c = C[-1] if u >= len(C) - 1 else mix(C[int(u)], C[int(u) + 1], u % 1.0)
            if t > 0.03:
                groups.setdefault(mix(d["dark"], c, round(t * 48) / 48), []).append(q)
        for c, L in groups.items():
            G = _clip(ink(L), see, AND)
            if G:
                out.setdefault(c, []).extend(G)
        x, y, _far, z = _spot(d, W, H, T, np.full(144, (s + 1) * step), ph0)    # beyond this ring only what lies inside it can be seen
        if z.min() > 0.10:
            see = _clip(see, ink([(np.clip(x, -lim, lim), np.clip(y, -lim, lim))]), AND)
            see = [q for q in see if abs(pc.Area(q)) > (0.0012 * m * SC) ** 2]
    for c, G in out.items():
        doc.add("Tunnel", Shape(_to_path(G), fill=c, evenodd=True))
    what = WALLS[d["wall"]]
    title = f"Endless Bending Tunnel Of {what}, {d['nm']} Colors, Hypnotic Op Art Optical Illusion, Curved Vortex Perspective Background"
    inf = _out("bend_tunnel", f"Bending Tunnel, {what}", title, ["Curved Op Art Tunnel", "Hypnotic Vortex", "Endless Bending Passage"], f"A tunnel of {what.lower()} that bends away into the dark.",
               ["tunnel", "op art", "optical illusion", "vortex", "hypnotic", "perspective", "geometric", "grid", "curved", "abstract", "retro", "3d", d["nm"].lower().split()[0], what.split()[-1].lower()], [mix(d["dark"], c, 0.95) for c in d["C"][:3]], d["dark"])
    inf["own_page"] = True
    return doc, inf


STYLES = {"bend_tunnel": "Bending op art tunnel"}
GENERATORS = {"bend_tunnel": bend_tunnel}
