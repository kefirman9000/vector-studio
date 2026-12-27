"""Bodies of light (own designs):
  split_solids - globes and cubes covered in stripes, waves and bricks, seen three times in red, green and blue that add up to white
  brush_loops  - a thick loop swept by hundreds of fine strands of colour, lit from the side
  light_garden - mushrooms and flowers with a lamp inside
  torn_sun     - a sun that tears off sideways in streaks"""
import math

import numpy as np

from . import anim, params
from .core import Doc, Shape, hex_to_rgb, polygon, rgb_to_hex
from .geoart import _out
from .overprint import SC, _regions, _to_path

TAU = math.tau


def _spin(ax, ay, az):
    ca, sa, cb, sb, cc, sc = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    return np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1.0]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])


def _want(dark):
    w = params.get().background
    return "#FFFFFF" if w == "white" else "#F4F1EA" if w == "light" else dark


# ---------------------------------------------------------------- split light
def _edge(u0, v0, u1, v1, k):
    """Round a cell, with k points on every side."""
    f = np.linspace(0, 1, k, endpoint=False)
    o = np.ones(k)
    return np.concatenate([u0 + (u1 - u0) * f, u1 * o, u1 + (u0 - u1) * f, u0 * o]), np.concatenate([v0 * o, v0 + (v1 - v0) * f, v1 * o, v1 + (v0 - v1) * f])


def _skin(rng, kind, few=False):
    """Cells on a globe: arrays of (turn 0..TAU, height -1..1 as an angle)."""
    ch = rng.choice
    out = []
    H = math.pi / 2
    if kind == "steps":                                                       # bands from pole to pole, every step moved on
        n, r = ch([12, 16, 20]), ch([9, 13, 17])
        k = ch([0.25, 0.5, 0.33, 0.12])
        for j in range(r):
            for i in range(n):
                a = TAU * (i + j * k) / n
                out.append(_edge(a, -H + math.pi * j / r, a + TAU / n * 0.5, -H + math.pi * (j + 1) / r, 6))
    elif kind == "waves":
        n, w, amp = ch([18, 24, 30]), ch([3, 4, 6]), rng.uniform(0.10, 0.26)
        for i in range(n):
            for z in range(24):
                v = np.linspace(-H + math.pi * z / 24, -H + math.pi * (z + 1) / 24 + 0.002, 6)
                a = TAU * i / n + amp * np.sin(v * w * 2)
                d = TAU / n * 0.5
                out.append((np.concatenate([a, (a + d)[::-1]]), np.concatenate([v, v[::-1]])))
    elif kind == "twist":
        n, w = ch([8, 10, 14]), ch([1.6, 2.4, 3.2]) * ch([-1, 1])
        for i in range(n):
            for z in range(24):
                v = np.linspace(-H + math.pi * z / 24, -H + math.pi * (z + 1) / 24 + 0.002, 6)
                a = TAU * i / n + w * np.sin(v)
                d = TAU / n * 0.5
                out.append((np.concatenate([a, (a + d)[::-1]]), np.concatenate([v, v[::-1]])))
    elif kind == "rings":                                                     # hoops, cut and pushed along
        r, n = ch([14, 18, 22]), ch([4, 6, 8])
        m_ = 24 // n
        for j in range(r):
            for i in range(n):
                a = TAU * i / n
                q = (i % 2) * 0.5
                lo, hi = -H + math.pi * (j + q) / r, -H + math.pi * (j + q + 0.5) / r
                if hi <= H:
                    out += [_edge(a + TAU / n * z / m_, lo, a + TAU / n * (z + 1) / m_ + 0.002, hi, 5) for z in range(m_)]
    elif kind == "bricks":                                                    # short dashes that run round
        r = ch([22, 28]) if not few else 15
        for j in range(r):
            lo = -H + math.pi * (j + 0.10) / r
            n = max(4, round((26 if not few else 15) * math.cos(-H + math.pi * (j + 0.5) / r)))
            for i in range(n):
                a = TAU * (i + 0.37 * (j * 7 % 5)) / n
                out.append(_edge(a, lo, a + TAU / n * (0.25 + 0.55 * ((i * 5 + j * 3) % 7) / 6), lo + math.pi * 0.72 / r, 5))
    elif kind == "checks":
        n, r = (ch([16, 20, 24]), ch([12, 14, 18])) if not few else (14, 10)
        for j in range(r):
            for i in range(n):
                if (i + j) % 2:
                    out.append(_edge(TAU * i / n, -H + math.pi * j / r, TAU * (i + 1) / n, -H + math.pi * (j + 1) / r, 5))
    else:                                                                     # dots
        r = ch([18, 22]) if not few else 13
        for j in range(r):
            v = -H + math.pi * (j + 0.5) / r
            n = max(1, round(2.0 * r * math.cos(v)))
            q = math.pi / r * 0.31
            for i in range(n):
                w = TAU * np.arange(18) / 18
                out.append((TAU * i / n + (j % 2) * math.pi / n + q * np.cos(w) / max(0.12, math.cos(v)), v + q * np.sin(w)))
    return out


def _globe(cells, R, turn, bulge=0.0):
    """The cells that are in front, on the page (radius 1)."""
    out = []
    for a, v in cells:
        a = a + turn
        P = np.stack([np.cos(v) * np.cos(a), np.sin(v), np.cos(v) * np.sin(a)], 1) @ R.T
        z = P[:, 2]
        if (z <= 0).all():
            continue
        xy = P[:, :2].copy()
        back = z < 0
        if back.any():                                                        # what goes behind lies on the rim
            xy[back] /= np.maximum(np.hypot(xy[back, 0], xy[back, 1]), 1e-6)[:, None]
        out.append(xy)
    return out


def _box_skin(rng, kind, few=False):
    """Cells in a square -1..1 for one side of a cube (with a number that says which side)."""
    ch = rng.choice
    sq = lambda x0, y0, x1, y1: np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
    if kind == "tunnel":                                                      # frames in frames
        n = ch([7, 9, 11])
        out = []
        for i in range(0, n, 1):
            a, b = 1 - i / n, 1 - (i + 0.5) / n
            out += [sq(-a, -a, a, -b), sq(-a, b, a, a), sq(-a, -b, -b, b), sq(b, -b, a, b)]
        return [out] * 6
    if kind == "deep":                                                        # stripes that get narrower towards a corner, checks above and below
        n = ch([12, 16]) if not few else 10
        x = -1 + 2 * (np.linspace(0, 1, n + 1) ** 2.2)
        st = [sq(x[i], -1, x[i + 1], 1) for i in range(0, n, 2)]
        cc = [sq(x[i], x[j], x[i + 1], x[j + 1]) for i in range(n) for j in range(n) if (i + j) % 2 == 0]
        return [st, st, cc, cc, st, st]
    if kind == "weave":                                                       # stripes that run another way on every side
        n = ch([12, 16, 20]) if not few else 10
        a = [sq(-1 + 2 * i / n, -1, -1 + 2 * (i + 0.5) / n, 1) for i in range(n)]
        b = [q[:, ::-1][::-1] for q in a]
        k = ch([4, 6, 8])
        c = [sq(-1 + 2 * (i + (j % 2) * 0.5) / n, -1 + 2 * j / k, -1 + 2 * (i + (j % 2) * 0.5 + 0.5) / n, -1 + 2 * (j + 1) / k) for i in range(n) for j in range(k)]
        return [a, a, c, c, b, b] if rng.random() < 0.5 else [c, c, b, b, a, a]
    if kind == "arcs":                                                        # quarter hoops round a corner
        n = ch([9, 12])
        out = []
        for i in range(math.ceil(n * 1.42)):                                  # past the far corners the hoops are cut by the sides
            r0, r1 = 2.0 * i / n, min(2.0 * (i + 0.5) / n, 2.82)
            if r0 >= 2.8:
                break
            arc = lambda q: [(min(2.0, q * math.cos(w)), min(2.0, q * math.sin(w))) for w in np.linspace(math.acos(min(1, 2 / max(q, 1e-9))), math.asin(min(1, 2 / max(q, 1e-9))), 30)]
            a, b = arc(r1), arc(r0)
            out.append(np.array(a + b[::-1]) - 1)
        return [out] * 6
    n = ch([7, 9, 11])                                                        # checks
    out = [sq(-1 + 2 * i / n, -1 + 2 * j / n, -1 + 2 * (i + 1) / n, -1 + 2 * (j + 1) / n) for i in range(n) for j in range(n) if (i + j) % 2 == 0]
    return [out] * 6


SIDES = [(np.array([0, 0, 1.0]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])), (np.array([0, 0, -1.0]), np.array([-1.0, 0, 0]), np.array([0, 1.0, 0])),
         (np.array([0, 1.0, 0]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0])), (np.array([0, -1.0, 0]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0])),
         (np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), np.array([0, 1.0, 0])), (np.array([-1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, 1.0, 0]))]


def _box(sides, R, size=0.60, far=5.0):
    out = []
    for (n, a, b), cells in zip(SIDES, sides):
        m = R @ n
        if m @ (np.array([0, 0, far]) - m * size) <= 0.0:                     # it looks away
            continue
        for q in cells:
            P = (n + q[:, :1] * a + q[:, 1:] * b) @ R.T * size
            f = far / (far - P[:, 2])
            out.append(P[:, :2] * f[:, None])
    return out


def _nest(R0, step, n, w, far=4.0):
    """Wire cubes in one another, every one turned a little more: bars as thin plates."""
    out = []
    V = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    E = [(i, j) for i in range(8) for j in range(i + 1, 8) if (V[i] != V[j]).sum() == 1]
    for q in range(n):
        s = 0.60 * (1 - q / n) ** 0.9
        P = V @ (R0 @ _spin(*(step * q))).T * s
        P = P[:, :2] * (far / (far - P[:, 2]))[:, None]
        for i, j in E:
            d = P[j] - P[i]
            L = np.hypot(*d)
            if L < 1e-6:
                continue
            d = d / L * w * (0.5 + 0.5 * s / 0.6)
            o = np.array([-d[1], d[0]])
            out.append(np.array([P[i] - d + o, P[j] + d + o, P[j] + d - o, P[i] - d - o]))
    return out


def split_solids(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    t = anim.t() or 0.0
    want = params.get().background
    ink = want in ("white", "light")                                          # on paper the three are inks and add up to black
    bg = _want("#000000")
    LIGHT = {"RGB": ("#FF0000", "#00FF00", "#0000FF"), "Gold": ("#FF2A00", "#E08A00", "#20457F"), "Neon": ("#FF0A8A", "#00C85A", "#0A35FF"), "Aqua": ("#D01A60", "#20A5A0", "#0F40FF")}
    nm = ch(["RGB", "RGB", "RGB", "RGB", "Gold", "Neon", "Aqua"]) if not ink else "Ink"
    add = LIGHT.get(nm)
    L = max(W, H) / m
    look = ch(["one", "one", "one", "grid", "grid", "world"]) if L < 1.4 else ch(["row", "row", "grid", "world"])
    if look == "one":
        spots = [(W / 2, H / 2, 0.45 * m)]
    elif look == "world":                                                     # larger than the page
        q = ch([-1, 1])
        spots = [(W / 2 + (0.10 * W if W > H else 0) * q, H / 2 + (0.08 * H if H > W else 0) * q, 0.62 * m)]
        if L > 1.4:
            spots.append((W / 2 - 0.36 * W * q, H * 0.5 + 0.28 * m * ch([-1, 1]), 0.17 * m) if W > H else (W * 0.5 + 0.26 * m * ch([-1, 1]), H / 2 - 0.38 * H * q, 0.17 * m))
    else:
        a = 2 if look == "row" and L >= 1.4 else 1 if look == "row" else ch([2, 3])
        nx, ny = (max(1, round(a * W / m)), a) if W >= H else (a, max(1, round(a * H / m)))
        if look == "row":
            nx, ny = (max(2, round(W / m * 1.0 + 0.2)), 1) if W >= H else (1, max(2, round(H / m + 0.2)))
        c = min(W / (nx + 0.10), H / (ny + 0.10))
        spots = [(W / 2 + (i - (nx - 1) / 2) * c, H / 2 + (j - (ny - 1) / 2) * c, c * 0.45) for j in range(ny) for i in range(nx)]
    plates = [[], [], []]
    what = ch(["globe", "globe", "box", "mix", "mix"])
    skins = ["steps", "waves", "twist", "rings", "bricks", "checks", "dots"]
    boxes = ["tunnel", "deep", "weave", "arcs", "checks", "nest", "nest"]
    rng.shuffle(skins)
    rng.shuffle(boxes)
    lag = v(0.045, 0.10)
    seen = set()
    turn_k = max(1, round(anim.per_loop(11.0))) if anim.t() is not None else 1
    for z, (cx, cy, r) in enumerate(spots):
        ball = what == "globe" or what == "mix" and z % 2 == 0
        way = ch([-1, 1])
        tilt = (v(-0.6, 0.6), 0.0, v(-0.7, 0.7))
        go = TAU * t * turn_k * way
        a0 = v(0, TAU)
        gap = lag * ch([0.7, 1, 1.3]) * (1.0 if look != "world" else 0.8)
        if ball:
            kd = skins[z % len(skins)]
            seen.add("globe")
            cells = _skin(rng, kd, len(spots) > 4)
            wob = 0.10 * math.sin(TAU * t + a0)
            for k in range(3):
                q = (k - 1) * gap
                R_ = _spin(tilt[0] + q * 0.5 + wob, 0, tilt[2] + q * 0.35)
                plates[k] += [np.stack([cx + p[:, 0] * r, cy + p[:, 1] * r], 1) for p in _globe(cells, R_, a0 + go + q)]
        else:
            kd = boxes[z % len(boxes)]
            seen.add("cube")
            f = 1.03 * r
            if kd == "nest":
                n, step = ch([5, 7, 9]), np.array([v(-0.07, 0.07), v(0.05, 0.13) * ch([-1, 1]), v(-0.05, 0.05)]) * (1 + 0.9 * math.sin(TAU * t))
                for k in range(3):
                    q = (k - 1) * gap * 0.8
                    plates[k] += [np.stack([cx + p[:, 0] * f, cy + p[:, 1] * f], 1) for p in _nest(_spin(0.55 + q * 0.6, 0.6 + go + q, 0), step, n, 0.012)]
            else:
                sides = _box_skin(rng, kd, len(spots) > 4)
                for k in range(3):
                    q = (k - 1) * gap * 0.8
                    plates[k] += [np.stack([cx + p[:, 0] * f, cy + p[:, 1] * f], 1) for p in _box(sides, _spin(0.55 + 0.10 * math.sin(TAU * t) + q * 0.6, a0 + go + q, 0.12 * math.sin(TAU * t + 1) + q * 0.4))]
    import pyclipper as pc
    P = []
    for k in range(3):
        c = pc.Pyclipper()
        for q in plates[k]:
            i = np.round(q * SC).astype(np.int64).tolist()
            if len(i) > 2 and abs(pc.Area(i)) > 4:
                c.AddPath(i if pc.Area(i) > 0 else i[::-1], pc.PT_SUBJECT, True) if len({tuple(a) for a in i}) > 2 else None
        P.append(c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO))
    doc = Doc(W, H, bg)
    doc.layer("Light")
    CMY = ("#00AEEF", "#EC008C", "#FFE600")
    for mask, polys in sorted(_regions(W, H, P).items()):
        if not mask or not polys:
            continue
        on = [k for k in range(3) if (mask >> k) & 1]
        if ink:
            rgb = [255, 255, 255]
            for k in on:
                rgb = [a * b / 255 for a, b in zip(rgb, hex_to_rgb(CMY[k]))]
        else:
            rgb = [0, 0, 0]
            for k in on:
                rgb = [min(255, a + b) for a, b in zip(rgb, hex_to_rgb(add[k]))]
        doc.add("Light", Shape(_to_path(polys), fill=rgb_to_hex(tuple(int(a) for a in rgb)), evenodd=True))
    a = "Globes And Cubes" if len(seen) > 1 else ("Globe" if "globe" in seen else "Cube") + ("s" if len(spots) > 1 else "")
    tail = "CMY Overprint On White" if ink else "Red Green Blue Light Split On Black"
    inf = _out("split_solids", f"Split {a}", f"Striped 3D {a}, {tail}, Chromatic Aberration Op Art, Retro Digital Glitch Geometry", [f"Op Art {a} In Split Light", f"3D {a} With Color Fringes", f"Striped {a}, RGB Glitch"], "Striped bodies seen three times, in three colors that add up.",
               ["rgb", "chromatic aberration", "op art", "3d", "sphere" if "globe" in seen else "cube", "stripes", "glitch", "retro", "spectrum", "optical", "geometry", "digital", "color fringe", "prism"], ["#FF0000", "#00FF00", "#0000FF"], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- lit surfaces
def _rgb(c):
    return np.array(hex_to_rgb(c), float)


def _ramp(cols, x):
    """Colours along a closed row of colours, x in turns. -> (..., 3)"""
    C = np.array([_rgb(c) for c in cols])
    x = np.mod(x, 1.0) * len(C)
    i = np.floor(x).astype(int) % len(C)
    f = (x - np.floor(x))[..., None]
    f = f * f * (3 - 2 * f)
    return C[i] * (1 - f) + C[(i + 1) % len(C)] * f


def _normals(P):
    a = np.gradient(P, axis=0)
    b = np.gradient(P, axis=1)
    N = np.cross(a, b)
    return N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)


def _mesh(doc, layer, sheets, cx, cy, s, m, far=6.0, step=2.6, thick=0.05):
    """Sheets [(points i x j x 3, colours (i-1) x (j-1) x 3)], far things first. x right, y down, z to the eye. Every strand (one j) is laid in
    pieces that end where its colour has moved by a shade nobody sees (step): no tiles show."""
    todo = []
    W, H = doc.width, doc.height
    cell = m / 210                                                            # what is hidden behind something else is left out
    gx, gy = int(W / cell) + 3, int(H / cell) + 3
    top = np.full(gx * gy, -1e9)
    flat = []
    for P, _c in sheets:
        f = far / (far - P[..., 2])
        i, j = np.clip((cx + P[..., 0] * f * s) / cell + 1, 0, gx - 1).astype(int), np.clip((cy + P[..., 1] * f * s) / cell + 1, 0, gy - 1).astype(int)
        flat.append(i * gy + j)
        np.maximum.at(top, flat[-1].ravel(), P[..., 2].ravel())
    eps = 0.00035 * m
    top = top.reshape(gx, gy)                                                 # only what is behind something on every side of it, too
    for ax in (0, 1):
        top = np.minimum.reduce([np.roll(top, q, ax) for q in (-2, -1, 0, 1, 2)])
    top = top.ravel()
    for (P, col), at in zip(sheets, flat):
        f = far / (far - P[..., 2])
        XY = np.stack([cx + P[..., 0] * f * s, cy + P[..., 1] * f * s], -1)
        ni, nj = col.shape[:2]
        A, B = XY[:, :-1], XY[:, 1:]
        d = B - A
        d = d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-6) * eps
        A, B = A - d, B + d                                                   # neighbours overlap a little: no seams
        T = np.gradient((A + B) / 2, axis=0)
        T = T / np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-6) * eps
        z = (P[:-1, :-1, 2] + P[1:, 1:, 2]) / 2
        most = max(3, ni // 80)
        out = (np.maximum(A[..., 0], B[..., 0]) < 0) | (np.minimum(A[..., 0], B[..., 0]) > W) | (np.maximum(A[..., 1], B[..., 1]) < 0) | (np.minimum(A[..., 1], B[..., 1]) > H)
        out = out[:-1] & out[1:]
        gone = P[..., 2] < top[at] - thick
        out |= gone[:-1, :-1] & gone[1:, :-1] & gone[:-1, 1:] & gone[1:, 1:]
        C = np.clip(col, 0, 255)
        big = np.abs(np.diff(C, axis=0)).max(-1)                              # how far the colour moves from tile to tile
        for q in range(nj):
            i0, run, b = 0, step * (q * 0.618 % 1.0), big[:, q].tolist()      # every strand begins somewhere else: no pattern of ends
            z0 = int(most * (q * 0.382 % 1.0))
            for i in range(1, ni + 1):
                if i < ni:
                    run += b[i - 1]
                    if run < step and (i + z0) % most:
                        continue
                if not out[i0:i, q].all():
                    c = C[i0:i, q].mean(0)
                    todo.append((float(z[i0:i, q].mean()), A[i0:i + 1, q], B[i0:i + 1, q], T[i0, q], T[i, q], c))
                i0, run = i, 0.0
    todo.sort(key=lambda a: a[0])
    for _z, a, b, t0, t1, c in todo:
        if len(a) > 4:                                                        # half the points do
            k = list(range(0, len(a) - 1, 2)) + [len(a) - 1]
            a, b = a[k], b[k]
        else:
            a, b = a.copy(), b.copy()
        a[0] -= t0
        b[0] -= t0
        a[-1] += t1
        b[-1] += t1
        doc.add(layer, Shape(polygon([(round(x, 1), round(y, 1)) for x, y in np.concatenate([a, b[::-1]]).tolist()]), fill="#%02X%02X%02X" % tuple(int(round(x)) for x in c)))


def _halo(doc, layer, bg, x, y, r, c0, c1, k, squash=0.85, tilt=0.0):
    """One soft light behind everything: its colour goes from c0 (outside) to c1 (inside), in steps too small to see."""
    base = _rgb(bg)
    A, B = _rgb(c0), _rgb(c1)
    n = int(max(12, 255 * k * 1.3))
    ca, sa = math.cos(tilt), math.sin(tilt)
    ring = [(math.cos(TAU * a / 90), math.sin(TAU * a / 90) * squash) for a in range(90)]
    ring = [(u * ca - w * sa, u * sa + w * ca) for u, w in ring]
    last = None
    for i in range(1, n + 1):
        f = i / n                                                             # brightness 0..1 of the light
        q = r * math.sqrt(max(0.0, -math.log(f * 0.985 + 0.008)) / 4.9)
        col = base + (A * (1 - f) + B * f - base) * (f * k)
        c = "#%02X%02X%02X" % tuple(int(round(z)) for z in np.clip(col, 0, 255))
        if c != last and q > 1:
            doc.add(layer, Shape(polygon([(x + q * u, y + q * w) for u, w in ring]), fill=c))
        last = c


STRANDS = [("Sunset", ["#FF7A2A", "#FFC89A", "#FF4A7A", "#B84AFF", "#2A3AA8", "#4AC8FF", "#FFE0C8"]), ("Lagoon", ["#0FB8C8", "#E8F8F0", "#FF8A4A", "#FFD08A", "#0A5A78", "#5AE0C0", "#28305A"]), ("Candy", ["#FF5AA8", "#FFD0E8", "#8A6AFF", "#4AD0FF", "#FFF0D8", "#FF8A5A", "#C03AE0"]),
           ("Chrome Fire", ["#1A2238", "#E8F0FF", "#FF5A1F", "#FFC04A", "#3A5A8A", "#101420", "#FF2A5A"]), ("Rainbow", ["#FF3A3A", "#FFA02A", "#FFE84A", "#3AE07A", "#2AB8FF", "#5A4AFF", "#FF4AD0"]), ("Peacock", ["#0A8A7A", "#4AFFC8", "#1A3AC8", "#8A4AFF", "#0A2A4A", "#FFD84A", "#1AB8E8"])]


def _frame(T):
    """A direction across a closed line that turns as little as it can and comes back to where it began."""
    U = np.zeros_like(T)
    q = np.array([0.0, 0.25, 1.0])
    U[0] = q - T[0] * (T[0] @ q)
    U[0] /= np.linalg.norm(U[0])
    for i in range(1, len(T)):
        u = U[i - 1] - T[i] * (T[i] @ U[i - 1])
        U[i] = u / np.linalg.norm(u)
    B = np.cross(T, U)
    off = math.atan2(U[-1] @ B[0], U[-1] @ U[0])
    w = -off * np.linspace(0, 1, len(T))
    return U * np.cos(w)[:, None] + B * np.sin(w)[:, None]


def brush_loops(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    t = anim.t() or 0.0
    nm, C = ch(STRANDS)
    want = params.get().background
    light = want in ("white", "light") or (want not in ("dark", "black") and rng.random() < 0.30)
    bg = _want(ch(["#D9DBDF", "#E6E2DC", "#CFD4DA"]) if light else ch(["#050409", "#07060F", "#04070C"]))
    kind = ch(["knot", "coil", "ring", "eight", "shell"])
    ni, nj = (640, 280) if anim.t() is None else (560, 250)
    s = np.linspace(0, TAU, ni)[:, None]
    a = np.linspace(0, 1, nj)[None, :]
    p1, p2 = v(0, TAU), v(0, TAU)
    tw = ch([1, 1, 2]) * ch([-1, 1])
    if kind == "ring":
        c = np.stack([np.cos(s), np.sin(s), 0.35 * np.sin(s + p1)], -1)
        r = 0.42 + 0.16 * np.sin(s + p2)
    elif kind == "eight":
        c = np.stack([1.25 * np.sin(s), 0.85 * np.sin(2 * s), 0.55 * np.cos(s)], -1)
        r = 0.34 + 0.10 * np.sin(s + p2)
    elif kind == "knot":
        c = np.stack([(np.sin(s) + 2 * np.sin(2 * s)) * 0.42, (np.cos(s) - 2 * np.cos(2 * s)) * 0.42, -np.sin(3 * s) * 0.55], -1)
        r = 0.27 + 0.06 * np.sin(s * 2 + p2)
    elif kind == "coil":
        c = np.stack([np.cos(2 * s) * (0.82 + 0.30 * np.cos(s)), np.sin(2 * s) * (0.82 + 0.30 * np.cos(s)), 0.75 * np.sin(s)], -1)
        r = 0.27 + 0.10 * np.cos(s + p2)
    else:                                                                     # it winds in on itself: wide outside, thin inside
        q = 0.62 + 0.52 * np.cos(s)
        c = np.stack([q * np.cos(s + 0.9 * np.sin(s)), q * np.sin(s + 0.9 * np.sin(s)), 0.7 * np.sin(s)], -1)
        r = 0.44 + 0.22 * np.cos(s)
    c = c[:, 0]
    T = np.roll(c[:-1], -1, 0) - np.roll(c[:-1], 1, 0)
    T = np.concatenate([T, T[:1]])
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    d1 = np.gradient(c, axis=0)                                               # where it bends hard it is thinner: it does not fold into itself
    d2 = np.gradient(d1, axis=0)
    d1[0] = d1[-1] = (d1[1] + d1[-2]) / 2
    d2[:2] = d2[-2:] = (d2[2] + d2[-3]) / 2
    bend = np.linalg.norm(np.cross(d1, d2), axis=1) / np.maximum(np.linalg.norm(d1, axis=1), 1e-9) ** 3
    k = np.fft.fftfreq(ni - 1, 1 / (ni - 1))
    cap = (np.minimum(r[:, 0] if r.ndim > 1 else r, 0.62 / np.maximum(bend, 1e-6)))[:-1]
    cap = np.real(np.fft.ifft(np.fft.fft(cap) * np.exp(-(k / 9.0) ** 2)))
    r = np.append(cap, cap[0])[:, None]
    U = _frame(T)
    B = np.cross(T, U)
    open_ = ch([0.62, 0.72, 0.85, 1.0])                                       # how far round the strands go: often it is an open channel
    ph = p1 + tw * s + TAU * open_ * a
    fold = 1 + 0.10 * np.sin(3 * TAU * a + 2 * s + p2)
    P = c[:, None] + (r * fold)[..., None] * (np.cos(ph)[..., None] * U[:, None] + np.sin(ph)[..., None] * B[:, None])
    turn = TAU * t * anim.per_loop(16.0) if anim.t() is not None else 0.0
    R = _spin(v(-0.6, 0.6), v(0, TAU) + turn, v(-0.5, 0.5))
    P = P @ R.T
    N = _normals(P)
    N = np.where(N[..., 2:] < 0, -N, N)                                       # both sides are lit
    N = (N[:-1, :-1] + N[1:, 1:]) / 2
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    st = np.random.default_rng(rng.getrandbits(32))
    soft = lambda w: np.convolve(np.pad(st.normal(0, 1, nj - 1), 50, mode="wrap"), np.exp(-(np.arange(-50, 51) / w) ** 2), "same")[50:-50] / math.sqrt(w * 1.2533)
    k_ = nj / 280                                                             # (the same strands, however many pieces they are made of)
    fine = 0.30 * soft(3 * k_) + 0.55 * soft(8 * k_) + 0.65 * soft(18 * k_)
    sm = (s[:-1] + s[1:]) / 2
    am = (a[:, :-1] + a[:, 1:]) / 2
    hue = np.sin(math.pi * am) * 0.55 + 0.10 * np.sin(sm + p1) + 0.10 * np.sin(2 * sm + 5 * am + p2) + 0.014 * fine + v(0, 1) + t
    col = _ramp(C, hue)
    Ld = np.array([-0.55, -0.65, 0.55])
    Ld /= np.linalg.norm(Ld)
    dif = np.clip(N @ Ld, 0, 1)
    hv = Ld + np.array([0, 0, 1.0])
    hv /= np.linalg.norm(hv)
    grain = 1 + 0.10 * fine[None, :] * (0.6 + 0.4 * np.sin(sm * 3 + np.arange(nj - 1)[None] * 0.7))
    spec = np.clip(N @ hv, 0, 1) ** 26 * (0.75 + 0.25 * np.sin(fine * 2))
    rim = (1 - np.clip(N[..., 2], 0, 1)) ** 2.4
    z = (P[:-1, :-1, 2] + P[1:, 1:, 2]) / 2
    deep = np.clip((z - z.min()) / (z.max() - z.min()), 0, 1)
    lum = ((0.34 if light else 0.13) + 0.95 * dif) * (0.45 + 0.62 * deep) * grain
    out = col * lum[..., None] + 255 * 0.55 * np.clip(spec, 0, 1)[..., None] + _ramp(C, hue + 0.3) * (0.55 * rim * (0.4 + 0.6 * deep))[..., None] * (0.5 if light else 1.0)
    xy = np.abs(P[..., :2]).reshape(-1, 2)
    size = 0.46 * m / max(np.quantile(np.hypot(xy[:, 0], xy[:, 1]), 0.995), 0.5)
    far_ = max(W, H) / m
    grow = ch([1.0, 1.3, 1.5, 1.8]) if far_ > 1.3 else ch([1.0, 1.0, 1.0, 1.25])      # sometimes it fills the page and runs out of it
    size *= grow
    doc = Doc(W, H, bg)
    doc.layer("Glow")
    if not light:
        k0 = max(range(len(C)), key=lambda k: max(hex_to_rgb(C[k])) - min(hex_to_rgb(C[k])))
        _halo(doc, "Glow", bg, W / 2, H / 2, 1.05 * m * grow, C[k0], C[k0 - 3], 0.30, 0.8, p1)
    doc.layer("Loop")
    _mesh(doc, "Loop", [(P, out)], W / 2, H / 2, size, m, thick=0.16)
    name = {"knot": "Knot", "coil": "Coil", "ring": "Ring", "eight": "Infinity Loop", "shell": "Swirl"}[kind]
    inf = _out("brush_loops", f"{nm} Brush {name}", f"Abstract 3D {name} Of Flowing Color Strands, {nm} Gradient, {'Studio Light On Pale Background' if light else 'Glowing On Black'}, Modern Wallpaper Design", [f"Flowing 3D {name}, {nm} Colors", f"Brushed Color {name}", "Swirling Strands Of Color"], "A thick loop swept by hundreds of fine strands of color.",
               ["3d", "swirl", "brush stroke", "strands", "flow", "gradient", "fluid", "wallpaper", "modern", "dynamic", "twist", "colorful", name.lower(), nm.lower()], C[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- lamps that grow
GLOWS = [("Amber And Violet", "#05040C", ["#FF9A2A", "#FFE0A0", "#FF4A1F"], ["#2A3AD8", "#8A3AE8", "#0F8AC8"]), ("Coral And Teal", "#030A10", ["#FF5A4A", "#FFC890", "#FF2A7A"], ["#0A8AA0", "#1A4AC8", "#3AE0C8"]), ("Rose And Blue", "#08040F", ["#FF4AA8", "#FFD0C0", "#FF7A3A"], ["#2A5AE8", "#5A2AB8", "#2AC8E8"]),
         ("Lime And Night", "#030A0A", ["#A8FF4A", "#F4FFC0", "#2AE08A"], ["#0A5A9A", "#3A2AB8", "#1AC8B0"]), ("Peach And Plum", "#0C0610", ["#FFA070", "#FFE8D0", "#FF5A8A"], ["#6A2A9A", "#B83A9A", "#3A4AC8"])]


TRIPS = [("Rainbow", ["#FF2A5A", "#FF8A1F", "#FFE83A", "#2AE07A", "#1FC8FF", "#5A3AFF", "#FF3AD8"]), ("Rainbow", ["#FF2A5A", "#FF8A1F", "#FFE83A", "#2AE07A", "#1FC8FF", "#5A3AFF", "#FF3AD8"]), ("Acid", ["#C8FF1F", "#1FE07A", "#0A8A8A", "#5A1FC8", "#FF1FA8", "#FF8A1F"]),
         ("Candy", ["#FF5AB8", "#FFD0F0", "#8A5AFF", "#3AC8FF", "#C8FFF0", "#FFE05A"]), ("Lava", ["#FF2A1F", "#FFB01F", "#FFF08A", "#FF5A8A", "#8A1FC8", "#3A1F8A"]), ("Deep Sea", ["#1FFFC8", "#1F8AFF", "#3A1FC8", "#C83AFF", "#FF5AB8", "#5AF0FF"])]
SKINS = ["spiral", "rings", "spots", "zebra", "petals", "spiral", "rings", "petals"]


def _tint(rng, kind, C, u, a, t, go):
    """The pattern on a cap: colours at the places u (0 top .. 1 edge) and a (round it; pi / 2 faces us)."""
    q, k = rng.uniform(0, 1), rng.choice([1.2, 1.6, 2.2])
    n = rng.choice([2, 3, 4]) * rng.choice([-1, 1])
    turn = a / TAU
    wob = 0.10 * np.sin(5 * a + 7 * u + TAU * (t + q)) + 0.06 * np.sin(3 * a - 11 * u - TAU * t)
    soft = lambda x, w: np.clip(0.5 + x / w, 0, 1) ** 2 * (3 - 2 * np.clip(0.5 + x / w, 0, 1))
    if kind == "spiral":
        x = turn * n + u * k * 1.3 + wob - go
        col = _ramp(C, x)
        cut = soft(np.sin(TAU * 3 * x) - 0.1, 0.5)[..., None]
        return col * (0.42 + 0.58 * cut)
    if kind == "rings":
        x = u * k * 2.2 + wob * 1.4 - go
        return _ramp(C, x) * (0.45 + 0.55 * soft(np.sin(TAU * 2 * x) + 0.2, 0.6))[..., None]
    if kind == "zebra":                                                       # black stripes that wander over a run of colours
        x = turn * 9 * np.sign(n) + 2.2 * np.sin(u * 5 + 2 * np.sin(a + q * 6) + TAU * t) * 0.35 + u * 2.0
        return _ramp(C, u * 1.2 + turn - go) * (0.06 + 0.94 * soft(np.sin(TAU * x) + 0.15, 0.35))[..., None]
    if kind == "marble":
        x, y = u * np.cos(a) * 2.2, u * np.sin(a) * 2.2
        for i in range(1, 5):
            x, y = x + 0.5 / i * np.sin(i * 1.7 * y + TAU * (t + q) + i), y + 0.5 / i * np.sin(i * 1.9 * x - TAU * t + 2 * i)
        w = x * 0.42 + y * 0.30 + q
        return _ramp(C, w) * (0.5 + 0.5 * soft(np.sin(TAU * 3 * w) + 0.3, 0.7))[..., None]
    if kind == "petals":
        m = rng.choice([6, 8, 10])
        x = u * 1.7 + 0.30 * np.abs(np.sin(m / 2 * a + 1.2 * u)) - go
        return _ramp(C, x) * (0.40 + 0.60 * soft(np.sin(TAU * 4 * x) + 0.2, 0.6))[..., None]
    ground = _ramp(C, u * 0.8 + 0.5 * turn + wob * 0.6 - go) * 0.72
    spots = []                                                                # places on the cap that keep clear of one another
    for _ in range(300):
        v0, b0 = rng.uniform(0.18, 0.92), rng.uniform(0, TAU)
        if kind == "eyes" and len(spots) == 0:
            v0, b0 = 0.68, math.pi / 2 + rng.uniform(-0.2, 0.2)
        r0 = (0.38 if not spots else rng.uniform(0.17, 0.27)) if kind == "eyes" else rng.uniform(0.09, 0.24)
        X, Y = v0 * 1.57 * math.cos(b0), v0 * 1.57 * math.sin(b0)
        if all(math.hypot(X - x, Y - y) > r0 + r + 0.07 for x, y, r in spots):
            spots.append((X, Y, r0))
    return ground, spots


def _stickers(rng, kind, spots, C, P, t):
    """Eyes or drops of light as smooth shapes that lie on a cap (its net P: rows from the top to 1.12 of a quarter turn, once round). -> [(points, colour)]"""
    ni, nj = P.shape[:2]
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    out = P - P.mean((0, 1))
    N = np.where((N * out).sum(-1, keepdims=True) < 0, -N, N)
    N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)

    def on(X, Y, G=P):                                                        # from the flat pattern to its place on the cap
        i = np.clip(np.hypot(X, Y) / 1.57 / 1.12 * (ni - 1), 0, ni - 1.001)
        j = np.mod(np.arctan2(Y, X), TAU) / TAU * (nj - 1)
        i0, j0 = i.astype(int), np.minimum(j.astype(int), nj - 2)
        f, g = (i - i0)[:, None], (j - j0)[:, None]
        return (G[i0, j0] * (1 - f) + G[i0 + 1, j0] * f) * (1 - g) + (G[i0, j0 + 1] * (1 - f) + G[i0 + 1, j0 + 1] * f) * g
    L, w = [], TAU * np.arange(64) / 64
    q = rng.uniform(0, 1)
    dark, white = np.array([12.0, 5, 22]), np.array([248.0, 246, 240])
    for i, (x, y, r0) in enumerate(spots):
        rim = on(x + r0 * np.cos(w), y + r0 * np.sin(w), N)
        if rim[:, 2].min() < 0.10:                                            # round the corner: it would be cut
            continue
        light = 0.62 + 0.45 * float(np.clip(on(np.array([x]), np.array([y]), N)[0] @ np.array([-0.46, -0.55, 0.69]), 0, 1))
        put = lambda X, Y, c: L.append((on(X, Y), np.clip(np.asarray(c) * light, 0, 255)))
        if kind == "spots":
            n = 22
            for z in range(n):
                f = 1 - z / n
                c = _ramp(C, np.array([0.9 * f + 0.37 * i + t]))[0]
                put(x + r0 * f * np.cos(w), y + r0 * f * np.sin(w), c * (0.55 if z == 0 else 1.05))
            continue
        d = math.hypot(x, y) or 1.0
        ax, ay = -y / d, x / d                                                # along the edge of the cap
        at = lambda p, h: (x + (p * ax - h * ay) * r0, y + (p * ay + h * ax) * r0)
        blink = 1.0 - 0.96 * max(0.0, math.cos(TAU * (t * 2 + i * 0.37 + q))) ** 60 if anim.t() is not None else 1.0
        p = np.concatenate([np.linspace(-1, 1, 40), np.linspace(1, -1, 40)[1:-1]])
        side = np.concatenate([np.full(40, -1.0), np.full(38, 1.0)])
        lid = lambda k, up: at(p * k, side * ((1 - p * p) * up * blink + 0.045 * (k - 1) / 0.10 * (1 - 0.6 * p * p)))
        for z in range(9):                                                    # rays of colour run round it
            f = 1.62 - 0.062 * z
            put(*at(p * f ** 0.8, side * (1 - np.abs(p) ** 1.7) * 0.66 * f), _ramp(C, np.array([0.13 * z + 0.2 * i - 2 * t]))[0] * 0.95)
        put(*lid(1.14, 0.70), dark)
        put(*lid(1.0, 0.64), white)
        look = 0.20 * math.sin(TAU * (t + 0.21 * i))
        open_ = lambda P_, H_: (P_, np.clip(H_, -np.clip(1 - P_ ** 2, 0, 1) * 0.64 * blink, np.clip(1 - P_ ** 2, 0, 1) * 0.64 * blink))      # nothing of it lies outside the lids
        for z in range(14):
            e = 0.42 * (1 - z / 14 * 0.52)
            c = dark if z == 0 else _ramp(C, np.array([0.14 * i + 0.055 * z - t]))[0] * (1.05 - 0.02 * z)
            put(*at(*open_(look + e * np.cos(w), e * np.sin(w))), c)
        put(*at(*open_(look + 0.20 * np.cos(w), 0.20 * np.sin(w))), dark)
        if blink > 0.6:
            put(*at(look - 0.13 + 0.075 * np.cos(w), -0.14 + 0.075 * np.sin(w)), white * 1.1)
    return L


def _light_up(P, base, lamp, glow, key, rimc, shine=0.5, warm=1.0, fall=1.0):
    """Colours of a sheet: its own colour under a cool light from the side, and the lamp (a place) that shines through and onto it."""
    N = _normals(P)
    N = np.where(N[..., 2:] < 0, -N, N)
    N = N[:-1, :-1] + N[1:, 1:]
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    M = (P[:-1, :-1] + P[1:, 1:]) / 2
    L = np.array(key)
    L = L / np.linalg.norm(L)
    dif = np.clip(N @ L, 0, 1)
    h = L + np.array([0, 0, 1.0])
    spec = np.clip(N @ (h / np.linalg.norm(h)), 0, 1) ** 22 * shine
    d = np.linalg.norm(M - np.asarray(lamp), axis=-1)
    lit = np.exp(-(d / (0.42 * fall)) ** 2) * warm
    rim = (1 - np.clip(N[..., 2], 0, 1)) ** 2.2
    return base * (0.26 + 0.95 * dif)[..., None] + np.asarray(glow) * lit[..., None] + 255 * 0.5 * spec[..., None] + np.asarray(rimc) * (0.65 * rim)[..., None]


def _mush(rng, x, y, r, tilt, lean, foot, warm, cool, breath, wob, C, t, go):
    """A mushroom with a lamp under its cap: sheets. (x, y): middle of the cap; foot: how far down the stem goes; tilt: how far it looks up at us."""
    ni, nj = int(56 + 170 * r), int(170 + 640 * r)
    a = np.linspace(0, TAU, nj)[None, :]
    k = rng.choice([5, 6, 7])
    q = rng.uniform(0, TAU)
    wave = lambda e: 1 + 0.045 * e * np.sin(k * a + q + wob) + 0.03 * e * np.sin(3 * a - q)
    R = _spin(tilt, 0, 0) @ np.eye(3)
    R = np.array([[math.cos(lean), -math.sin(lean), 0], [math.sin(lean), math.cos(lean), 0], [0, 0, 1.0]]) @ R
    put = lambda P: P @ R.T * r + np.array([x, y, 0])
    u = np.linspace(0.001, math.pi / 2 * 1.12, ni)[:, None]                   # the cap, over its edge
    e = u / (math.pi / 2)
    hi = rng.uniform(0.62, 0.95)
    rad = np.sin(np.minimum(u, math.pi / 2)) ** 0.9 * (1 - 0.06 * np.clip(e - 1, 0, 1) * 8 * 0.2)
    skin = rng.choice(SKINS)
    drip = np.zeros_like(a)                                                   # its edge melts: some drops hang long
    if rng.random() < 0.0:                                                    # (no drops: these only pulse)
        for i in range(rng.choice([7, 9, 11])):
            b, w_, l_ = rng.uniform(0, TAU), rng.uniform(0.07, 0.14), rng.uniform(0.10, 0.52)
            g = np.abs(np.mod(a - b + math.pi, TAU) - math.pi) / w_
            drip = np.maximum(drip, l_ * (1 + 0.22 * math.sin(wob + i * 1.7)) * np.clip(1 - g ** 2, 0, 1) ** 0.55)
    hang = np.clip((e - 0.80) / 0.32, 0, 1) ** 2 * drip
    cap = np.stack([rad * np.cos(a) * wave(e), -hi * np.cos(u) * np.ones_like(a) + 0.05 * e * np.sin(k * a + q) + hang, rad * np.sin(a) * wave(e)], -1)
    c0, c1, c2 = (_rgb(c) for c in cool)
    w0, w1, w2 = (_rgb(c) for c in warm)
    mix_ = lambda A, B, f: A * (1 - f)[..., None] + B * f[..., None]
    f = np.clip(((u[:-1] + u[1:]) / 2 / (math.pi / 2)) * np.ones((1, nj - 1)), 0, 1)
    am = (a[:, :-1] + a[:, 1:]) / 2
    base = _tint(rng, skin, C, f, am * np.ones_like(f), t, go)
    base, spots = base if isinstance(base, tuple) else (base, [])
    lamp = put(np.array([[0, 0.02, 0.0]]))[0]
    P = put(cap)
    eyes = _stickers(rng, skin, spots, C, P, t) if spots else []
    out = [(P, _light_up(P, base * 1.18, lamp, w0 * 0.10 * breath, (-0.5, -0.6, 0.75), c2, 0.45, 1.0, r * 1.7) + base * 0.22)]
    s = np.linspace(0.002, 1.0, 56)[:, None]                                   # the gills under it
    g = np.stack([s * np.cos(a) * wave(s) * 0.985, 0.10 * s ** 2 - 0.10 * (1 - s) + 0.05 * s * np.sin(k * a + q) + 0.0 * a, s * np.sin(a) * wave(s) * 0.985], -1)
    rib = 0.5 + 0.5 * np.cos(np.round((nj - 1) / 2) * am)
    sm = ((s[:-1] + s[1:]) / 2) * np.ones((1, nj - 1))
    heat = (1 - 0.62 * sm ** 1.6) * (0.72 + 0.28 * rib) * breath
    glow = _ramp(C, 0.9 * sm + 0.05 * np.sin(6 * am + wob) - go + q)
    out.append((put(g), (mix_(w2, w1, np.clip(1.25 - 1.3 * sm, 0, 1)) * 0.42 + glow * 0.75) * heat[..., None] + w0 * (0.30 * heat)[..., None]))
    # stem: from the lamp down, bending to the foot
    n = 170
    f = np.linspace(0, 1, n)
    x0, y0 = put(np.array([[0, -0.085, 0.0]]))[0][:2]
    way = rng.choice([-1, 1])
    bx = x0 + (foot[0] - x0) * f ** 1.5 + 0.16 * r * np.sin(math.pi * f) * way + rng.uniform(0.10, 0.34) * r * np.sin(TAU * rng.choice([1.0, 1.5, 2.0]) * f + 0.5 * math.sin(wob)) * f ** 0.6 * (1 - 0.3 * f)
    by = y0 + (foot[1] - y0) * f
    th = r * (0.15 + 0.05 * np.cos(f * TAU * 0.5) + 0.05 * f ** 3) * np.sqrt(np.clip(f / 0.035, 0, 1) * (2 - np.clip(f / 0.035, 0, 1))) * (1 + 0.35 * np.exp(-(f / 0.09) ** 2))
    w = np.linspace(0, TAU, 97)[None, :]
    st = np.stack([bx[:, None] + th[:, None] * np.cos(w), np.repeat(by[:, None], 97, 1), th[:, None] * np.sin(w) - 0.10 * r], -1)
    fm, wm = f[:-1, None] * np.ones((1, 96)), (w[:, :-1] + w[:, 1:]) / 2
    x_ = fm * abs(foot[1] - y0) / r * 0.55 + wm / TAU * way - go
    climb = _ramp(C, x_) * (0.40 + 0.60 * np.clip(0.5 + 1.8 * np.sin(TAU * 2 * x_), 0, 1))[..., None]
    base = climb + (w1 - climb) * (np.clip(1 - fm * 9, 0, 1) ** 1.5)[..., None]
    out.append((st, _light_up(st, base, (x0, y0, 0.25 * r), w0 * 0.8 * breath, (-0.7, -0.3, 0.5), c0, 0.2, 1.0, r * 1.5)))
    return out, lamp, eyes


def _calla(rng, x, y, r, lean, foot, warm, cool, breath, wob, C, t, go):
    """A lily: a sheet rolled round a lamp, one side longer, its edge turned over."""
    ni, nj = 90, 190
    u = np.linspace(0.02, 1, ni)[:, None]
    a = np.linspace(-math.pi * 1.06, math.pi * 1.06, nj)[None, :]
    q = rng.uniform(0, TAU)
    turn = rng.uniform(-0.7, 0.7)
    tip = np.exp(-(a / 0.75) ** 2)                                            # the long side
    rad = 0.09 + 0.10 * u + 0.62 * u ** 2.6
    curl = np.clip((u - 0.78) / 0.22, 0, 1) ** 2
    high = 1.55 * u * (1 + 0.32 * tip * u ** 2) - 0.34 * curl * (1 - 0.4 * tip)
    rad = rad * (1 + 0.07 * u ** 2 * np.sin(3 * a + q + wob)) + 0.13 * curl
    roll = 1 + 0.05 * a / math.pi                                             # one edge lies over the other
    P = np.stack([rad * roll * np.sin(a + turn), -high, rad * roll * np.cos(a + turn)], -1)
    R = np.array([[math.cos(lean), -math.sin(lean), 0], [math.sin(lean), math.cos(lean), 0], [0, 0, 1.0]]) @ _spin(-rng.uniform(0.45, 0.95), 0, 0)
    P = P @ R.T * r + np.array([x, y, 0])
    lamp = (np.array([[0, -0.75, 0.0]]) @ R.T * r + np.array([x, y, 0]))[0]
    c0, c1, c2 = (_rgb(c) for c in cool)
    w0, w1, w2 = (_rgb(c) for c in warm)
    f = ((u[:-1] + u[1:]) / 2) * np.ones((1, nj - 1))
    am = ((a[:, :-1] + a[:, 1:]) / 2) * np.ones((ni - 1, 1))
    mix_ = lambda A, B, f: A * (1 - f)[..., None] + B * f[..., None]
    base = mix_(mix_(w2, w0, np.clip(f * 1.5, 0, 1)), mix_(c1, c0, 0.5 + 0.5 * np.sin(am + q)), np.clip((f - 0.45) / 0.5, 0, 1) ** 1.2)
    vein = 1 + 0.06 * np.cos(am * 26) * (1 - f)
    run = f * 1.5 + 0.10 * np.sin(4 * am + wob) + 0.05 * np.sin(9 * am - wob) - go + q / TAU
    trip = _ramp(C, run) * (0.48 + 0.52 * np.clip(0.5 + 1.6 * np.sin(TAU * 2 * run), 0, 1))[..., None]
    base = base * 0.18 + trip * 0.95
    out = [(P, _light_up(P, base * vein[..., None], lamp, w0 * 0.75 * breath, (-0.6, -0.6, 0.55), c2, 0.5, 1.0, r * 1.25))]
    n = 30                                                                    # what stands in the middle
    g = np.linspace(0, 1, n)[:, None]
    w = np.linspace(0, TAU, 18)[None, :]
    k = 0.055 * np.sin(math.pi * np.clip(g * 0.92 + 0.08, 0, 1)) ** 0.5
    S = np.stack([k * np.cos(w), -0.35 - 0.72 * g + 0 * w, k * np.sin(w)], -1) @ R.T * r + np.array([x, y, 0])
    out.append((S, np.ones((n - 1, 17, 1)) * (w1 * 0.95 * breath)[None, None]))
    n = 90                                                                    # stem
    f = np.linspace(0, 1, n)
    d = np.array([-math.sin(lean), math.cos(lean)]) * r * 0.9
    A, B_, C = np.array([x, y]), np.array([x, y]) + d, np.array(foot)
    D = np.array([foot[0], y * 0.45 + foot[1] * 0.55])
    f_ = f[:, None]
    c = (1 - f_) ** 3 * A + 3 * f_ * (1 - f_) ** 2 * B_ + 3 * f_ ** 2 * (1 - f_) * D + f_ ** 3 * C
    th = r * (0.085 - 0.02 * f)
    w = np.linspace(0, TAU, 50)[None, :]
    st = np.stack([c[:, :1] + th[:, None] * np.cos(w), np.repeat(c[:, 1:], 50, 1), th[:, None] * np.sin(w) - 0.06 * r], -1)
    base = np.ones((n - 1, 49, 1)) * mix_(w2 * 0.8, c1 * 0.7, np.clip(f[:-1] * 1.4, 0, 1))[:, None]
    out.append((st, _light_up(st, base, (x, y, 0.2 * r), w0 * 0.7 * breath, (-0.7, -0.3, 0.5), c0, 0.3, 1.0, r * 0.8)))
    return out, lamp


def _ripples(doc, rng, W, H, cx, cy, C, bg, t, how, k, go):
    """Colour behind the garden: waves that run outwards, or a swirl. Dim, so that the lamps stay the brightest."""
    base, D = _rgb(bg), 1.05 * max(math.hypot(cx - a, cy - b) for a in (0, W) for b in (0, H))
    p1, p2, n5 = rng.uniform(0, TAU), rng.uniform(0, TAU), rng.choice([5, 6, 7])
    tone = lambda x, dim=1.0: "#%02X%02X%02X" % tuple(int(round(z)) for z in base + (_ramp(C, np.array([x]))[0] - base) * k * dim)
    if how == "waves":
        N, A = 240, TAU * np.arange(110) / 110
        cyc = rng.choice([1.6, 2.2])
        for i in range(N, 0, -1):
            f = i / N
            q = D * f ** 1.25 * (1 + 0.13 * np.sin(n5 * A + p1 + 3.0 * f + 0.5 * math.sin(TAU * t)) * min(1.0, 3 * f) + 0.07 * np.sin((n5 - 2) * A - p2 - 6 * f + TAU * t))
            x = f * cyc - go
            dim = 0.55 + 0.45 * math.sin(TAU * 3 * x)
            doc.add("Glow", Shape(polygon(list(zip((cx + q * np.cos(A)).tolist(), (cy + q * np.sin(A)).tolist()))), fill=tone(x, dim * (0.45 + 0.55 * min(1.0, 2.2 * f)))))
        return
    N, arms = 900, rng.choice([2, 3])                                         # the swirl: long curved wedges, one shade after another
    R = D * np.linspace(0, 1, 40) ** 1.6
    tw = rng.choice([-1, 1]) * rng.uniform(2.2, 3.4) * (R / D) ** 0.45
    for i in range(N):
        a, b = TAU * i / N + tw + p1, TAU * (i + 1.35) / N + tw + p1
        x = i / N * arms - go
        P = list(zip((cx + R * np.cos(a)).tolist(), (cy + R * np.sin(a)).tolist())) + list(zip((cx + R * np.cos(b)).tolist(), (cy + R * np.sin(b)).tolist()))[::-1]
        doc.add("Glow", Shape(polygon(P), fill=tone(x, 0.60 + 0.40 * math.sin(TAU * 5 * x))))


def light_garden(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    X, Y = W / m / 2, H / m / 2                                               # the page in shorter sides, from its middle
    _n, bg, warm, cool = ch(GLOWS)
    nm, C = ch(TRIPS)
    t = anim.t()
    go = 0.0 if t is None else t * max(1, round(anim.per_loop(3.4 / anim.tempo())))          # the pulse: colour runs out of every cap, down the stem and over the page
    what = ch(["mush", "mush", "mush", "mush", "lily", "both"])
    n = ch([3, 3, 4]) if X < 0.7 else ch([5, 6, 7])
    spots = []
    for i in range(400):                                                      # caps and flowers keep clear of one another
        if len(spots) >= n:
            break
        r = ch([0.30, 0.24, 0.19, 0.15, 0.12]) * (1.0 if spots else 1.12) * (1.15 if Y > 0.8 else 1.0)
        x, y = v(-X + 0.7 * r, X - 0.7 * r), v(-Y + 1.15 * r, Y * 0.45)
        if not spots:
            x, y = v(-0.12, 0.12), v(-0.55, -0.25) * Y
        if all(math.hypot(x - a, (y - b) * 0.9) > 1.12 * (r + c) for a, b, c in spots):
            spots.append((x, y, r))
    doc = Doc(W, H, _want(bg) if params.get().background in ("dark", "black") else bg)
    doc.layer("Glow")
    k0 = spots[0]
    back = ch(["waves", "waves", "swirl"])
    if back == "plain":
        _halo(doc, "Glow", bg, W / 2 + k0[0] * m, H / 2 + (k0[1] + 0.1) * m, 1.25 * max(W, H) * 0.62, cool[1], cool[0], 0.26, 0.9)
    else:
        _ripples(doc, rng, W, H, W / 2 + k0[0] * m, H / 2 + (k0[1] + 0.02) * m, C, bg, t or 0.0, back, v(0.36, 0.52), go)
    far = random_of(rng)                                                      # spores that rise
    for i in range(int(46 * max(X, Y) / 0.5)):
        x, y, r = far.uniform(-X, X), far.uniform(0, 1), far.uniform(0.0016, 0.0062)
        up, sw, ph = far.choice([1, 1, 2]), far.uniform(0.01, 0.05), far.uniform(0, TAU)
        y_ = Y + 0.05 - ((y + (t or 0.0) * up) % 1.0) * (2 * Y + 0.10)
        x_ = x + sw * math.sin(TAU * ((t or 0.0) * up + y) * 1.0 + ph)
        c = _ramp(C, np.array([i * 0.137]))[0]
        for f, k in ((2.6, 0.30), (1.7, 0.55), (1.0, 1.0)):
            q = r * f * m
            doc.add("Glow", Shape(polygon([(W / 2 + x_ * m + q * math.cos(TAU * z / 20), H / 2 + y_ * m + q * math.sin(TAU * z / 20)) for z in range(20)]), fill="#%02X%02X%02X" % tuple(int(u) for u in _rgb(bg) * (1 - k) + (c * 0.6 + 100) * k)))
    spots.sort(key=lambda q: q[2])                                            # small ones stand further back
    doc.layer("Garden")
    mid = v(-0.1, 0.1)
    for i, (x, y, r) in enumerate(spots):
        beat = 1.0 if t is None else 1 + 0.22 * math.sin(TAU * (go - 0.12 * i))
        sway = 0.0 if t is None else 0.045 * math.sin(TAU * (t + i * 0.37))
        wob = 0.0 if t is None else TAU * t
        foot = (x * 0.62 + mid * 0.5 + v(-0.05, 0.05), Y + 0.12)
        lily = what == "lily" or what == "both" and i % 2
        x += sway * 0.5
        one = random_of(rng)
        if lily:
            eyes = []
            S, lamp = _calla(one, x, y + 0.75 * r, r * 0.98, v(-0.55, 0.55) + sway, foot, warm if i % 3 else warm[::-1], cool, beat, wob, C, t or 0.0, go)
        else:
            S, lamp, eyes = _mush(one, x, y, r, v(0.30, 0.62), v(-0.30, 0.30) + sway, foot, warm, cool if i % 2 else cool[1:] + cool[:1], beat, wob, C, t or 0.0, go)
        fade = 0.62 + 0.38 * (i + 1) / len(spots)                             # and in a haze
        B = _rgb(bg)
        S = [(P, B * (1 - fade) + np.clip(c, 0, 255) * fade) for P, c in S]
        for part in ([S[-1:], S[:-1]] if lily else [S[:-1], S[-1:]]):         # the stem comes out from under a cap, and goes in behind a flower
            _mesh(doc, "Garden", part, W / 2, H / 2, m, m, 9.0, 7.0, 0.03)
            for Q, c in eyes:
                q = 9.0 / (9.0 - Q[:, 2]) * m
                doc.add("Garden", Shape(polygon(list(zip((W / 2 + Q[:, 0] * q).tolist(), (H / 2 + Q[:, 1] * q).tolist()))), fill="#%02X%02X%02X" % tuple(int(z) for z in B * (1 - fade) + c * fade)))
            eyes = []
    a = {"mush": "Mushrooms", "lily": "Calla Lilies", "both": "Mushrooms And Lilies"}[what]
    inf = _out("light_garden", f"Trippy {a}", f"Trippy 3D {a} With Swirling {nm} Patterns, Glowing From Inside, Psychedelic Fantasy Garden At Night, Surreal Poster Art", [f"Psychedelic {a}", f"Trippy {nm} {a}", f"Surreal Neon {a}"], "A garden at night whose plants glow from inside and swirl with color.",
               ["trippy", "psychedelic", "surreal", "glowing", "bioluminescent", "neon", "3d", "fantasy", "magic", "night", "botanical", "nature", "gradient", "garden", *(["mushroom", "fungi"] if what != "lily" else []), *(["calla lily", "flower"] if what != "mush" else [])], [warm[0], cool[0], cool[1]], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- a sun that tears
TEARS = [("Dusk", "#0B0A14", ["#1A2A6A", "#3A6AC8", "#8AB0E8", "#E8B84A", "#FFF4D8"]), ("Acid", "#F2F0EC", ["#1A1AB8", "#00D8B8", "#FF3A5A", "#FF8A1F", "#FFB81F"]), ("Bone", "#15171F", ["#22305A", "#3A5AC8", "#A8B4E8", "#F0C88A", "#FBFAF2"]), ("Rose", "#120A14", ["#3A1A5A", "#8A2AA8", "#FF3A8A", "#FF9AA8", "#FFF0E8"]),
         ("Sea", "#04121A", ["#0A3A5A", "#0A8AA8", "#3AE0C8", "#C8F8C0", "#FFFBE0"]), ("Lava", "#100606", ["#4A0A14", "#C81A1F", "#FF5A1F", "#FFB02A", "#FFF2B0"]), ("Night", "#000000", ["#1A1A1A", "#4A4A4A", "#9A9A9A", "#D8D8D8", "#FFFFFF"]), ("Candy", "#FFF2F6", ["#5A3AFF", "#3AC8FF", "#FF5AB8", "#FFB0D8", "#FFE84A"])]


def torn_sun(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    t = anim.t() or 0.0
    want = params.get().background
    pool = [q for q in TEARS if (sum(hex_to_rgb(q[1])) > 380) == (want in ("white", "light"))] if want in ("white", "light", "dark", "black") else TEARS
    nm, bg, C = ch(pool)
    bg = _want(bg) if want in ("white", "light") else bg
    flat = W >= H                                                             # the streaks run along the long side
    A, B = (W, H) if flat else (H, W)                                         # along the streaks, across them
    way = ch([-1, 1])
    how = ch(["rough", "rough", "wave", "mixed"])
    if rng.random() < 0.42:
        return _skyline(rng, W, H, t, nm, bg, C)
    R = 0.42 * m
    st = np.random.default_rng(rng.getrandbits(32))
    doc = Doc(W, H, bg)
    n = 420
    waves = [(int(q), a, p, ch([-1, 1]) * ch([1, 1, 2])) for q, a, p in ((st.integers(2, 5), 1.0, st.uniform(0, TAU)), (st.integers(5, 10), 0.62, st.uniform(0, TAU)), (st.integers(11, 22), 0.38, st.uniform(0, TAU)), (st.integers(24, 46), 0.24, st.uniform(0, TAU)))]
    rows = ch([70, 90, 120])
    jag = st.normal(0, 1, (len(C) + 1, rows, 2))

    def edge(y, k):
        """How far the tear of colour k reaches at the height y (-1..1), 0..1."""
        s = sum(a * np.sin(q * y * 2.2 + p + k * (0.55 + 0.25 * i) + TAU * t * g) for i, (q, a, p, g) in enumerate(waves)) / 2.24
        out = 0.5 + 0.5 * s
        if how != "wave":                                                     # single rows run further than others; each breathes on its own
            j = np.clip(((y + 1) / 2 * rows).astype(int), 0, rows - 1)
            w = jag[k, j, 0] * np.cos(TAU * t + jag[k, j, 1] * 3) * 0.10
            out = out + (w if how == "rough" else w * (np.abs(np.sin(y * 3 + waves[0][2])) > 0.6))
        return out

    y = np.linspace(-1, 1, n)
    if how != "wave":                                                         # rows with square ends
        y = np.repeat(np.linspace(-1, 1, rows + 1), 2)[1:-1] + np.tile([1e-6, -1e-6], rows)
    L = max(W, H) / m
    suns = [(A * 0.5 + way * (0.13 * A if L > 1.3 else 0.04 * A), B / 2, R, way)]
    if L > 1.4 and rng.random() < 0.4:                                        # a small one far off
        suns.insert(0, (A * 0.5 - way * 0.40 * A, B * v(0.13, 0.18), 0.075 * m, way))
    put = lambda P: polygon([(x, q) for x, q in P] if flat else [(q, x) for x, q in P])
    far = v(1.0, 1.5) if A / m > 1.4 else v(0.55, 0.8)                        # how far the longest streaks run past the sun
    for z, (cx, cy, r, w) in enumerate(suns):
        doc.layer(f"Sun {z + 1}")
        half = np.sqrt(np.clip(1 - y ** 2, 0, 1))
        for k in range(len(C)):
            f = k / (len(C) - 1)
            e = edge(y, k)
            # where it begins on the torn side, in radii from the middle: the first colours hang far out, the last stays inside
            reach = (far * 0.85 * (1 - f) ** 1.3 - 0.42 * f) + (0.95 + 0.35 * far * (1 - f)) * (e - 0.5)
            x0 = np.maximum(reach * half + half * (1 - f) * 0.45, -half)
            inner = -x0
            P = [(cx + w * r * a, cy + r * b) for a, b in zip(inner, y)] + [(cx + w * r * a, cy + r * b) for a, b in zip(half[::-1], y[::-1])]
            doc.add(f"Sun {z + 1}", Shape(put(P), fill=C[k]))
        if ch([0, 1]):                                                        # crumbs that have come loose
            for _ in range(rng.randint(14, 30)):
                j = rng.randrange(rows)
                a = -1 + 2 * (j + 0.1) / rows
                b = a + 2 * 0.8 / rows
                h = math.sqrt(max(0, 1 - a * a))
                x = -(0.55 * h + 0.35 + far * v(0.55, 1.35)) - 0.10 * math.sin(TAU * (t + rng.random()))
                L = v(0.02, 0.16)
                if h > 0.25:
                    doc.add(f"Sun {z + 1}", Shape(put([(cx + w * r * q, cy + r * p) for q, p in ((x, a), (x - L, a), (x - L, b), (x, b))]), fill=C[ch([0, 1, 1, 2])]))
    a = "Sun"
    inf = _out("torn_sun", f"{nm} Torn {a}", f"Glitched {a} Tearing Into Streaks, {nm} Colors, Minimal Retro Digital Art Poster, Pixel Sorting Style Planet", [f"Pixel Sorted Planet, {nm}", "Moon Dissolving In Glitch Streaks", f"Torn {a} Minimal Poster"], "A sun that tears off sideways in streaks.",
               ["sun", "moon", "planet", "glitch", "pixel sorting", "streaks", "minimal", "retro", "digital", "poster", "circle", "dissolving", nm.lower()], [C[1], C[3], C[4]], bg)
    inf["own_page"] = True
    return doc, inf


def _skyline(rng, W, H, t, nm, bg, C):
    """A window in which layers of streaks stand like mountains or a city, with a sun over them."""
    ch = rng.choice
    m = min(W, H)
    st = np.random.default_rng(rng.getrandbits(32))
    L = max(W, H) / m
    doc = Doc(W, H, bg)
    doc.layer("Window")
    if L > 1.3 and rng.random() < 0.5:                                        # three windows side by side
        kind, k = ch(["arch", "arch", "hexagon", "disc", "square"]), 3
        r = min(0.41 * m, 0.145 * max(W, H) * (1.24 if kind == "arch" and W > H else 1.0))
        spots = [((i + 0.5 - k / 2) * max(W, H) * 0.315, r) for i in range(k)]
        spots = [(W / 2 + q, H / 2, r) if W > H else (W / 2, H / 2 + q, r) for q, r in spots]
    else:
        kind = ch(["wide", "wide", "wide", "disc"]) if L > 1.3 else ch(["square", "disc", "hexagon", "arch"])
        spots = [(W / 2, H / 2, 0.41 * m)]
    for cx, cy, r in spots:
        _pane(doc, rng, st, kind, W, H, cx, cy, r, m, t, bg, C, len(spots))
    inf = _out("torn_sun", f"{nm} Glitch Mountains", f"Sun Over Glitch Mountains, Layered Pixel Sorted Streaks In A {kind.replace('wide', 'panorama').title()}, {nm} Colors, Minimal Digital Landscape Poster", [f"Glitch Landscape, {nm}", "Digital Mountains And Sun", "Sound Wave Mountains"], "Layers of streaks that stand like mountains under a sun.",
               ["landscape", "mountains", "sun", "moon", "glitch", "pixel sorting", "sound wave", "minimal", "retro", "digital", "poster", "layers", "skyline", nm.lower()], [C[1], C[3], C[4]], bg)
    inf["own_page"] = True
    return doc, inf


def _pane(doc, rng, st, kind, W, H, cx, cy, r, m, t, bg, C, many):
    from .overprint import _clip
    ch, v = rng.choice, rng.uniform
    if kind == "square":
        F = [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)]
    elif kind == "wide":
        a, b = W / 2 - 0.09 * m, H / 2 - 0.09 * m
        F = [(cx - a, cy - b), (cx + a, cy - b), (cx + a, cy + b), (cx - a, cy + b)]
    elif kind == "disc":
        r *= 1.05
        F = [(cx + r * math.cos(TAU * i / 240), cy + r * math.sin(TAU * i / 240)) for i in range(240)]
    elif kind == "hexagon":
        r *= 1.08
        F = [(cx + r * math.sin(TAU * i / 6), cy + r * math.cos(TAU * i / 6)) for i in range(6)]
    else:
        F = [(cx + 0.80 * r * math.cos(math.pi + math.pi * i / 90), cy - 0.20 * r + 0.80 * r * math.sin(math.pi + math.pi * i / 90)) for i in range(91)] + [(cx + 0.80 * r, cy + r), (cx - 0.80 * r, cy + r)]
    x0, x1 = min(q[0] for q in F), max(q[0] for q in F)
    y0, y1 = min(q[1] for q in F), max(q[1] for q in F)
    dark = sum(hex_to_rgb(bg)) < 380
    sky = C[0] if dark else C[-1]
    lay = C[1:] if dark else C[-2::-1]
    if len(lay) > 3 and rng.random() < 0.4:
        lay = lay[1:]
    doc.add("Window", Shape(polygon(F), fill=sky))
    clip = [[(int(a * SC), int(b * SC)) for a, b in F]]
    import pyclipper as pc
    clip = [c if pc.Area(c) > 0 else c[::-1] for c in clip]
    n = max(40, int((x1 - x0) / m * ch([90, 120, 160])))                      # posts
    X = np.linspace(x0, x1, n + 1)
    u = (np.arange(n) + 0.5) / n * (x1 - x0) / m
    sq = ch([True, True, False])
    # the sun behind them all
    sr = v(0.055, 0.10) * m * (0.62 if many > 1 else 1.0)
    sx, sy = x0 + v(0.28, 0.72) * (x1 - x0), y0 + v(0.17, 0.25) * (y1 - y0) + 0.012 * m * math.sin(TAU * t)
    sun = [(int((sx + sr * math.cos(TAU * i / 120)) * SC), int((sy + sr * math.sin(TAU * i / 120)) * SC)) for i in range(120)]
    doc.add("Window", Shape(_to_path(_clip([sun], clip, pc.CT_INTERSECTION)), fill=C[ch([3, 4])] if dark else C[2]))
    for k, c in enumerate(lay):
        f = k / max(1, len(lay) - 1)
        h = sum(a * np.sin(q * u * 5.2 + p + k * 0.9 + TAU * t * g) for q, a, p, g in ((st.uniform(1, 2.2), 0.50, st.uniform(0, TAU), 1), (st.uniform(3, 5), 0.28, st.uniform(0, TAU), -1), (st.uniform(7, 12), 0.16, st.uniform(0, TAU), 1)))
        j, q = st.normal(0, 1, n), st.uniform(0, TAU, n)
        h = 0.40 + 0.17 * h + 0.045 * np.abs(j) * (0.75 + 0.25 * np.sin(TAU * t + q)) - 0.02
        top = y1 - (y1 - y0) * np.clip(0.70 * (1 - f) + 0.18 * f + (h - 0.40) * (1 - 0.35 * f), 0.03, 0.97)
        if sq:
            P = [z for i in range(n) for z in ((X[i], top[i]), (X[i + 1], top[i]))]
        else:
            P = [(x0, top[0])] + [((X[i] + X[i + 1]) / 2, top[i]) for i in range(n)] + [(x1, top[-1])]
        P = [(int(a * SC), int(b * SC)) for a, b in P + [(x1, y1 + 9), (x0, y1 + 9)]]
        doc.add("Window", Shape(_to_path(_clip([P if pc.Area(P) > 0 else P[::-1]], clip, pc.CT_INTERSECTION)), fill=c))


def random_of(rng):
    import random
    return random.Random(rng.getrandbits(48))


STYLES = {"split_solids": "Striped globes and cubes in split light (RGB)", "brush_loops": "3D loops of fine color strands", "light_garden": "Trippy glowing mushrooms and lilies (3D)", "torn_sun": "Suns that tear into streaks"}
GENERATORS = {"split_solids": split_solids, "brush_loops": brush_loops, "light_garden": light_garden, "torn_sun": torn_sun}
