"""The gold plate: a heavy plate of brushed metal, a row of tiny stones let in all round it, large square cut stones in its corners, and the lines of the word raised
from it, each made of something else."""
import copy
import math

import numpy as np
import pyclipper as pc

from . import params, realstones
from .core import Shape, mix, subpaths
from .overprint import SC, _to_path

TAU = math.tau
CUTS = {"auto": "Random", "cut": "Corners cut off", "scoop": "Corners scooped out", "round": "Round corners", "arch": "An arch on top", "step": "Stepped corners", "shield": "Drawn to a point below"}


def outline(kind, cx, cy, a, b):
    """The outline of a plate, a and b half as wide and as high: [(x, y)], clockwise, and where its corner stones go."""
    c, P = 0.24 * b, []
    if kind in ("cut", "shield"):
        P = [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
        if kind == "shield":
            P[4:6] = [(a - 0.42 * a, b), (0, b + 0.26 * b), (-a + 0.42 * a, b)]
    elif kind == "step":
        for x, y in ((a, -b), (a, b), (-a, b), (-a, -b)):
            u, v = math.copysign(1, x), math.copysign(1, y)
            Q = [(x - u * c, y), (x - u * c, y - v * c * 0.5), (x - u * c * 0.5, y - v * c * 0.5), (x - u * c * 0.5, y - v * c), (x, y - v * c)]
            P += Q if u != v else Q[::-1]
    else:
        r = 1.05 * c if kind == "scoop" else 0.9 * c
        for x, y, t in ((a, -b, -90), (a, b, 0), (-a, b, 90), (-a, -b, 180)):
            u, v = math.copysign(1, x), math.copysign(1, y)
            for i in range(25):
                if kind == "scoop":                                           # round the corner itself, the other way
                    q = math.radians(t - 90 - 90 * i / 24)
                    P.append((x + r * math.cos(q), y + r * math.sin(q)))
                else:
                    q = math.radians(t + 90 * i / 24)
                    P.append((x - u * r + r * math.cos(q), y - v * r + r * math.sin(q)))
        if kind == "arch":
            n = 40
            top = [(-a + r + (2 * a - 2 * r) * i / n, -b - 0.30 * b * math.sin(math.pi * i / n) ** 1.0) for i in range(1, n)]
            P = P[:75] + P[75:] + top
    return [(cx + x, cy + y) for x, y in P]


def _ring(doc, layer, F, w0, w1, c):
    from .bling import _clip, off
    P = _clip(off(F, -w0), off(F, -w1), pc.CT_DIFFERENCE)
    if P:
        doc.add(layer, Shape(_to_path(P), fill=c, evenodd=True))
    return P


def _corner(doc, layer, x, y, r, C, L, side, h, turn, rng):
    """One large stone, square cut, in a box of metal with a claw at each corner."""
    from . import jewel
    from .bling import Tones
    sq = lambda q: [[(int((x + q * r * (u * math.cos(turn) - v * math.sin(turn))) * SC), int((y + q * r * (u * math.sin(turn) + v * math.cos(turn))) * SC)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]
    for q, c in ((1.50, "#000000"), (1.44, L.mt[0])):
        doc.add(layer, Shape(_to_path(sq(q)), fill=mix(c, L.mt[0], 0.5), evenodd=True))
    jewel.tube(Tones(), sq(1.0), 0.38 * r, 0.04 * r, L.mt, h, 8, pc.JT_MITER, put=(doc, layer), wave=0.12)
    T = Tones()
    realstones.lay(T, "square", x, y, 1.0 * r, C, turn, rng.uniform(0.45, 0.9), side)
    T.lay(doc, layer)
    T = Tones()
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                         # the claws
        px, py = x + 0.98 * r * (u * math.cos(turn) - v * math.sin(turn)), y + 0.98 * r * (u * math.sin(turn) + v * math.cos(turn))
        for q, c, d in ((0.21, 0, 0), (0.18, 2, 0), (0.14, 4, 0.03), (0.07, 6, 0.06)):
            T.setdefault(L.mt[c], []).append([(px - d * r + q * r * math.cos(TAU * i / 14), py - d * r + q * r * math.sin(TAU * i / 14)) for i in range(14)])
    T.lay(doc, layer)


def _shadow(doc, layer, under, F, k, e):
    """What lies under the lines F once more, darker."""
    from .bling import _clip, off
    size = lambda P: abs(sum(pc.Area(r) for r in P))
    out, all_ = [], size(F)
    for s, Q in under:
        P = _clip(Q, F, pc.CT_INTERSECTION) if F else []
        if P and size(P) > 0.98 * all_:                                       # (nothing under it is seen)
            out = [(None, s)]                                      # (a hair narrower: it must not show along the edge)
        elif P:
            out.append((P, s))
    for P, c in out:
        doc.add(layer, Shape(_to_path(off(F, -e) if P is None else P), fill=mix(c, "#0A0402", k), evenodd=True))


def _shaded(doc, layer, grain, dark):
    """The grain of the metal once more where it lies in the shadow (dark: its steps, one in the other)."""
    from .bling import Tones, _inside
    T = Tones()
    for c, L in grain.items():
        P = np.array([((q[0][0] + q[3][0]) / 2, (q[0][1] + q[3][1]) / 2) for q in L])
        deep = np.full(len(P), -1)
        for j, F in enumerate(dark):
            I = np.arange(len(P)) if j == 0 else np.nonzero(deep == j - 1)[0]
            if len(I) and F:
                deep[I[_inside(P[I], F)]] = j
        for j in np.unique(deep[deep >= 0]):
            T.setdefault(mix(c, "#0A0402", 0.04 + 0.04 * int(j)), []).extend(L[i] for i in np.nonzero(deep == j)[0])
    T.lay(doc, layer, dark[0]) if T and dark[0] else None


def bling_plate(rng, W, H, pal=None):
    """A gold plate set with stones, the lines of the word raised from it."""
    from . import bling as B
    p = params.get()
    L = B._look(rng, ["diamonds"], ["gold"] * 6 + ["silver", "silver", "rose"], ["arvo", "arvo", "abril", "shrikhand", "montserrat_bold", "blackletter", "bebas", "lobster"], ["straight", "straight", "bulge", "bulge", "arc", "pinch"],
                ["down", "down", "left", "right"], ["black", "black", "black", "night", "smoke", "gold", "white", "city", "rays"], ["diamond"] * 9 + ["canary", "ruby", "emerald"])
    lines, typed = B._lines(rng, 3)
    doc = B._begin(W, H)
    glow = B._behind(doc, rng, L.back, W, H, L)
    m = min(W, H)
    cut = p.bl_plate if p.bl_plate in CUTS and p.bl_plate != "auto" else rng.choice(["cut", "cut", "scoop", "scoop", "round", "arch", "step", "shield"])
    k = 0.55 + 0.45 * B.size()
    a, b = 0.435 * W * min(1.06, k), 0.375 * H * min(1.06, k)
    b, a = min(b, a / 1.12), min(a, b * 1.75)
    cx, cy = W / 2, H / 2 + {"arch": 0.10, "shield": -0.10}.get(cut, 0.0) * b
    flat = lambda P: [(int(x * SC), int(y * SC)) for x, y in P]
    F = B._join([[flat(outline(cut, cx, cy, a, b))]])
    layer = "Disc" if B.SOLID.get() else "Logo"
    on = "Disc stones" if B.SOLID.get() else "Logo"
    # the plate itself
    M = copy.copy(L)
    M.face = rng.choice(["leaf"] * 5 + ["steel"] if L.metal in ("gold", "rose") else ["leaf", "leaf", "steel"]) if L.metal != "black" else "chrome"
    M.open, M.border, M.spark, M.rim = False, "duo", 0.7 * L.spark, 0.040
    M.lean = tuple(0.40 * q for q in M.lean)
    B._word(doc, rng, [F], M, 0.42 * m, W, H, layer, plate=True)
    grain, fine = getattr(doc, "grain", ({}, []))
    fine = {id(s) for s in fine}
    face = [(s, [r for r in ([(int(x * SC), int(y * SC)) for x, y in q] for q in subpaths(s.path)) if len(r) > 2]) for s in doc.layer(on) if s.fill and id(s) not in fine]
    # the row of stones in it
    w, C = 0.115 * b, L.st if L.stone != "rainbow" else B.STONE["diamond"]
    at = 0.075 * b
    P = _ring(doc, on, F, at - 0.012 * b, at + w + 0.012 * b, L.mt[0])
    P = [r for r in B._clip(B.off(F, -at), B.off(F, -at - w), pc.CT_DIFFERENCE)]
    from .jewel import tube
    corner = {"diamond": rng.choice(["aqua", "sapphire", "emerald", "ruby", "purple"]), "canary": "sapphire", "ruby": "diamond", "emerald": "diamond"}.get(L.stone, "diamond")
    D = ["#003038", "#0B7C8C", "#33C2CC", "#86E8EA", "#D2FBFA", "#FFFFFF"] if corner == "aqua" else B.STONE[corner]
    T = B.Tones()
    R = max(w / 9.4, 0.0026 * m)
    for x, y, r in realstones.rows(P, R):
        realstones.lay(T, "round", x, y, r, C, 0.0, realstones.sheen(x, y, 0.42 * m, rng, 0.36), m)
        doc.gems.append((x, y, r, 0.42 * m))
    T.lay(doc, on)
    for q in (at, at + w):
        tube(B.Tones(), B.off(F, -q), 0.014 * b, -0.014 * b, L.mt, 0.42 * m, 7, put=(doc, on), wave=0.10)
    # large stones where it turns
    r = 0.088 * b
    e = at + w / 2 + (0.02 * b if cut in ("round", "arch") else 0.06 * b)
    spots = [(cx + u * (a - e), cy + v * (b - e), math.pi / 4 if cut in ("cut", "shield", "round", "arch") else 0.0) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if not (cut == "shield" and v > 0)]
    if cut == "shield":
        spots.append((cx, cy + 1.26 * b - 1.45 * e, math.pi / 4))
    if cut in ("scoop", "step"):                                              # (no room in such corners: in the middle of each side)
        e = at + w / 2
        spots = [(cx, cy - b + e, 0.0), (cx, cy + b - e, 0.0), (cx - a + e, cy, 0.0), (cx + a - e, cy, 0.0)]
    for x, y, turn in spots:
        _corner(doc, on, x, y, r, D, L, m, 0.42 * m, turn, rng)
        doc.gems.append((x, y, r, 0.42 * m))
    # and what it says, each line of something else
    inner = B.off(F, -at - w - 0.016 * b)
    face = [(s.fill, P) for s, P in ((s, B._clip(Q, inner, pc.CT_INTERSECTION)) for s, Q in face if Q) if P]
    said = lines if len(lines) > 1 else lines[0].split() if 1 < len(lines[0].split()) < 4 and rng.random() < 0.75 else lines
    e = at + w + 0.12 * b
    L.lean = tuple(q * f for q, f in zip(L.lean, (0.42, 0.42, 0.35)))
    if len(said) > 1 and L.bend in ("arc", "pinch"):
        L.bend = "bulge"
    G = B._stack(rng, lines[0], L, (cx - a + e, cy - b + e, cx + a - e, cy + b - 1.12 * e), said)
    other = ["candy", "chrome", "iced", "leaf"]
    rng.shuffle(other)
    own = p.bl_face not in ("auto", "")
    big = max(range(len(G)), key=lambda i: G[i][1] * len(said[i] if len(G) == len(said) else "."))
    for i, (letters, q) in enumerate(G):
        N = copy.copy(L)
        if i != big and not own:
            N.face = next(f for f in other if f != L.face)
            other.append(other.pop(0))
            if N.face == "chrome":
                N.metal, N.mt = "silver", B.REAL["silver"]
                N.side = N.mt
            if N.face == "candy":
                N.stone, N.st = (corner, D) if corner != "diamond" else ("ruby", B.STONE["ruby"])
        U = B._join(letters)
        Q = min(q, 0.7 * b)
        dark, U = [], pc.CleanPolygons(U, 0.0004 * m * SC)                    # (a shadow is soft)
        for j in range(18):                                                    # what it stands on lies in its shadow
            dark.append(B._clip(B.off(B.move(U, 0.07 * Q, 0.17 * Q), (0.150 - 0.0065 * j) * Q), inner, pc.CT_INTERSECTION))
            _shadow(doc, on, face, dark[-1], 0.04 + 0.04 * j, 0.0016 * m)
        _shaded(doc, on, grain, dark)
        B._word(doc, rng, letters, N, q, W, H)
    if B.SOLID.get():
        doc.solid["thick"] = min(doc.solid.get("thick", 0.05 * m), 0.06 * m)
    B._light(doc, glow)
    B._orbs(doc, rng, W, H)
    B._sparkle(doc, L)
    B._rain(doc, rng, W, H)
    return B._tell("bling_plate", L, "Custom Logo" if B._own(rng) else " ".join(lines), "Raised Letters on a Plate Set With Stones", W, H, doc, ["plaque", "nameplate", "gemstones"])
