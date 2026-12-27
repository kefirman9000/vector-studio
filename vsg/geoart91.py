"""Dry brush marks behind ribbed glass (own designs): loose shapes of the nineties, painted with a brush that runs out of paint, seen through
ribbed, slanted, wavy or rippled glass. Clean outlines, no dots. In a video the painting slides past behind the glass."""
import math

import numpy as np
import pyclipper as pc

from . import anim, params
from .core import Doc, luminance, mix
from .geoart import AND, _out, _put
from .geoart69 import _areas
from .overprint import SC, _clip, _polys

TAU = math.tau
#         name, page, broad brush, narrow brush, accents
PAINTS = [("Teal And Violet", "#FFF1D6", "#06B8B4", "#4A2A9A", ["#D8309A", "#FFC02E"]), ("Teal And Violet", "#FFD9E6", "#07B2B4", "#45289A", ["#B02AB0", "#FFF6E0"]), ("Teal And Violet At Night", "#1B1238", "#12C8C2", "#8A5AF0", ["#F040B0", "#FFD45A"]),
          ("Coral And Navy", "#FFF4E4", "#FF6F59", "#1D2F6F", ["#FFB52E", "#2EA89A"]), ("Sunny", "#FFF8E6", "#FFB91F", "#E2356B", ["#2A9FD8", "#5A2A9A"]), ("Mint And Raspberry", "#E9F8EF", "#4CC9A0", "#B81F5A", ["#FF9A3A", "#2A3A8A"]),
          ("Cobalt", "#F4F1EA", "#2B62F0", "#12163A", ["#FF5A3A", "#8AC8FF"]), ("Black Light", "#0B0A12", "#FF3FA0", "#2BE0E8", ["#F8F04A", "#7A3AF0"]), ("Peach And Plum", "#FFE3CF", "#F58A6A", "#5A1F5E", ["#2FA6A0", "#FFFFFF"]), ("Lime Soda", "#F2FBD8", "#8FD630", "#0E6A6A", ["#FF5A8A", "#FFD02E"])]
GLASS = {"ribs": "Ribbed Glass", "slant": "Slanted Reeded Glass", "waves": "Wavy Fluted Glass", "rings": "Rippled Round Glass"}
SIGHT = {"rings": "Rings And Loops", "dashes": "Crossed Brush Strokes", "curls": "Curls And Dots", "bows": "Rainbow Bows", "mixed": "Loose Brush Marks"}


def _noise(st, h, w):
    """Smooth noise that repeats, 0..1."""
    q = st.random((h, w))
    return q


def _look(Q, y, x):
    """Values of a small repeating picture between its points."""
    h, w = Q.shape
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = Q[y0 % h, x0 % w], Q[y0 % h, (x0 + 1) % w]
    c, d = Q[(y0 + 1) % h, x0 % w], Q[(y0 + 1) % h, (x0 + 1) % w]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


class Canvas:
    """A painting that repeats across and down: how much paint lies where, one sheet for each colour."""

    def __init__(s, st, w, h, n, fine):
        s.st, s.w, s.h, s.k = st, w, h, fine
        s.cols, s.rows = round(w * fine), round(h * fine)
        s.kx, s.ky = s.cols / w, s.rows / h
        s.P = [np.zeros((s.rows, s.cols), np.float32) for _ in range(n)]

    def stroke(s, c, pts, wide, dry=0.5, taper=0.16):
        """A brush drawn along the points: full at first, then the hairs part and the paint runs out."""
        st = s.st
        P = np.array(pts, float)
        D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        L = D[-1]
        ni, nj = max(40, int(L * s.k * 1.7)), max(12, int(wide * s.k * 1.9))
        u = np.linspace(0, L, ni)
        x, y = np.interp(u, D, P[:, 0]), np.interp(u, D, P[:, 1])
        g = max(3, ni // 60)
        tx, ty = np.gradient(np.convolve(np.pad(x, g, mode="edge"), np.ones(2 * g + 1) / (2 * g + 1), "valid")), np.gradient(np.convolve(np.pad(y, g, mode="edge"), np.ones(2 * g + 1) / (2 * g + 1), "valid"))
        n = np.hypot(tx, ty) + 1e-9
        a = np.linspace(-1, 1, nj)
        f = u / L
        body = np.clip(np.minimum(f / taper, (1 - f) / (taper * 0.8)), 0, 1) ** 0.55
        half = wide / 2 * (0.42 + 0.58 * body) * (1 + 0.10 * np.sin(f * 7 + st.uniform(0, TAU)))
        X = x[:, None] - ty[:, None] / n[:, None] * a * half[:, None]
        Y = y[:, None] + tx[:, None] / n[:, None] * a * half[:, None]
        U, A_ = np.broadcast_to(u[:, None], X.shape), np.broadcast_to(a, X.shape) * wide / 2
        hair = _look(st.random((64, 512)), U * 5.5 + 3, A_ * 150 + 90)           # long streaks along the hairs
        grain = _look(st.random((128, 128)), Y * 78, X * 78)                  # the paper
        flow = _look(st.random((32, 32)), U * 7, A_ * 22 + 7)                 # fat and lean places
        edge = 1 - np.abs(a) ** 3.2 * 0.62
        low = edge * (1 - dry * np.clip((f[:, None] - 0.18) / 0.82, 0, 1) ** 1.3 * (0.8 + 0.5 * flow)) - 0.10 * (np.minimum(f, 1 - f)[:, None] < 0.035)
        v = low + 0.62 * (0.50 * hair + 0.32 * grain + 0.18 * flow - 0.62)
        ix, iy = np.floor(X * s.kx).astype(int) % s.cols, np.floor(Y * s.ky).astype(int) % s.rows
        np.maximum.at(s.P[c], (iy.ravel(), ix.ravel()), v.astype(np.float32).ravel())

    def dry(s):
        """Close the pinholes between two samples."""
        for i, Q in enumerate(s.P):
            q = sum(np.roll(np.roll(Q, a, 0), b, 1) * k for a, b, k in ((0, 0, 4), (1, 0, 2), (-1, 0, 2), (0, 1, 2), (0, -1, 2), (1, 1, 1), (1, -1, 1), (-1, 1, 1), (-1, -1, 1))) / 16
            s.P[i] = np.maximum(np.where(Q > 0, 0.35 * Q + 0.65 * q, q), 0)

    def at(s, c, X, Y):
        x, y = X * s.kx - 0.5, Y * s.ky - 0.5
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy, Q = x - x0, y - y0, s.P[c]
        a, b, x1, y1 = x0 % s.cols, y0 % s.rows, (x0 + 1) % s.cols, (y0 + 1) % s.rows
        return (Q[b, a] * (1 - fx) + Q[b, x1] * fx) * (1 - fy) + (Q[y1, a] * (1 - fx) + Q[y1, x1] * fx) * fy


def _arc(x, y, r, a0, a1, sq=1.0, n=70, grow=0.0):
    return [(x + r * (1 + grow * i / n) * math.cos(a0 + (a1 - a0) * i / n), y + r * sq * (1 + grow * i / n) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def _paint(rng, st, w, h, how):
    """Broad marks first, thin ones over them, small ones last. Measures in shorter sides of the page."""
    ch, v = rng.choice, rng.uniform
    c = Canvas(st, w, h, 4, 620)
    spread = lambda n, k: [((i + v(0.25, 0.75)) / k * w, ((i * 0.618 + v(-0.10, 0.10)) % 1.0) * h) for i in range(n)]
    n = max(3, round(3.4 * w))
    lean = v(-0.5, 0.5)
    for i, (x, y) in enumerate(spread(n, n)):
        k = how if how != "mixed" else ch(["rings", "dashes", "curls", "bows"])
        if k == "rings":
            r = v(0.17, 0.25)
            a = v(0, TAU)
            c.stroke(0, _arc(x, y, r, a, a + TAU * v(0.86, 1.06)), v(0.10, 0.15), v(0.5, 0.8))
            c.stroke(1, _arc(x + r * v(-0.3, 0.3), y + r * v(-0.3, 0.3), r * v(0.42, 0.62), a + 2, a + 2 + TAU * v(1.4, 2.1), 1.0, 120, 0.35), v(0.020, 0.032), 0.35, 0.08)
        elif k == "dashes":
            a = lean + ch([0.0, 1.35, 1.35 + math.pi]) + v(-0.12, 0.12)
            L = v(0.24, 0.38)
            q = [(x + L * t * math.cos(a) - 0.06 * t * t * math.sin(a), y + L * t * math.sin(a) + 0.06 * t * t * math.cos(a)) for t in (j / 30 - 1 for j in range(61))]
            c.stroke(0, q, v(0.10, 0.17), v(0.6, 0.95))
            for z in range(ch([2, 3])):
                o = (z - 1) * 0.07
                q = [(x + L * 0.8 * t * math.cos(a + 1.3) + o * math.cos(a), y + L * 0.8 * t * math.sin(a + 1.3) + o * math.sin(a)) for t in (j / 20 - 1 for j in range(41))]
                c.stroke(1, q, v(0.022, 0.034), 0.5, 0.10)
        elif k == "curls":
            a = v(0, TAU)
            c.stroke(0, _arc(x, y, v(0.05, 0.07), a, a + TAU * 1.75, 1.0, 140, 2.9), v(0.075, 0.105), v(0.4, 0.7))
            for _ in range(3):
                b, r = v(0, TAU), v(0.24, 0.34)
                c.stroke(1, _arc(x + r * math.cos(b), y + r * math.sin(b), 0.022, 0, TAU * 1.2, 1.0, 30), 0.036, 0.2, 0.05)
        else:
            a = v(-2.9, -2.4)
            r = v(0.26, 0.34)
            for z, col in enumerate((0, 1, 2)):
                c.stroke(col, _arc(x, y + r * 0.4, r * (1 - 0.27 * z), a, a + 2.6), r * 0.21, v(0.4, 0.8), 0.12)
    for x, y in spread(n * 2, n * 2):                                         # the small ones
        a = v(0, TAU)
        k = ch(["tick", "tick", "dot", "wave"])
        if k == "dot":
            c.stroke(ch([2, 3]), _arc(x, y, 0.014, 0, TAU * 1.3, 1.0, 30), 0.034, 0.2, 0.05)
        elif k == "tick":
            L = v(0.05, 0.09)
            c.stroke(ch([2, 2, 3]), [(x + L * t * math.cos(a), y + L * t * math.sin(a)) for t in (j / 12 - 1 for j in range(25))], v(0.026, 0.044), 0.7, 0.10)
        else:
            L = v(0.10, 0.15)
            q = [(L * t, 0.028 * math.sin(t * 7)) for t in (j / 40 - 1 for j in range(81))]
            c.stroke(ch([2, 3]), [(x + p * math.cos(a) - z * math.sin(a), y + p * math.sin(a) + z * math.cos(a)) for p, z in q], 0.022, 0.4, 0.08)
    c.dry()
    return c


_DONE = {}


def glass_strokes(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    want = params.get().background
    P = [q for q in PAINTS if (luminance(q[1]) < 0.06 if want == "dark" else luminance(q[1]) > 0.5 if want in ("white", "light") else True)] or PAINTS
    nm, bg, broad, thin, acc = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    inks = [broad, thin, acc[0], acc[1]]
    kind, how = ch(["ribs", "ribs", "ribs", "slant", "slant", "waves", "waves", "rings"]), ch(["rings", "dashes", "curls", "bows", "mixed", "mixed"])
    m = min(W, H)
    w, h = W / m, H / m
    st = np.random.default_rng(rng.getrandbits(32))
    cw, chh = max(1.0, round(w * 10) / 10) * 1.15, h * 1.15
    g = 1 / ch([9, 11, 14, 18])                                               # one rib
    pull = v(1.9, 3.2)                                                        # so wide is what each rib shows of the painting
    an = {"slant": ch([-1, 1]) * v(0.35, 0.75)}.get(kind, 0.0)
    a_, p_ = v(0.02, 0.05), v(3.5, 6.5)
    cx, cy = w * v(0.3, 0.7), h * v(0.3, 0.7)
    key = (anim._SEED.get(), W, H, how, nm) if anim.t() is not None else None
    if key is not None and key in _DONE:
        c = _DONE[key]
    else:
        c = _paint(rng, st, cw, chh, how)
        if key is not None:
            _DONE.clear()
            _DONE[key] = c
    slide = 0.0 if anim.t() is None else anim.t() * anim.per_loop(15) * cw
    ca, sa = math.cos(an), math.sin(an)
    # ---- the glass, rib by rib: u runs over a rib from -1/2 to 1/2, q along it
    nu, fine = 25, 330
    u = np.linspace(-0.5, 0.5, nu)
    ribs, sheets, lit, shade, deep = [], [[], [], [], []], [], [], []
    if kind == "rings":
        far = max(math.hypot(x - cx, y - cy) for x in (0, w) for y in (0, h))
        ribs = [(i + 0.5) * g for i in range(math.ceil(far / g))]
    else:
        reach = math.hypot(w, h) / 2 + g if an else w / 2 + 2 * a_
        k = math.ceil(reach / g) + 1
        ribs = [(i + 0.5) * g for i in range(-k, k)]
    for R in ribs:
        if kind == "rings":
            nq = max(40, round(TAU * R * fine))
            q = np.linspace(0, TAU, nq)

            def place(U, Q, R=R):
                r = R + U * g
                return cx + r * np.cos(Q), cy + r * np.sin(Q)
            Qs, Us = np.meshgrid(q, u, indexing="ij")
            r = np.maximum(R + Us * g * pull, 0.0)
            SX, SY = cx + r * np.cos(Qs), cy + r * np.sin(Qs)
        else:
            L = math.hypot(w, h) / 2 + 0.05 if an else h / 2 + 0.03
            nq = round(2 * L * fine)
            q = np.linspace(-L, L, nq)

            def place(U, Q, R=R):
                x, y = R + U * g + (a_ * np.sin(p_ * Q + 1) if kind == "waves" else 0), Q
                return w / 2 + x * ca - y * sa, h / 2 + x * sa + y * ca
            Qs, Us = np.meshgrid(q, u, indexing="ij")
            SX, SY = place(Us * pull, Qs)
        for i in range(4):
            F = c.at(i, SX + slide, SY)
            if F.max() < 0.42:
                continue
            for ring in _areas(F - 0.42, 0.0, 1.0):
                z = np.array(ring, float) / SC                                # its corners, in steps of the grid
                x, y = place(np.clip(z[:, 0], 0, nu - 1) / (nu - 1) - 0.5, q[0] + np.clip(z[:, 1], 0, nq - 1) / (nq - 1) * (q[-1] - q[0]))
                sheets[i].append([(int(a * m * SC), int(b * m * SC)) for a, b in zip(x.tolist(), y.tolist())])
        for into, a, b in ((lit, -0.40, -0.20), (lit, -0.35, -0.27), (shade, 0.26, 0.505), (shade, 0.36, 0.505), (deep, 0.455, 0.505)):
            z = q[::max(1, nq // 160)]
            z = np.append(z, q[-1])
            x0, y0 = place(np.full(z.shape, a), z)
            x1, y1 = place(np.full(z.shape, b), z)
            into.append((a, [(int(p * m * SC), int(s * m * SC)) for p, s in zip(x0.tolist() + x1.tolist()[::-1], y0.tolist() + y1.tolist()[::-1])]))
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    turn = lambda r: r if pc.Orientation(r) else r[::-1]
    bands = []                                                                # (area, how much lighter or darker)
    night = luminance(bg) < 0.06
    for into, tones in ((lit, (0.26, 0.55)), (shade, (-0.10, -0.20)), (deep, (-0.34,))):
        for a, k in zip(dict.fromkeys(q[0] for q in into), tones):
            bands.append((_clip([turn(r) for z, r in into if z == a], page, AND), k))

    def tone(col, k):
        if k > 0:
            return mix(col, "#FFFFFF", k * (0.34 if night else 0.8 if luminance(col) < 0.7 else 1.0))
        return mix(col, "#07050F" if night else mix(col, "#1A1030", 0.75), -k * (1.5 if night else 1.0))
    doc = Doc(W, H, bg)
    doc.layer("Glass")
    for B, k in bands:
        _put(doc, "Glass", B, tone(bg, k))
    small = (m * 0.0016 * SC) ** 2
    for i in range(4):
        if not sheets[i]:
            continue
        doc.layer("Paint")
        G = pc.Pyclipper()
        G.AddPaths(sheets[i], pc.PT_SUBJECT, True)
        G.AddPaths(page, pc.PT_CLIP, True)
        G = [r for r in G.Execute(AND, pc.PFT_EVENODD, pc.PFT_NONZERO) if abs(pc.Area(r)) > small]
        _put(doc, "Paint", G, inks[i])
        for B, k in bands:
            _put(doc, "Paint", _clip(G, B, AND), tone(inks[i], k))
    say = SIGHT[how]
    title = f"Dry Brush {say} Behind {GLASS[kind]}, {nm} Colors, 90s Retro Paint Strokes, Refracted Fluted Glass Effect, Bold Abstract Background"
    inf = _out("glass_strokes", f"{GLASS[kind]} Brush Strokes", title, [f"{GLASS[kind]} Paint Strokes", "90s Dry Brush Glass", f"{nm} Brush Art"], f"{say} in dry paint, cut into ribbons by {GLASS[kind].lower()}.",
               ["brush stroke", "dry brush", "paint", "glass", "ribbed", "fluted", "refraction", "90s", "nineties", "retro", "abstract", "grunge", "texture", "distortion", "colorful", "modern", "background"] + nm.lower().split(" and "), [broad, thin, acc[0]], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"glass_strokes": "Dry brush marks behind ribbed glass"}
GENERATORS = {"glass_strokes": glass_strokes}
