"""The reference head (vsg/sculpt.py) made of something else, for the Underground: built from toy bricks, drawn in dots, engraved, sliced into contours, as a glowing
net or in flat bands of colour. It is a solid: in videos it turns and is drawn anew from every side."""
import math
import random

import numpy as np

from . import anim
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import sculpt as S
from .core import Doc, Path, Shape, circle, mix, polygon
from .ugkit import Ras, ramp, specks

MADE = {"bricks": "Toy bricks", "dots": "Halftone dots", "engraved": "Engraved lines", "slices": "Contour slices", "net": "Glowing net", "bands": "Flat bands of color"}
SEEN = {"quarter": "Three quarters", "front": "From the front", "side": "From the side"}
# (page, skin, hair, glasses, base) for bricks; the drawn ones use (page, dark, light, spot)
TOYS = {"Stone Grey": ("#2B2F3A", "#A9B0BA", "#3A3F4B", "#15171C", "#F2B632"), "Tan": ("#7FB7C9", "#D9A67C", "#3B2A22", "#17181C", "#E4572E"), "Red": ("#F3E3C3", "#D3302F", "#23262E", "#F2C230", "#23262E"),
        "Blue": ("#F4C430", "#2563C9", "#16233F", "#F3F3F0", "#D3302F"), "White": ("#D8433B", "#EDEBE4", "#4A4E57", "#17181C", "#22252D"), "Lime": ("#2A1B3D", "#9BD13C", "#E94F9B", "#1A1424", "#F2C230"), "Sand": ("#40584F", "#E3CE9A", "#6A4A2E", "#1C1F1D", "#C5523A")}
INKED = {"Ink": ("#F1ECE0", "#17181C", "#F1ECE0", "#E4472B"), "Navy": ("#F4E9D2", "#142A5C", "#F4E9D2", "#E9763A"), "Neon": ("#0B0A1A", "#22E3FF", "#FF3FB4", "#F7F36B"), "Acid": ("#0C0D0A", "#C9FF3B", "#4E7A12", "#FFFFFF"),
         "Rust": ("#1C1210", "#FF7A3C", "#7A2A1B", "#FFE0B0"), "Rose": ("#3A0D22", "#FFB3C7", "#D23A6E", "#FFF1E6"), "Mint": ("#E4F3EA", "#14463A", "#8FD3B6", "#F26B4E")}


def _alone(rng, usual=0.2):
    """Only the head, without a neck? Now and then, or as picked. (Takes nothing from the dice, so that all else stays as it was.)"""
    from .underground import _pick
    return {"on": False, "off": True}.get(_pick("ug_neck", "auto"), random.Random(repr(rng.getstate()[1][:4])).random() < usual)


def _head(shape, grown, glasses, brows, thick=0.0, alone=False):
    """(every solid of it, what they are: 0 skin, 1 hair, 2 glasses, 3 beard)"""
    if shape.startswith(("hand", "palm")):                                     # the reference hand in place of the head (vsg/handart.py)
        from .handart import _hand, _off
        f, what, _way = _hand(shape)

        big, low = (1.08, 0.43) if "@" not in shape else {"fist": (1.50, 0.18), "claw": (1.24, 0.30)}.get(shape.split("@")[1].rstrip("-"), (1.16, 0.40))

        def both(p):
            q = (p + np.array([_off(shape), low, 0], np.float32)) / np.float32(big)
            d = f(q) * np.float32(big)
            return np.stack([d, np.where(what(q) > 0, d - np.float32(1e-5), d + np.float32(1e-5))])
        return both, np.array([0, 9 if "*" in shape else 5])
    cut = {"buzz": "buzz", "hair": "swept", "both": "swept"}.get(grown)
    worn = [(1, lambda p, s: S.hair(p, cut, s))] * bool(cut) + [(1, S.brows)] * brows + [(2, lambda p, s: S.shades(p, glasses == "clear", thick))] * bool(glasses) + [(3, S.beard)] * (grown in ("beard", "both"))

    def solids(p):
        skin = S.reference_head(p, shape)
        if alone:
            skin = S.no_neck(p, skin)
        return np.stack([skin] + [q[1](p, skin) for q in worn])

    def nearest(p):
        """solids(p).min(0)"""
        skin = S.reference_head(p, shape)
        q = S.Near(p, S.no_neck(p, skin) if alone else skin)
        if glasses:
            q.shades(glasses == "clear", thick)
        if grown in ("beard", "both"):
            q.beard()
        if cut:
            q.hair(cut)
        if brows:
            q.brows()
        return q.d
    if not shape.startswith("20"):                                             # (the older heads have places of their own)
        solids.nearest = nearest
    return solids, np.array([0] + [q[0] for q in worn])


TILT = math.copysign(0.27, float((S.rx(0.4) @ np.array([0, 1.0, 0]))[2]))
_BUILT = {}                                                                   # the bricks of the last head, for the next frame of its video
CELL, HIGH = 0.0430, 0.0516                                                   # one brick with one stud: how wide, how high


def _build(key, solids, names, brows):
    """Which cells of a grid are filled, with what, which brick each belongs to, and how the surface lies there."""
    if key in _BUILT:
        return _BUILT[key]
    n, top, low = 16, 1.10, -0.90
    x, z = np.arange(-n, n + 1) * CELL, np.arange(-23, 20) * CELL
    y = np.arange(low, top, HIGH)
    P = np.stack(np.meshgrid(x, y, z, indexing="ij"), -1).reshape(-1, 3).astype(np.float32)
    D = np.concatenate([solids(P[i:i + 60000]) for i in range(0, len(P), 60000)], 1)
    d = D.min(0)
    on, what = d < 0.010, names[D.argmin(0)]
    if brows:                                                                 # they are thinner than a brick: the ones in front take their colour
        ax = np.abs(P[:, 0])
        line = 0.146 + 0.050 * np.sin(np.clip((ax - 0.072) / 0.262, 0, 1) * 2.3) - 0.034 * np.clip((ax - 0.072) / 0.262, 0, 1)
        what = np.where((what == 0) & (np.abs(P[:, 1] - line - 0.012) < HIGH / 2) & (ax > 0.06) & (ax < 0.33) & (P[:, 2] > 0.2), 1, what)
    N, near = np.zeros((len(P), 3), np.float32), on & (d > -0.12)
    e = 0.03
    f = S.nearest(solids)
    Q = P[near]
    for i in range(3):
        s = np.zeros(3, np.float32); s[i] = e
        N[near, i] = f(Q + s) - f(Q - s)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    ao = np.zeros(len(P), np.float32)
    ao[near] = np.clip(1 - f(Q + N[near] * 0.20) / 0.20, 0, 1) * 0.6 + np.clip(1 - f(Q + N[near] * 0.09) / 0.09, 0, 1) * 0.4
    sh = (len(x), len(y), len(z))
    i, j, k = np.meshgrid(*[np.arange(q) for q in sh], indexing="ij")
    long = np.where(j % 2 == 0, i + (k % 2) * 2 + j, k + (i % 2) * 2 + j)     # laid in bond: one course runs across, the next from front to back
    size = np.array([4, 2, 3, 4, 2, 4, 3])[j % 7]
    brick = (long // size) * 100000 + np.where(j % 2 == 0, k, i) * 100 + j
    _BUILT.clear()
    _BUILT[key] = out = (x, y, z, on.reshape(sh), what.reshape(sh), brick, N.reshape(*sh, 3), ao.reshape(sh))
    return out


def _bricks(d, W, H, key, solids, names, brows, M, sc, at, cols, lamp):
    x, y, z, on, what, brick, N, ao = _build(key, solids, names, brows)
    page, skin, hair, glass, base = cols
    m = min(W, H) / 2
    T = M                                                                     # from the thing to the eye
    light = np.array([lamp, 0.55, 0.72]); light /= np.linalg.norm(light)
    put = lambda p: (W / 2 + (at[0] + p[0] * sc) * m, H / 2 + (at[1] - p[1] * sc) * m)
    tones = {0: skin, 1: hair, 2: glass, 3: mix(hair, skin, 0.18), 4: base}
    book = {k: ramp([mix(c, "#0A0A18", 0.80), mix(c, "#12101E", 0.42), c, mix(c, "#FFFFFF", 0.50)], 25) for k, c in tones.items()}
    on, what = on.copy(), what.copy()
    X, Z = np.meshgrid(x, z, indexing="ij")                                   # what it stands on
    on &= (np.maximum(np.abs(X), np.abs(Z + 0.15)) < 0.40)[:, None, :] | (y > -0.60)[None, :, None]      # no shoulders
    for j in (0, 1):
        on[:, j, :] = np.maximum(np.abs(X), np.abs(Z + 0.15)) < 0.50 - 0.05 * j
        what[:, j, :] = 4
    pad = np.pad(on, 1)
    F = lambda a, b, c: pad[1 + a:pad.shape[0] - 1 + a, 1 + b:pad.shape[1] - 1 + b, 1 + c:pad.shape[2] - 1 + c]
    h = np.array([CELL / 2, HIGH / 2, CELL / 2])
    items = []
    eye = T[2]                                                                # how much nearer a step along each side brings a thing
    C = np.stack(np.meshgrid(x, y, z, indexing="ij"), -1)
    depth = C @ eye
    smooth = np.clip(N @ (T.T @ light), 0, 1)
    dirs = [(a, s) for a in range(3) for s in (-1, 1) if T[2, a] * s > 1e-3]
    for a, s in dirs:
        step = [0, 0, 0]; step[a] = s
        show = np.argwhere(on & ~F(*step))
        n = T[:, a] * s
        flat = max(0.0, float(n @ light))
        u, v = [(1, 2), (0, 2), (0, 1)][a]
        eu, ev, en = np.zeros(3), np.zeros(3), np.zeros(3)
        eu[u], ev[v], en[a] = h[u], h[v], h[a] * s
        pu, pv, pn = T @ eu, T @ ev, T @ en
        for i, j, k in show:
            q = what[i, j, k]
            g = (0.30 + 0.62 * flat) if q == 4 else (0.13 + 0.36 * flat + 0.52 * smooth[i, j, k]) * (1 - 0.55 * ao[i, j, k])
            g += ((brick[i, j, k] * 7919) % 11 - 5) * 0.006
            items.append((depth[i, j, k], 0, (i, j, k), g, (pu, pv, pn), (a, u, v)))
    up = T @ np.array([0, 1.0, 0])
    if up[2] > 1e-3:
        for i, j, k in np.argwhere(on & ~F(0, 1, 0)):
            q = what[i, j, k]
            g = (0.30 + 0.62 * max(0.0, float(up @ light))) if q == 4 else (0.13 + 0.36 * max(0.0, float(up @ light)) + 0.52 * smooth[i, j, k]) * (1 - 0.55 * ao[i, j, k])
            items.append((depth[i, j, k] + HIGH * eye[1], 1, (i, j, k), g, None, None))
    items.sort(key=lambda t: (t[0], t[1]))
    ang = np.arange(16) * math.tau / 16
    ring = np.stack([np.cos(ang), 0 * ang, np.sin(ang)], 1) * CELL * 0.31 @ T.T
    tall = up * CELL * 0.20
    side = ring @ np.array([tall[0], tall[1], 0]) > 0
    tone = lambda q, g: book[q][int(np.clip(g, 0, 0.999) * 25)]
    thin = m * sc * 0.0035
    for _d, kind, (i, j, k), g, P, ax in items:
        c = T @ C[i, j, k]
        q = int(what[i, j, k])
        if kind == 0:
            pu, pv, pn = P
            col = tone(q, g)
            pts = [put(c + pn + pu * a + pv * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            d.add("Bricks", Shape(polygon(pts), fill=col, stroke=col, width=thin * 0.5))
            seam = Path()
            for e, (a_, b_), axis, s in ((0, (0, 1), ax[2], -1), (1, (1, 2), ax[1], 1), (2, (2, 3), ax[2], 1), (3, (3, 0), ax[1], -1)):
                o = [i, j, k]; o[axis] += s
                inside = all(0 <= o[t] < on.shape[t] for t in range(3))
                if axis == 1 or not (inside and brick[tuple(o)] == brick[i, j, k] and what[tuple(o)] == what[i, j, k] and on[tuple(o)]):
                    seam.M(*pts[a_]).L(*pts[b_])
            if seam.cmds:
                d.add("Bricks", Shape(seam, stroke=tone(q, g * 0.62), width=thin, cap="round"))
        else:
            o = c + T @ np.array([0, HIGH / 2, 0])
            body = [put(o + r + (tall if s else 0)) for r, s in zip(ring, side)]
            d.add("Bricks", Shape(polygon(body), fill=tone(q, g * 0.66)))
            d.add("Bricks", Shape(polygon([put(o + r + tall) for r in ring]), fill=tone(q, min(0.97, g * 1.10 + 0.03))))


def head_forms(rng, W, H, pal=None):
    from .underground import BROWS, GROWN, _all, _dial, _look, _moment, _one, _pick, _pose, _say  # noqa: F401
    made, view = _one(rng, "ug_made", MADE), _one(rng, "ug_view", SEEN)
    grown, worn = _one(rng, "ug_grown", GROWN), rng.random() < 0.4
    glasses = {"on": True, "off": False, "clear": "clear"}.get(_pick("ug_glasses", "on" if worn else "off"), worn)
    brows, shape = _pick("ug_brow", "auto") == "on", _pick("ug_head", "auto")
    shape = shape if shape in S.HEADS else "ultimate"
    alone = made != "bricks" and _alone(rng)                                  # (bricks never have one)
    solids, names = _head(shape, grown, glasses, brows, 0.012 if made == "bricks" else 0.0, alone)
    pose, up = _pose()
    left = rng.choice((-1, 1))
    turn = {"quarter": 0.62, "front": 0.10, "side": 1.42}[view] * left
    grit, wide = _dial("ug_grit"), _dial("lt_weight", 0.3, 2.5)
    live = anim.t() is not None
    M = S.rx(TILT) @ pose @ S.ry(turn) if made == "bricks" else pose @ S.ry(turn) @ S.rx(0.04)      # the eye looks down on the bricks a little: there are the studs
    key = (shape, grown, glasses, brows, alone)
    if made == "bricks":
        name, cols = _look(rng, "ug_c_toy", TOYS)
        bg = cols[0]
        d = Doc(W, H, bg)
        m = min(W, H) / 2
        glow = [mix(bg, "#FFFFFF", 0.05 * i) for i in (1, 2, 3)]
        for r, c in zip((1.02, 0.80, 0.58), glow):
            d.add("Behind", Shape(circle(W / 2, H / 2 - 0.04 * m, m * r * 0.94), fill=c))
        _bricks(d, W, H, key, solids, names, brows, M, 0.90 * min(1.12, 0.9 + 0.1 * wide), (0.0, -0.02 - up), cols, 0.42 * left)
    else:
        name, (bg, ink, second, spot) = _look(rng, "ug_c_form", INKED)
        R = Ras(W, H, 420 if live else 660)
        f = S.nearest(solids)
        size, spot_ = S.stand(R, 0.92, (0.0, 0.0 - up), 0.22 if view == "side" else 0.36, alone)
        o = S.look(f, R, M, size, spot_, light=((0.55 if made == "bands" else 0.0) * left - 0.12, 0.65, 0.62), key=key if live else None)
        w = np.full(o["mask"].shape, -1)
        w[o["mask"]] = names[solids(o["at"][o["mask"]].astype(np.float32)).argmin(0)]
        e, at = R.cells(o["mask"]), o["at"]
        g = np.clip(o["shade"], 0, 1.1)
        g = np.where(w == 1, g * (0.30 + 0.25 * np.sin(np.arctan2(at[..., 0], at[..., 1] + 0.6) * 70)), g)
        g = np.where(w == 3, g * 0.55, g)
        g = np.where(w == 2, 0.06 + 0.9 * (np.abs(at[..., 1] - 0.03 + 0.7 * (at[..., 0] - 0.2 * np.sign(at[..., 0]))) < 0.018) * (at[..., 2] > 0.40), g)
        g = R.blur(np.where(o["mask"], g, 0), 0.004)
        dark = sum(int(bg[i:i + 2], 16) for i in (1, 3, 5)) < 300              # light ink on a dark page draws the light, dark ink the shadow
        much = np.clip((g if dark else 1 - g) * wide ** 0.6, 0, 1)
        d = Doc(W, H, bg)
        if made == "dots":
            c = 0.019 * (1 + 0.5 * (rng.random() < 0.5))
            a = 0.5
            U, V = (R.X * math.cos(a) + R.Y * math.sin(a)) / c, (-R.X * math.sin(a) + R.Y * math.cos(a)) / c
            far = np.hypot(U - np.round(U), V - np.round(V)) * c
            R.put(d, "Dots", np.minimum(c * 0.78 * np.sqrt(np.clip(much - 0.04, 0, 1)) - far, e + 0.004), ink)
        elif made == "engraved":
            c = 0.0165
            run = (R.Y - 0.085 * o["ny"] + 0.05 * o["nx"] * R.X - 0.02 * np.cos(R.X * 4)) / c
            R.put(d, "Lines", np.minimum(c * (0.56 * np.clip(much, 0, 1) - np.abs(run - np.round(run)) + 0.0), e), ink)
            run = (R.X * 0.8 + R.Y * 0.6 - 0.06 * o["nx"]) / c
            R.put(d, "Lines", np.minimum(c * (0.62 * np.clip(much * 1.9 - 1.1, 0, 1) - np.abs(run - np.round(run))), e), ink)
        elif made == "slices":
            z = at @ M[2].astype(np.float32)
            n = 18
            lo, hi = np.percentile(z[o["mask"]], (3, 99.5)) if o["mask"].any() else (0, 1)
            t = R.blur(np.where(o["mask"], (z - lo) / (hi - lo + 1e-6), -0.5), 0.006)
            C = ramp([mix(bg, second, 0.70), second, ink, ink, spot], n)
            run = R.blur(np.maximum(np.hypot(*np.gradient(t)), 1e-5), 0.006) / R.u      # so that the edges are lines of one width, however steep it is
            R.put(d, "Slices", e, C[0])
            for i in range(1, n):
                q = np.clip((t - i / n) / run, -1, 1)
                R.put(d, "Slices", np.minimum(q + 0.0042 * wide, e), mix(C[i], "#000000" if not dark else bg, 0.80))
                R.put(d, "Slices", np.minimum(q, e), C[i])
        elif made == "net":
            a = np.arctan2(at[..., 0], at[..., 2] + 0.15) / math.tau * 46
            b = at[..., 1] / 0.047
            slope = lambda F: np.maximum(np.hypot(*np.gradient(F)), 1e-4)
            line = lambda F, k: (k * 0.5 - np.abs(F - np.round(F)) / np.minimum(slope(np.where(np.abs(F - np.round(F)) < 0.49, F, F)), 0.6)) * R.u
            R.put(d, "Glow", e, mix(bg, second, 0.10))
            for lv, k in ((0.35, 0.18), (0.62, 0.30), (0.85, 0.48)):
                R.put(d, "Glow", np.minimum(g - lv, e), mix(bg, second, k))
            on = np.maximum(line(a, 2.0 * wide), line(b, 2.0 * wide))
            R.put(d, "Net", np.minimum(on, e), ink)
            R.put(d, "Net", np.minimum(np.minimum(on, (g - 0.72) * 0.05), e), spot)
        else:
            n = 6
            C = ramp([mix(bg, second, 0.22), second, ink, spot] if dark else [ink, mix(ink, spot, 0.65), spot, second], n)
            t = R.blur(g, 0.012)
            R.put(d, "Bands", e, C[0], True)
            for i in range(1, n):
                R.put(d, "Bands", np.minimum(t - i / n * 0.92, e), C[i], True)
        if grit > 0.04 and not live:
            specks(d, R, rng, grit, 0.35)
    if live:
        _moment(d)
    called = {"bricks": "Built From Toy Bricks", "dots": "In Halftone Dots", "engraved": "Engraved In Lines", "slices": "In Contour Slices", "net": "As A Glowing Wire Net", "bands": "In Flat Pop Art Colors"}[made]
    title = f"3D Head {called}, {'Man With Glasses' if glasses == 'clear' else 'Man With Sunglasses' if glasses else 'Male Portrait Bust'} in {name}, Modern Sculpture Style Poster Graphic, Underground Street Art Print"
    tags = {"bricks": ["toy bricks", "building blocks", "plastic bricks", "studs"], "dots": ["halftone", "dots", "pop art"], "engraved": ["engraving", "lines", "etching"], "slices": ["contour", "topographic", "layers"], "net": ["wireframe", "mesh", "neon"], "bands": ["pop art", "posterized", "flat"]}[made]
    return d, _say("head_forms", f"Head {called}", title, [f"Head {called}", "3D Portrait Bust", "Sculpture Poster Art"], "The same modelled head, made of something else every time.",
                   tags + ["head", "face", "portrait", "bust", "sculpture", "3d", "man", "poster", "street art"], [c for c in (cols[1:] if made == "bricks" else (ink, second, spot))][:4], bg)
