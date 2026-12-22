"""Fourth group of late December references (own designs, general techniques):
  mask_faces   - mirrored faces put together from arches, pills and quarter ellipses
  pool_stripes - bright stripes on black that bend around hills and close into pools
  grain_twist  - two bands winding round each other among shapes shaded with stipple
  cutout_forms - big paper cut-outs with fingers, bays and scalloped edges, pebbles in between
  petal_inks   - a few huge soft petals in pure inks, mixing where they overlap
  neon_folds   - beaded neon cloth folded into zigzags, with a torn strip of colour bars"""
import math

import pyclipper as pc

from .core import Doc, Path, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .geoart3 import _area, _rect
from .geoart4 import _pick
from .geoart5 import _mul, _off
from .geoart8 import _soften
from .overprint import SC, _to_path, _union
from .posterart import _dither_layer
from .retro3d import seal
from .spectrum import _ramp


def _ccw(P):
    return [r if pc.Orientation(r) else r[::-1] for r in P]


# ---------------------------------------------------------------- faces
MASK = [("#050505", "#E6E6DC", ["#EA6A48", "#3078C2", "#EBC643"]), ("#1B1440", "#FFF1DC", ["#FF6B5A", "#FFC24A", "#4AC0B8"]), ("#0E3B36", "#F6EBD2", ["#F2784B", "#F4B942", "#E58FA8"]), ("#3A1022", "#FFE9DA", ["#F2B134", "#ED553B", "#3CAEA3"]), ("#101A3A", "#F2F2F7", ["#FF4F79", "#5AA9FF", "#FFD23F"])]


def mask_faces(rng, W, H, pal=None):
    dark, pale, acc = rng.choice(MASK)
    doc = Doc(W, H, pale)
    doc.layer("Faces")
    m = min(W, H)
    layer = {}                                                              # colour -> area, painted over like paint, so no joint ever shows

    def put(P, c):
        if not P:
            return
        for k in list(layer):
            if k != c:
                layer[k] = _clip(layer[k], P, SUB)
                if not layer[k]:
                    del layer[k]
        layer[c] = _clip(layer[c], P, pc.CT_UNION) if c in layer else P
    n = rng.choice([1, 2, 4, 6]) if 0.7 < W / H < 1.6 else rng.choice([2, 3, 6])
    nx, ny = min(((a, -(-n // a)) for a in range(1, n + 1) if n % a == 0), key=lambda q: abs(math.log((W / q[0]) / (H / q[1]))))
    mg = m * (0.05 if n > 1 else 0.0)
    cw, ch = (W - mg * (nx + 1)) / nx, (H - mg * (ny + 1)) / ny
    looks = ["almond", "ring", "dot", "sleepy", "lash", "half"]
    rng.shuffle(looks)
    for f in range(nx * ny):
        x0, y0 = mg + (f % nx) * (cw + mg), mg + (f // nx) * (ch + mg)
        cols = 5 if cw / ch < 1.25 else 7 if cw / ch < 1.8 else 9                 # the head sits in the middle, pattern goes on beside it
        u, v = cw / cols, ch / 5
        cx = x0 + cw / 2
        box = _polys([_rect(x0, y0, x0 + cw, y0 + ch)])
        a = acc[:]
        rng.shuffle(a)
        skin = rng.choice([dark, dark, a[0]])
        ink = pale if luminance(skin) < 0.3 else dark

        def both(pts, c):
            """Drawn on the right half in cells from the middle line, then mirrored."""
            P = [(cx + p * u, y0 + q * v) for p, q in pts]
            M = [(2 * cx - p, q) for p, q in P]
            put(_clip(_union(_ccw(_polys([P])) + _ccw(_polys([M]))), box, AND), c)

        def cell(i, j, bg, fg, kind, h=1):
            """i: column from the middle (the middle one is half a cell wide), j: row, h: rows tall."""
            l, r = (i - 0.5, i + 0.5) if i else (0, 0.5)
            t, b = j, j + h
            both(_rect(l, t, r, b), bg)
            w = r - l
            if kind == "in":
                both([(l, t)] + _ell(l, t, w, h, 0, math.pi / 2, 40), fg)
            elif kind == "out":
                both([(r, t)] + _ell(r, t, w, h, math.pi / 2, math.pi, 40), fg)
            elif kind == "inup":
                both([(l, b)] + _ell(l, b, w, h, -math.pi / 2, 0, 40), fg)
            elif kind == "outup":
                both([(r, b)] + _ell(r, b, w, h, math.pi, math.pi * 1.5, 40), fg)
            elif kind == "arch":
                both([(l, b)] + _ell((l + r) / 2, t + h / 2, w / 2, h / 2, math.pi, 2 * math.pi, 50) + [(r, b)], fg)
            elif kind == "cup":
                both([(l, t)] + _ell((l + r) / 2, b - h / 2, w / 2, h / 2, math.pi, 0, 50) + [(r, t)], fg)
            elif kind == "pill":
                both([(l, t)] + _ell(r - w / 2, (t + b) / 2, w / 2, h / 2, -math.pi / 2, math.pi / 2, 50) + [(l, b)], fg)
            elif kind == "pillin":
                both([(r, t)] + _ell(l + w / 2, (t + b) / 2, w / 2, h / 2, -math.pi / 2, -math.pi * 1.5, 50) + [(r, b)], fg)
            elif kind == "drops":                                             # a fringe of long drops
                for z in range(2):
                    p = l + w * z / 2
                    both([(p, t)] + _ell(p + w / 4, t, w / 4, h, math.pi, 0, 40) + [(p + w / 2, t)], fg)
            elif kind == "leaves":
                for z in range(2):
                    both(_ell(l, t + h * z / 2, w, h / 2, 0, math.pi / 2, 30) + [(l, t + h * z / 2)], fg)
        K = ["in", "out", "inup", "outup", "arch", "cup", "pill", "pillin", "leaves"]
        others = [c for c in a + [pale, dark] if c != skin]
        put(box, dark)
        hair, hair2 = rng.choice([c for c in a + [dark] if c != skin]), rng.choice([pale] + a[1:])
        top = rng.choice(["drops", "cup", "arch", "in", "inup"])
        for i in range(0, 2):                                                 # hair and forehead
            cell(i, 0, skin, hair if hair != skin else hair2, top)
        for i in range(0, 2):                                                 # the face itself is one calm field
            both(_rect(i - 0.5 if i else 0, 1, 0.5 if not i else 1.5, 4), skin)
        cheek = rng.choice([c for c in a if c != skin])
        ck = rng.choice(["cup", "in", "leaves", "arch", "none", "inup"])
        if ck != "none":
            cell(1, 2, skin, cheek, ck)
        jaw = rng.choice([c for c in others if c != cheek] or others)
        cell(1, 3, jaw, skin, "in")                                              # the chin curves in
        cell(0, 4, skin if rng.random() < 0.5 else pale, rng.choice([c for c in others if c != pale] or others), rng.choice(["arch", "in", "inup"]))
        cell(1, 4, jaw, rng.choice([c for c in others if c != jaw] or [dark]), rng.choice(K))
        prev = None
        for i in range(2, cols // 2 + 2):                                        # ears, hair at the sides and pattern
            j = 0
            while j < 5:
                h = min(rng.choice([1, 1, 2]), 5 - j)
                bg = rng.choice([c for c in others if c != prev] or others)
                fg = rng.choice([c for c in others + [skin] if c != bg])
                if i == 2 and j in (1, 2):
                    fg = skin if bg != skin else fg
                cell(i, j, bg, fg, rng.choice(["pill", "in", "inup", "pill", "leaves"] if i == 2 and j in (1, 2) else K), h)
                prev = bg
                j += h
        # eyes, nose and mouth in the same few cuts
        e = looks[f % len(looks)]
        ex, ey = 1.0, 1.5
        k = v / u
        iris = rng.choice([c for c in a if c != skin])
        if e == "almond":
            both(_ell(ex, ey + 0.36, 0.56, 0.61, -math.pi / 2 - 0.9, -math.pi / 2 + 0.9, 30) + _ell(ex, ey - 0.36, 0.56, 0.61, math.pi / 2 - 0.9, math.pi / 2 + 0.9, 30), ink)
            both(_ell(ex, ey, 0.24, 0.24 / k, n=50), iris)
            both(_ell(ex, ey, 0.15, 0.15 / k, n=40), dark if ink == pale else pale)
        elif e == "ring":
            both(_ell(ex, ey, 0.26, 0.26 / k, n=60), ink)
            both(_ell(ex, ey, 0.12, 0.12 / k, n=40), skin)
        elif e == "dot":
            both(_ell(ex, ey, 0.12, 0.12 / k, n=40), ink)
        elif e == "sleepy":
            both([(ex - 0.36, ey)] + _ell(ex, ey, 0.36, 0.3, math.pi, 0, 40), ink)
            both(_ell(ex, ey + 0.02, 0.14, 0.2, 0, math.pi, 30), skin)
            both(_ell(ex, ey - 0.12, 0.38, 0.26, math.pi, 2 * math.pi, 30) + _ell(ex, ey - 0.12, 0.27, 0.15, 2 * math.pi, math.pi, 30), iris)
        elif e == "lash":
            both(_ell(ex, ey, 0.38, 0.3, 0, math.pi, 40) + _ell(ex, ey, 0.38, 0.18, math.pi, 0, 40), ink)
            for q in (0.5, 1.05, 1.57, 2.1, 2.64):
                p, r = (ex + 0.36 * math.cos(q), ey + 0.28 * math.sin(q)), (ex + 0.5 * math.cos(q), ey + 0.44 * math.sin(q))
                both([(p[0] - 0.02, p[1]), (p[0] + 0.02, p[1]), (r[0] + 0.02, r[1]), (r[0] - 0.02, r[1])], ink)
        else:
            both(_ell(ex, ey, 0.34, 0.34 / k, n=60), ink)
            both(_ell(ex, ey, 0.34, 0.34 / k, 0, math.pi, 40), iris)
            both(_ell(ex, ey, 0.12, 0.12 / k, n=30), dark if ink == pale else pale)
        one = lambda pts, c: put(_clip(_ccw(_polys([[(cx + p * u, y0 + q * v) for p, q in pts]])), box, AND), c)
        ns, w = rng.choice(["L", "T", "bar", "tri"]), 0.075
        nt, nb = rng.choice([1.0, 1.25]), rng.choice([2.0, 2.5])
        if ns == "tri":
            one([(0, nt), (0.24, nb), (0, nb)], ink)
            one([(0, nt), (-0.24, nb), (0, nb)], mix(ink, skin, 0.35))
        else:
            one(_rect(-w, nt, w, nb), ink)
            if ns == "L":
                one(_rect(-w, nb - 0.15, 0.25, nb), ink)
            elif ns == "T":
                one(_rect(-0.25, nb - 0.15, 0.25, nb), ink)
        lip = rng.choice([c for c in a if c != skin and c != jaw] or [pale])
        my = 3.25
        both([(0, my + 0.25)] + _ell(0.5, my + 0.25, 0.5, 0.25, math.pi, math.pi * 1.5, 30) + [(0.5, my + 0.25)], lip) if rng.random() < 0.35 else both([(0, my + 0.22)] + [(0.5 * z / 20, my + 0.22 - 0.22 * math.sin(math.pi / 2 * min(1, z / 12)) * (1 - 0.0 * z)) for z in range(21)] + [(0.5, my + 0.25), (0, my + 0.25)], lip)
        both([(0, my + 0.25)] + _ell(0, my + 0.25, 0.5, 0.26, 0, math.pi / 2, 30), mix(lip, dark, 0.18) if rng.random() < 0.5 else lip)
        for c, P in layer.items():
            _put(doc, "Faces", _off(P, m * 0.0004), c)
        layer.clear()
    seal(doc, W, H)
    title = f"{'Symmetric Geometric Face' if n == 1 else 'Set of Symmetric Geometric Faces'} Built from Arches and Quarter Circles, Modern Tribal Mask Portrait, Bold Cubist Pop Art Background"
    return doc, _out("mask_faces", "Geometric Mask Faces", title, ["Abstract Mask Portrait", "Bauhaus Style Faces", "Cubist Face Tiles"],
                     "Faces cut from a handful of arches, pills and quarter ellipses, mirrored down the middle.",
                     ["face", "mask", "portrait", "symmetry", "bauhaus", "cubist", "mid century", "eyes", "bold"], [dark, pale] + acc, pale)


# ---------------------------------------------------------------- stripes round the hills
POOL = [["#FF5A4A", "#3A7A4A", "#8A8A94", "#5A96F0", "#FFF06A", "#D81E46", "#F09A1E", "#7AF08A", "#F0408A", "#FF9A5A", "#0A94E8", "#0A6AA8", "#3AC0CC", "#8A78B8", "#E09AF0", "#FFE81E", "#7AC4F4", "#F47AB0"], ["#FFE27A", "#FFB45A", "#FF7A5A", "#F0407A", "#B82AA8", "#6A2AC8", "#3A5AF0", "#2AA8F0", "#3AE0D0", "#A8F0A0"], ["#F6F1E6"], ["#FF6A3A", "#F6E7C8", "#1EA8A0", "#F6B52E", "#E84A6A", "#8AC8D8"]]


def _region(F, L, xs, ys):
    """Closed outlines of the area where the field is above L (F has a low rim all round)."""
    nx, ny = len(xs), len(ys)
    nxt = {}
    up = F >= L
    import numpy as np
    s = up[:-1, :-1].astype(int) + 2 * up[:-1, 1:] + 4 * up[1:, 1:] + 8 * up[1:, :-1]
    J, I = np.nonzero((s > 0) & (s < 15))
    T = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)], 10: [(0, 1), (2, 3)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}

    def pt(j, i, e):
        (a, b), (c, d) = (((j, i), (j, i + 1)), ((j, i + 1), (j + 1, i + 1)), ((j + 1, i), (j + 1, i + 1)), ((j, i), (j + 1, i)))[e]
        p, q = F[a, b], F[c, d]
        t = (L - p) / (q - p) if q != p else 0.5
        return xs[b] + (xs[d] - xs[b]) * t, ys[a] + (ys[c] - ys[a]) * t
    key = lambda j, i, e: (j, i, 0) if e == 0 else (j, i + 1, 1) if e == 1 else (j + 1, i, 0) if e == 2 else (j, i, 1)
    P = {}
    for j, i in zip(J.tolist(), I.tolist()):
        for a, b in T[int(s[j, i])]:
            ka, kb = key(j, i, a), key(j, i, b)
            P[ka], P[kb] = pt(j, i, a), pt(j, i, b)
            nxt[ka] = kb
    out = []
    while nxt:
        k0, k = next(iter(nxt.items()))
        ring = [P[k0]]
        del nxt[k0]
        while k != k0 and k in nxt:
            ring.append(P[k])
            k = nxt.pop(k)
        if len(ring) > 3:
            out.append([(int(x * SC), int(y * SC)) for x, y in ring])
    return out


def pool_stripes(rng, W, H, pal=None):
    import numpy as np
    cols = rng.choice(POOL)
    dark = rng.choice(["#111114", "#111114", "#14102A", "#0A1E2A"])
    doc = Doc(W, H, dark)
    doc.layer("Stripes")
    m = min(W, H)
    g = m / 90
    nx, ny = int(W / g) + 6, int(H / g) + 6
    xs, ys = np.linspace(-g * 2, W + g * 2, nx), np.linspace(-g * 2, H + g * 2, ny)
    X, Y = np.meshgrid(xs / m, ys / m)
    a = rng.uniform(-0.7, 0.7) + rng.choice([0, math.pi / 2])
    F = (X * math.sin(a) + Y * math.cos(a)) * rng.uniform(0.8, 1.3)
    for _ in range(rng.choice([2, 3])):                                        # soft ripples running across the slope
        b, f = a + rng.uniform(0.9, 2.2), rng.uniform(3, 8)
        F = F + rng.uniform(0.02, 0.05) * np.sin((X * math.cos(b) + Y * math.sin(b)) * f + rng.uniform(0, 6) + 1.2 * np.sin(Y * 3 + X * 2))
    pools = rng.choice([1, 1, 2, 3])
    for z in range(pools):                                                    # long leaning pools the stripes have to go round
        px, py = rng.uniform(0.15, 0.85) * W / m, rng.uniform(0.2, 0.8) * H / m
        t, l, s = rng.uniform(-0.6, 0.6), rng.uniform(0.25, 0.5), rng.uniform(0.09, 0.17)
        U, V = (X - px) * math.cos(t) + (Y - py) * math.sin(t), -(X - px) * math.sin(t) + (Y - py) * math.cos(t)
        F = F + rng.choice([1, -1]) * rng.uniform(0.4, 0.75) * np.exp(-((U / l) ** 2 + ((V + 0.05 * np.sin(U * 9)) / s) ** 2))
    lo, hi = float(F.min()), float(F.max())
    F[0, :] = F[-1, :] = lo - 1
    F[:, 0] = F[:, -1] = lo - 1
    n = rng.choice([26, 32, 38])
    share = rng.uniform(0.5, 0.62)
    page = _page(W, H)
    st = rng.randrange(len(cols))
    for k in range(n):
        L0 = lo + (hi - lo) * (k + 0.3) / n
        A, B = _region(F, L0, xs, ys), _region(F, L0 + (hi - lo) / n * share, xs, ys)
        c = pc.Pyclipper()
        if not A:
            continue
        c.AddPaths(A, pc.PT_SUBJECT, True)
        if B:
            c.AddPaths(B, pc.PT_CLIP, True)
        S = c.Execute(SUB, pc.PFT_EVENODD, pc.PFT_EVENODD)
        S = _clip(S, page, AND) if S else []
        _put(doc, "Stripes", S, cols[(k + st) % len(cols)])
    seal(doc, W, H)
    title = f"{'Rainbow' if len(cols) > 6 else 'Cream' if len(cols) == 1 else 'Retro Color'} Stripes Flowing around Long Pools on Black, Wavy Topographic Op Art, Hypnotic Curved Lines Abstract Background"
    return doc, _out("pool_stripes", "Flowing Pool Stripes", title, ["Wavy Color Stripes on Black", "Topographic Op Art Lines", "Hypnotic Curved Stripes"],
                     "Bright stripes run across a dark page, bend over hidden hills and close into long pools.",
                     ["stripes", "wavy", "topographic", "op art", "contour", "flowing", "hypnotic", "curves", "colorful"], (cols * 5)[:5], dark)


# ---------------------------------------------------------------- winding bands and stipple
TWI = [("#EDF1F3", "#F6E02E", "#24B472", "#66C6E0", "#64519C", "#1B2A32"), ("#FFF3E2", "#FFB52E", "#F2553D", "#4FB8C0", "#7A3E8C", "#231A3A"), ("#F6EAF2", "#FF8FB8", "#3A6EE0", "#FFD24A", "#1FA08A", "#1A1A40"), ("#EAF3E6", "#F4A83A", "#2F8F6B", "#E8674E", "#2E4A7D", "#16242C")]


def grain_twist(rng, W, H, pal=None):
    import numpy as np
    paper, A, B, C, D, ink = rng.choice(TWI)
    doc = Doc(W, H, paper)
    for l in ("Flat", "Stipple", "Lines"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    tall = H >= W * 0.95
    L, S = (H, W) if tall else (W, H)
    q = lambda P: [(b, a) for a, b in P] if tall else P                           # designed lying down, stood up when the page is tall
    items = []
    k = max(1, round(L / S * rng.choice([1.0, 1.5]) * 2) / 2)
    amp, w = S * rng.uniform(0.17, 0.23), S * rng.uniform(0.075, 0.1)
    ph = rng.uniform(0, 6.3)

    def band(sg):
        up, dn = [], []
        for z in range(221):
            x = -0.12 * L + 1.24 * L * z / 220
            t = x / L * k * 2 * math.pi + ph
            y, sl = S / 2 + sg * amp * math.sin(t), sg * amp * math.cos(t) * k * 2 * math.pi / L
            d = math.hypot(1, sl)
            up.append((x - sl / d * w, y + w / d))
            dn.append((x + sl / d * w, y - w / d))
        return _ccw(_polys([q(up + dn[::-1])]))
    b1, b2 = _union(band(1)), _union(band(-1))
    layers = [[_clip(b1, page, AND), A], [_clip(b2, page, AND), B]]
    x_ = _clip(_clip(b1, b2, AND), page, AND)
    done = []

    def fade(P, base, over, ang, share=0.55):
        """A flat piece with a second ink stippled in from one side."""
        if not P:
            return
        _put(doc, "Flat", P, base)
        xs, ys = [p / SC for r in P for p, _ in r], [p / SC for r in P for _, p in r]
        ca, sa = math.cos(ang), math.sin(ang)
        pr = [x * ca + y * sa for x, y in zip(xs, ys)]
        lo, hi = min(pr), max(pr)
        items.append((P, over, lambda X, Y, ca=ca, sa=sa, lo=lo, hi=hi, s=share: np.clip(((X * ca + Y * sa) - (hi - (hi - lo) * s)) / ((hi - lo) * s), 0, 1) ** 1.35 * 1.05))
    for P, c in layers:
        _put(doc, "Flat", P, c)
    for z, piece in enumerate([[r] for r in x_ if pc.Orientation(r)]):                # each crossing turns into two new inks
        fade(piece, *((D, C) if z % 2 else (C, D)), rng.choice([0.8, -0.8, 2.3, -2.3]), 0.75)
    taken = _clip(b1, b2, pc.CT_UNION)
    # shapes down both sides, each half on a band, half on the paper
    n = max(3, round(L / S * 3.2))
    kinds = ["pill", "disc", "square", "tri", "half", "disc", "tri", "pill", "half", "square"]
    rng.shuffle(kinds)
    zz = 0
    occ = []
    for side in (0, 1):
        for i in range(n):
            x = L * (i + 0.5 + (0.0 if side else 0.12)) / n
            y = S * (0.2 if side == 0 else 0.8) + rng.uniform(-0.05, 0.05) * S
            r = min(L / n * 0.5, S * 0.19) * rng.uniform(0.8, 1.05)
            kd = kinds[zz % len(kinds)]
            zz += 1
            t = rng.choice([0, math.pi / 2, math.pi, -math.pi / 2])
            P = {"pill": lambda: _union(_ccw(_polys([_ell(x - r * 0.62, y, r * 0.42, r * 0.42, n=60), _ell(x + r * 0.62, y, r * 0.42, r * 0.42, n=60), _rect(x - r * 0.62, y - r * 0.42, x + r * 0.62, y + r * 0.42)]))),
                 "disc": lambda: _polys([_ell(x, y, r * 0.82, r * 0.82, n=110)]), "square": lambda: _polys([_rect(x - r * 0.85, y - r * 0.85, x + r * 0.85, y + r * 0.85)]),
                 "tri": lambda: _polys([_rot([(x - r, y - r * 0.85), (x + r, y - r * 0.85), (x, y + r * 0.95)], t, x, y)]), "half": lambda: _polys([_rot(_ell(x, y - r * 0.45, r, r, 0, math.pi, 80), t, x, y)])}[kd]()
            P = [[(b, a) for a, b in g] for g in P] if tall else P
            P = _clip(_ccw(P), page, AND)
            if not P:
                continue
            c, o = rng.choice([(C, D), (D, ink), (A, None), (C, B), (D, C), (D, B)])
            free = _clip(P, taken, SUB)
            on = _clip(P, taken, AND)
            old = [(_clip(P, q0, AND), c0) for q0, c0 in occ]
            for q0, _ in occ:
                free = _clip(free, q0, SUB) if free else free
            if o:
                fade(free, c, o, rng.uniform(0, 6.3), rng.uniform(0.35, 0.6))
            else:
                _put(doc, "Flat", free, c)
            for piece in [[g] for g in on if pc.Orientation(g)]:
                fade(piece, *rng.choice([(B, ink), (ink, A), (C, A), (D, ink)] if c != B else [(ink, A), (C, ink)]), rng.uniform(0, 6.3), 0.7)
            for pp, c0 in old:
                if pp:
                    fade(pp, rng.choice([B, C, A] if c0 not in (B, C, A) else [i2 for i2 in (B, C, A) if i2 != c0]), ink, rng.uniform(0, 6.3), 0.7)
            occ.append((P, c))
    # a few quiet drawn signs in the gaps: rings, waves, plus signs
    cover = taken
    for P, _ in occ:
        cover = _clip(cover, P, pc.CT_UNION)
    lw = m * 0.0045
    got = 0
    for _ in range(200):
        if got >= rng.choice([3, 4, 5]):
            break
        x, y, r = rng.uniform(0.05, 0.95) * W, rng.uniform(0.05, 0.95) * H, m * rng.uniform(0.035, 0.05)
        T = _polys([_ell(x, y, r * 1.35, r * 1.35, n=30)])
        if _clip(T, cover, AND):
            continue
        cover = _clip(cover, T, pc.CT_UNION)
        got += 1
        s = rng.choice(["rings", "waves", "rings", "dots"])
        if s == "rings":
            for f in (1.0, 0.76, 0.52, 0.28):
                doc.add("Lines", Shape(polygon(_ell(x, y, r * f, r * f, n=70)[:-1]), stroke=ink, width=lw))
        elif s == "waves":
            for z in range(4):
                doc.add("Lines", Shape(polygon([(x - r + 2 * r * i / 40, y + (z - 1.5) * r * 0.5 + r * 0.14 * math.sin(i / 40 * 4 * math.pi)) for i in range(41)], closed=False), stroke=ink, width=lw))
        else:
            for a in range(-1, 2):
                for b in range(-1, 2):
                    doc.add("Lines", Shape(polygon(_ell(x + a * r * 0.7, y + b * r * 0.7, r * 0.15, r * 0.15, n=24)), fill=ink))
    _dither_layer(doc, "Stipple", W, H, items, rng, max(420, int(760 * W / math.sqrt(W * H))))
    title = "Two Winding Bands Crossing among Geometric Shapes, Grainy Stipple Shading, Risograph Print Look, Mid Century Modern Abstract Background"
    return doc, _out("grain_twist", "Winding Bands with Grain", title, ["Grainy Geometric Print", "Intertwined Ribbon Shapes", "Stipple Shaded Geometry"],
                     "Two broad bands wind around each other; every crossing and shape is shaded with coarse printed grain.",
                     ["grain", "risograph", "stipple", "geometric", "mid century", "intertwined", "print", "texture", "shapes"], [A, B, C, D, ink], paper)


# ---------------------------------------------------------------- big cut-outs
CUTS = [("#F4EAE1", ["#FF584A", "#0A7AE6", "#FFBF00", "#02C288"]), ("#1C2340", ["#FF7A5C", "#FFD166", "#5AD1C4", "#F6EFE4"]), ("#FFE3EC", ["#D7263D", "#1B4D8F", "#F9A825", "#1F8A70"]), ("#E8F1E4", ["#2B5D50", "#F26B4E", "#F3BE4A", "#7A6BC2"]), ("#FFD75A", ["#111318", "#E8432E", "#FFFFFF", "#2A6BE0"])]


def cutout_forms(rng, W, H, pal=None):
    bg, cols = rng.choice(CUTS)
    doc = Doc(W, H, bg)
    doc.layer("Cutouts")
    m = min(W, H)

    def tube(p, q, r0, r1):
        n = 9
        return [_ell(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * i / n, n=30) for i in range(n + 1)]

    def form(kind, s):
        """One cut-out around (0, 0), about 2 s across, as raw pieces and how round its bays are."""
        P = []
        if kind == "comb":                                                   # a bent back with fat fingers
            n = rng.choice([3, 4])
            sp = rng.uniform(1.7, 2.3)
            back = [(-0.5 * s + s * 0.95 * math.cos(math.pi + sp * (z / 14 - 0.5)) + 0.45 * s, s * 0.95 * math.sin(math.pi + sp * (z / 14 - 0.5))) for z in range(15)]
            for a, b in zip(back, back[1:]):
                P += tube(a, b, s * 0.27, s * 0.27)
            for z in range(n):
                a = back[round(14 * z / (n - 1))]
                L = s * rng.uniform(0.95, 1.3)
                t = rng.uniform(-0.18, 0.18) + 0.25 * (z / (n - 1) - 0.5)
                P += tube(a, (a[0] + L * math.cos(t), a[1] + L * math.sin(t)), s * 0.2, s * rng.uniform(0.17, 0.27))
        elif kind == "splat":                                                 # arms of different length
            n = rng.choice([5, 6, 7])
            for z in range(n):
                t = (z + rng.uniform(-0.18, 0.18)) / n * 2 * math.pi
                L = s * rng.uniform(0.6, 1.0)
                P += tube((0, 0), (L * math.cos(t), L * math.sin(t)), s * 0.24, s * rng.uniform(0.17, 0.32))
        elif kind == "scallop":                                               # smooth on one side, scalloped on the other
            n = rng.choice([4, 5])
            for z in range(24):
                a = -1.25 + 2.5 * z / 23
                P += tube((s * 0.55 * math.cos(a) - s * 0.35, s * 1.0 * math.sin(a)), (-s * 0.12, s * 0.95 * math.sin(a)), s * 0.12, s * 0.1)
            for z in range(n):
                y = s * (-0.86 + 1.72 * z / (n - 1))
                P.append(_ell(-s * 0.22, y, s * 0.24, s * 0.21, n=40))
        elif kind == "bean":
            for z in range(13):
                a = rng.uniform(0, 0.0) - 1.1 + 2.2 * z / 12
                P.append(_ell(s * 0.7 * math.cos(a) - s * 0.45, s * 0.75 * math.sin(a), s * (0.32 + 0.06 * math.sin(z)), s * (0.32 + 0.06 * math.sin(z)), n=36))
        elif kind == "leaf":
            for z in range(4):
                y = s * (-0.7 + 0.45 * z)
                P += tube((0, y), (s * 0.55, y - s * 0.32), s * 0.16, s * 0.15) + tube((0, y), (-s * 0.55, y - s * 0.32), s * 0.16, s * 0.15)
            P += tube((0, -s * 0.8), (0, s * 0.95), s * 0.13, s * 0.13)
        else:                                                                # a pebble
            e = rng.uniform(0.7, 1.0)
            P.append([(s * 0.85 * (1 + 0.1 * math.sin(2 * t + 1) + 0.06 * math.sin(3 * t)) * math.cos(t), s * 0.85 * e * (1 + 0.1 * math.sin(2 * t + 1)) * math.sin(t)) for t in (z / 60 * 2 * math.pi for z in range(60))])
        return P
    placed, got = [], []
    cover = []
    gap = m * 0.02
    frame = _polys([_rect(m * 0.04, m * 0.04, W - m * 0.04, H - m * 0.04)])
    area = W * H / (m * m)
    plan = [(k, rng.uniform(0.24, 0.3)) for k in rng.sample(["comb", "splat", "comb", "scallop"], 3)] * max(1, round(area / 1.5)) + [(rng.choice(["scallop", "bean", "leaf", "splat", "pebble", "comb"]), rng.uniform(0.13, 0.2)) for _ in range(int(9 * area))] + \
           [(rng.choice(["pebble", "bean", "bean", "pebble", "splat"]), rng.uniform(0.045, 0.08)) for _ in range(int(22 * area))] + [("pebble", rng.uniform(0.015, 0.025)) for _ in range(int(18 * area))]
    for kind, sz in plan:
        s = sz * m
        base = _union(_ccw(_polys(form(kind, s))))
        base = _off(_off(base, s * 0.07, pc.JT_ROUND), -s * 0.07, pc.JT_ROUND)
        base = [_soften(r, s * 0.16) for r in base if pc.Area(r) > (s * 0.2 * SC) ** 2]                  # no pin holes
        if not base:
            continue
        best = None
        for _ in range(26 if sz > 0.1 else 14):
            t = rng.uniform(0, 6.3)
            x, y = rng.uniform(0.05, 0.95) * W, rng.uniform(0.05, 0.95) * H
            ca, sa = math.cos(t), math.sin(t)
            Q = [[(int(x * SC + a * ca - b * sa), int(y * SC + a * sa + b * ca)) for a, b in r] for r in base]
            if _clip(Q, frame, SUB):
                continue
            if cover and _clip(Q, cover, AND):
                continue
            d = min([math.hypot(x - a, y - b) - r - s for a, b, r, _ in got] or [0])           # sit close to what is there already
            if best is None or d < best[0]:
                best = (d, Q, x, y)
        if not best:
            continue
        _, Q, x, y = best
        near = [c for a, b, r, c in sorted(got, key=lambda g: math.hypot(g[0] - x, g[1] - y) - g[2])[:2]]
        c = _pick(rng, [q for q in cols if kind != "splat" or luminance(q) > 0.03], *near)
        got.append((x, y, s, c))
        placed.append((Q, c))
        G = [r[::max(1, len(r) // 90)] for r in _off(Q, gap, pc.JT_ROUND)]        # thinned out: this one is only a keep-clear zone
        cover = _clip(cover, G, pc.CT_UNION) if cover else G
    for Q, c in placed:
        _put(doc, "Cutouts", Q, c)
    title = "Big Organic Paper Cutouts with Rounded Fingers and Pebbles, Playful Modern Shapes in Flat Primary Colors, Mid Century Style Abstract Background"
    return doc, _out("cutout_forms", "Playful Paper Cutouts", title, ["Organic Cutout Shapes", "Modern Playful Blobs", "Paper Cut Abstract"],
                     "Large rounded cut-outs with fingers, bays and scalloped edges, and small pebbles filling the gaps.",
                     ["cutout", "organic", "paper cut", "shapes", "playful", "mid century", "primary colors", "modern art", "flat"], cols, bg)


# ---------------------------------------------------------------- petals in pure inks
PET = [("#FFFFFF", ["#3399FF", "#FFFF00", "#FF3399"]), ("#FFFFFF", ["#00AEEF", "#FFF200", "#EC008C"]), ("#FFF9EE", ["#FF8A6B", "#6AD8E0", "#FFE45A"]), ("#FFFFFF", ["#7AD7F0", "#FFB3C7", "#FFE066", "#9BE58F"]), ("#FBF7F0", ["#FFB3E0", "#8AE0FF", "#FFE98A"])]


def petal_inks(rng, W, H, pal=None):
    paper, inks = rng.choice(PET)
    doc = Doc(W, H, paper)
    doc.layer("Petals")
    page = _page(W, H)
    m = min(W, H)
    many = max(W, H) / m > 1.5 or rng.random() < 0.35

    def petal(cx, cy, r, t):
        """A soft three- or four-cornered shape: a few corner circles, joined and rounded."""
        k = rng.choice([3, 3, 4])
        K = []
        for z in range(k):
            a = t + (z + rng.uniform(-0.16, 0.16)) / k * 2 * math.pi
            d, c = r * rng.uniform(0.6, 0.86), r * rng.uniform(0.14, 0.36)
            K.append((cx + d * math.cos(a), cy + d * math.sin(a), c))
        from .geoart2 import _hull
        P = _polys([_hull([p for x, y, c in K for p in _ell(x, y, c, c, n=40)[:-1]])])
        return [_soften(q, r * rng.uniform(0.28, 0.4)) for q in _ccw(P)]
    S = []
    if many:
        n = max(9, round(W * H / (m * m) * 10))
        for z in range(n):
            r = m * rng.choice([0.2, 0.26, 0.34])
            S.append((petal(rng.uniform(0.08, 0.92) * W, rng.uniform(0.08, 0.92) * H, r, rng.uniform(0, 6.3)), inks[z % len(inks)]))
    else:
        k = rng.choice([3, 3, 4, 5])
        t = rng.uniform(0, 6.3)
        for z in range(k):
            a = t + z / k * 2 * math.pi
            S.append((petal(W / 2 + m * 0.2 * math.cos(a) * min(1.5, max(1, W / H)), H / 2 + m * 0.2 * math.sin(a) * min(1.5, max(1, H / W)), m * rng.uniform(0.44, 0.52), a + rng.uniform(-0.5, 0.5)), inks[z % len(inks)]))
    looks = ["flat"] * 3 + ["lines", "grad"]
    look = rng.choice(looks)
    # print one ink after another; where they meet, the exact mix of the two
    reg = []
    for P, c in S:
        P = _clip(P, page, AND)
        nxt, rest = [], P
        for Q, d in reg:
            both = _clip(Q, P, AND) if P else []
            if both:
                nxt.append((both, _mul(c, d)))
                nxt.append((_clip(Q, P, SUB), d))
                rest = _clip(rest, Q, SUB) if rest else rest
            else:
                nxt.append((Q, d))
        nxt.append((rest, c))
        reg = [(q, d) for q, d in nxt if q]
    for Q, d in reg:
        if look == "grad":
            xs, ys = [p for r in Q for p, _ in r], [p for r in Q for _, p in r]
            _grad(doc, "Petals", Q, (min(xs) / SC, min(ys) / SC), (max(xs) / SC, max(ys) / SC), _ramp([mix(d, "#FFFFFF", 0.22), d, mix(d, "#1A0A4A", 0.1)], 18))
        else:
            _put(doc, "Petals", Q, d)
        if look == "lines" and d not in inks:
            _put(doc, "Petals", _stripes(Q, math.pi / 4, m * 0.014, 0.35), mix(d, "#FFFFFF", 0.28))
    seal(doc, W, H)
    title = f"{'Many' if many else 'Few Huge'} Soft Petals in Pure Inks Overlapping, Exact Color Mixing Overprint, Clean Transparent Shapes on White, Modern Abstract Background"
    title = title.replace("Few Huge", "Huge")
    return doc, _out("petal_inks", "Overlapping Ink Petals", title, ["Overprint Color Petals", "Transparent Organic Shapes", "CMY Color Mixing Art"],
                     "Big soft petals in clear inks lie over each other and make new colours where they meet.",
                     ["overprint", "transparent", "cmyk", "petals", "color mixing", "organic", "minimal", "clean", "overlap"], inks, paper)


# ---------------------------------------------------------------- folded neon cloth
NFO = [("Spectrum", ["#FF2A2A", "#FF9A1E", "#E8FF3A", "#1EF07A", "#1EE0F0", "#2A5AFF", "#C83AFF"]), ("Aurora", ["#1E5AFF", "#1EC8F0", "#1EF0A0", "#C8FF5A", "#F0FFE0", "#5AA0FF"]), ("Ember", ["#FF1E6A", "#FF4A1E", "#FFB01E", "#FFF0A0", "#FF7AC8", "#A03AFF"]), ("Orchid", ["#5A3AFF", "#C83AFF", "#FF6AD0", "#FFD0F0", "#5AD8FF"])]


def neon_folds(rng, W, H, pal=None):
    name, cols = rng.choice(NFO)
    dark = "#020206"
    doc = Doc(W, H, dark)
    for l in ("Cloth", "Edges"):
        doc.layer(l)
    m = min(W, H)
    ramp = _ramp(cols + cols[::-1][1:-1], 60)
    # one zigzag, repeated: long side, short side, long side ... leaning over the page
    lean = rng.uniform(0.15, 0.4) * rng.choice([1, -1])
    seg = m * rng.uniform(0.17, 0.24)
    a1, a2 = rng.uniform(0.15, 0.35), rng.uniform(1.05, 1.35)
    R = math.hypot(W, H) * 0.75
    Z = [(-R, 0.0)]
    s = 1
    while Z[-1][0] < R:
        x, y = Z[-1]
        a = -a1 if s else a2
        L = seg * (1.0 if s else 0.85)
        Z.append((x + L * math.cos(a), y + L * math.sin(a)))
        s ^= 1
    dr = (Z[-1][1] - Z[0][1]) / (Z[-1][0] - Z[0][0])                              # take out the drift, so the folds stay on the page
    Z = [(x, y - dr * (x + R)) for x, y in Z]
    rows = rng.choice([170, 200, 230])
    step = 2 * R / rows
    per = rng.choice([14, 17, 20])
    kind = [rng.choice(["beads", "beads", "beads", "threads"]) for _ in Z]
    fx, fy, ph, wv = rng.uniform(0.5, 1.1), rng.uniform(0.3, 0.9), rng.random(), rng.uniform(0.15, 0.3)
    ca, sa = math.cos(lean), math.sin(lean)
    T = lambda x, y: (W / 2 + x * ca - y * sa, H / 2 + x * sa + y * ca)
    paths = {}
    by = H * rng.uniform(0.3, 0.7)
    bh = m * rng.uniform(0.045, 0.07) if rng.random() < 0.6 else 0

    def tone(x, y):
        t = (fx * x / W + fy * y / H + ph + wv * math.sin(3 * y / m + 2 * x / m)) % 1.0
        d = 0.5 + 0.5 * math.sin(2.3 * x / m - 3.1 * y / m + ph * 9)                 # slow light and shade over the cloth
        return int(t * 59), min(6, int(d * 1.5 * 7))

    def line(p, q, w, lay="Cloth"):
        if max(p[0], q[0]) < 0 or min(p[0], q[0]) > W or max(p[1], q[1]) < 0 or min(p[1], q[1]) > H:
            return
        t, d = tone((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        P = paths.setdefault((lay, t, d, w), Path())
        P.M(*p)
        P.L(*q)
    for k in range(rows):
        off = -R + k * step
        fold = k % per
        for i in range(len(Z) - 1):
            (x0, y0), (x1, y1) = Z[i], Z[i + 1]
            A, B = T(x0, y0 + off), T(x1, y1 + off)
            L = math.hypot(B[0] - A[0], B[1] - A[1])
            if max(A[0], B[0]) < 0 or min(A[0], B[0]) > W or max(A[1], B[1]) < 0 or min(A[1], B[1]) > H:
                continue
            P = lambda t: (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
            if fold == 0:
                for z in range(4):
                    line(P(z / 4), P((z + 1) / 4), 1, "Edges")
            elif kind[i] == "beads":
                n = max(4, int(L / (step * 1.25)))
                for z in range(n):
                    a = (z + 0.5 * (k % 2)) / n
                    if a + 0.42 / n <= 1:
                        line(P(a + 0.1 / n), P(a + 0.42 / n), 3)
            elif fold % 3 != 0:
                for z in range(6):
                    line(P(z / 6), P((z + 1) / 6), 2)
    for (lay, t, d, w), P in sorted(paths.items(), key=lambda q: (q[0][2], q[0][1])):
        c = ramp[t]
        c = mix(c, "#FFFFFF", 0.45) if w == 1 else mix(c, dark, (0.6, 0.48, 0.36, 0.25, 0.15, 0.07, 0.0)[d])
        doc.add(lay, Shape(P, stroke=c, width=step * {1: 0.3, 2: 0.42, 3: 0.6}[w], cap="round"))
    if bh:                                                                     # the picture tears: a strip of plain bars
        doc.layer("Tear")
        doc.add("Tear", Shape(polygon(_rect(0, by, W, by + bh)), fill=dark))
        x = 0.0
        while x < W:
            w = m * rng.choice([0.003, 0.003, 0.005, 0.009, 0.016])
            if rng.random() < 0.72:
                t, d = tone(x, by)
                doc.add("Tear", Shape(polygon(_rect(x, by, min(W, x + w), by + bh)), fill=mix(ramp[t], "#FFFFFF" if rng.random() < 0.25 else dark, rng.choice([0, 0, 0.35]))))
            x += w + m * rng.choice([0.002, 0.004])
    title = f"Folded Neon Cloth of Glowing Beads and Threads, Zigzag Pleats in {name} Colors on Black, Digital Textile Glitch, Futuristic Abstract Background"
    return doc, _out("neon_folds", "Folded Neon Cloth", title, ["Neon Zigzag Pleats", "Glowing Bead Texture", "Digital Textile Glitch"],
                     "A cloth of glowing beads folds into sharp pleats while its colours drift from fold to fold.",
                     ["neon", "zigzag", "pleats", "beads", "textile", "glitch", "glow", "futuristic", "texture"], cols[:5], dark)


STYLES = {"mask_faces": "Geometric mask faces", "pool_stripes": "Flowing pool stripes", "grain_twist": "Winding bands with grain", "cutout_forms": "Playful paper cutouts", "petal_inks": "Overlapping ink petals", "neon_folds": "Folded neon cloth"}
GENERATORS = {k: globals()[k] for k in STYLES}
