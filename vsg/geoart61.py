"""Soft 3D blobs in dithered light (own designs). Every blob is new: balls melted together, turned, lit from one side and shaded
with an ordered dither, with a dithered shadow on whatever lies under it."""
import math

import numpy as np

from . import anim, clay, params, picks
from .core import Doc, Shape, luminance, mix, rect
from .geoart import _out
from .retro3d import BAYER, _blend

TAU = math.tau
# page, then one ramp per blob colour: shadow, middle, light, shine
SOFT = [("Pastel", "#E0F7F1", ["#1FB98A", "#FF5F88", "#FFA928", "#4F8DFF", "#A070FF"]), ("Pastel", "#FCE4EC", ["#FF5F9E", "#FFA233", "#4FB2FF", "#7F6BFF", "#35C48D"]), ("Candy", "#FFF1DC", ["#FF6A3C", "#FFB81F", "#23B893", "#4A7DFF", "#E84FB0"]),
        ("Lavender", "#E9E2FA", ["#7E6BFF", "#FF6E9E", "#38BFF2", "#FFB63C", "#4CCB95"]), ("Neon", "#120F22", ["#FF2E93", "#19D3FF", "#B8FF2C", "#FF8A1F", "#8F5BFF"]), ("Neon", "#0B1420", ["#23F0C7", "#FF5D5D", "#FFD52E", "#5C7CFF", "#FF6BE0"]),
        ("Sunny", "#FFD23C", ["#FF4F6D", "#2C7BFF", "#FFFFFF", "#12B886", "#FF7A1F"]), ("Cobalt", "#2342E0", ["#FF5FA8", "#FFD33C", "#35E0C2", "#FF7B35", "#E9E4FF"]), ("Tomato", "#F2442E", ["#FFC83A", "#FF9EC6", "#2FC6B8", "#FFF1DC", "#3E4BD8"])]
SHEEN = [("Holographic", "#EFEAFB", ["#2B1E78", "#5B3DF0", "#E858D0", "#FF9F7A", "#FFE67A", "#8FF2DC", "#FFFFFF"]), ("Oil Slick", "#0C0B14", ["#1B0E45", "#4A1FB8", "#E0329A", "#FF7A3C", "#FFD84A", "#4DE8D0", "#F4FFFB"]),
         ("Sunset", "#FFE9D6", ["#3A1466", "#A3217F", "#F0485E", "#FF8B45", "#FFC95C", "#FFF3C9"]), ("Ocean", "#DDF4FA", ["#0B1F5C", "#1C50D8", "#1FA5EE", "#4FE3D3", "#C9FBE0", "#FFFFFF"]), ("Lava", "#160A10", ["#36071F", "#92102F", "#F02E2E", "#FF7F1F", "#FFD23C", "#FFF7D0"]),
         ("Acid", "#0E1410", ["#0A3B2C", "#0F8A53", "#5BE02D", "#D8FF3C", "#FFFFD6"])]
INK = [("Black And Yellow", "#FFCF2E", ["#17131A", "#FFFBEC"]), ("Blue And Coral", "#FF8F7A", ["#1E2FC4", "#F3F5FF"]), ("Pink And Black", "#FF7EB6", ["#17101A", "#FFE3EF"]), ("Green Screen", "#0A1A0E", ["#0F5A24", "#7CFF8E"]), ("Red And Sky Blue", "#8CCBEF", ["#C4201C", "#FFF4E2"]), ("Purple And Mint", "#7FE3BF", ["#4A1C96", "#FBF3FF"])]


def _balls(rng):
    """The balls that melt into one blob: (x, y, z, radius) and how softly they join."""
    v = rng.uniform
    kind = rng.choice(["lump", "lump", "lump", "pebble", "worm", "arms", "ring", "drip"])
    if kind == "lump":
        n = rng.randint(4, 7)
        B = [(v(-0.5, 0.5), v(-0.5, 0.5), v(-0.4, 0.4), v(0.26, 0.5)) for _ in range(n)]
        k = v(0.25, 0.4)
    elif kind == "pebble":                                                    # three corners, like a worn stone
        a0, n = v(0, TAU), rng.choice([3, 3, 4])
        B = [(v(0.36, 0.56) * math.cos(a0 + TAU * i / n + v(-0.25, 0.25)), v(0.36, 0.56) * math.sin(a0 + TAU * i / n + v(-0.25, 0.25)), v(-0.08, 0.08), v(0.24, 0.4)) for i in range(n)] + [(0, 0, 0, 0.42)]
        k = v(0.3, 0.42)
    elif kind == "worm":
        a, b, p = v(0.7, 1.0), v(0.3, 0.55), v(0, TAU)
        B = [(a * (i / 4 - 1) * 0.9, b * math.sin(i * 0.78 + p), 0.22 * math.cos(i * 0.6 + p), 0.2 + 0.07 * math.sin(i * 1.1 + p)) for i in range(9)]
        k = 0.24
    elif kind == "arms":
        n = rng.randint(4, 7)
        B = [(0, 0, 0, v(0.34, 0.44))]
        for i in range(n):
            a, h = TAU * i / n + v(-0.2, 0.2), v(-0.5, 0.5)
            r, c = v(0.62, 0.86), math.cos(h)
            B += [(r * c * math.cos(a), r * c * math.sin(a), r * math.sin(h), v(0.15, 0.25)), (r * 0.6 * c * math.cos(a), r * 0.6 * c * math.sin(a), r * 0.6 * math.sin(h), 0.15)]
        k = v(0.2, 0.28)
    elif kind == "ring":
        p, m = v(0, TAU), rng.choice([2, 3, 4])
        B = [((0.6 + 0.06 * math.sin(m * a + p)) * math.cos(a), (0.6 + 0.06 * math.sin(m * a + p)) * math.sin(a), 0.1 * math.sin(2 * a + p), 0.2 + 0.06 * math.sin(m * a + p * 2)) for a in (TAU * i / 14 for i in range(14))]
        k = 0.14
    else:                                                                     # a heavy drop with a neck
        B = [(0, 0.35, 0, v(0.42, 0.52)), (v(-0.08, 0.08), -0.15, 0, 0.26), (v(-0.14, 0.14), -0.5, 0, 0.17), (v(-0.2, 0.2), -0.8, 0, v(0.12, 0.22)), (v(-0.5, 0.5), 0.5, 0.1, 0.25)]
        k = 0.24
    return B, k, kind


def _blob(rng, n, light, soft=False):
    """One blob on an n x n grid: covered or not, its own light 0..1, and how far the surface leans three ways.
    soft: in a video it also changes its shape."""
    B, k, kind = _balls(rng)
    ax, ay, az = (rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(0, TAU)) if kind != "ring" else (rng.uniform(-0.85, 0.85), rng.uniform(-0.6, 0.6), 0)
    P = np.array([b[:3] for b in B], float)
    r = np.array([b[3] for b in B], float)
    for a, i, j in ((ax, 1, 2), (ay, 0, 2), (az, 0, 1)):
        c, s = math.cos(a), math.sin(a)
        P[:, i], P[:, j] = P[:, i] * c - P[:, j] * s, P[:, i] * s + P[:, j] * c
    lo, hi = (P - r[:, None]).min(0), (P + r[:, None]).max(0)                 # to the middle, and to one size
    P -= (lo + hi) / 2
    s = 0.93 / max(np.hypot(P[:, 0], P[:, 1]) + r + k * 0.12)
    P, r, k = P * s, r * s, k * s
    from . import anim
    t = anim.t()
    if t is not None:                                                         # it turns on a leaning axis; its size is that of its widest side
        if soft:
            from . import clay
            P, r = clay.squeeze(P, r)
        P -= P.mean(0) * 0.6
        q = 0.95 / max(0.95, (np.sqrt((P ** 2).sum(1)) + r + k * 0.12).max())
        P, r, k = P * q, r * q, k * q
        a = TAU * t * anim.per_loop(9) * (1 if ax > 0 else -1)
        for a_, i, j in ((0.35, 0, 1), (a, 0, 2), (-0.35, 0, 1)):
            c, s = math.cos(a_), math.sin(a_)
            P[:, i], P[:, j] = P[:, i] * c - P[:, j] * s, P[:, i] * s + P[:, j] * c
    hit, a = _march(rng, P, r, k, light, n, n, n / 2.1)
    return hit, a[:3]


def _march(rng, P, r, k, light, w, h, u, rough=0.018):
    """Balls melted together, seen from the front on a w x h grid with u cells to the unit. Gives where they are, and four pictures:
    light, shine, lean, and the way the surface faces (3 x h x w). rough: how uneven the skin is."""
    wob = [(rng.uniform(1.6, 3.4), rng.uniform(1.6, 3.4), rng.uniform(1.6, 3.4), rng.uniform(0, TAU)) for _ in range(2)]
    live = anim.t() is not None                                               # (a video needs very many of them: the short way)
    kk, F32 = k * 0.42, np.float32
    Pf, rf = np.asarray(P, F32), np.asarray(r, F32)

    def field(x, y, z):
        if live:
            e = np.zeros(x.shape, F32)
            for (a, b, c), q in zip(Pf, rf):
                g, i, j = x - a, y - b, z - c
                e += np.exp((q - np.sqrt(g * g + i * i + j * j)) * F32(1 / kk))
            d = -np.log(e + F32(1e-30)) * F32(kk)
            for a, b, c, p in wob:
                d += F32(rough) * np.sin(x * F32(a * 2) + F32(p)) * np.sin(y * F32(b * 2) + F32(p * 1.7)) * np.sin(z * F32(c * 2) + F32(p * 0.6))
            return d
        e = 0.0
        for (a, b, c), q in zip(P, r):
            e = e + np.exp(-(np.sqrt((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2) - q) / (k * 0.42))
        d = -np.log(e + 1e-30) * k * 0.42
        for a, b, c, p in wob:
            d = d + rough * np.sin(a * 2 * x + p) * np.sin(b * 2 * y + p * 1.7) * np.sin(c * 2 * z + p * 0.6)
        return d
    x, y = np.meshgrid((np.arange(w) + 0.5 - w / 2) / u, (np.arange(h) + 0.5 - h / 2) / u)
    x, y = x.ravel(), y.ravel()
    z = np.full(x.shape, -1.35)
    on = np.arange(x.size)
    hit = np.zeros(x.size, bool)
    if live:                                                                  # only where a ray can meet it at all, and from just before that
        x, y = x.astype(F32), y.astype(F32)
        z = np.full(x.shape, 9.0, F32)
        for (a, b, c), q in zip(Pf, rf):
            R = q + F32(kk * math.log(len(rf)) + 2 * rough + 0.004)
            dd = R * R - (x - a) ** 2 - (y - b) ** 2
            z = np.where(dd > 0, np.minimum(z, c - np.sqrt(np.maximum(dd, 0))), z)
        on = np.where(z < 9)[0]
        z = np.maximum(z, F32(-1.35))
    for i in range(300):
        d = field(x[on], y[on], z[on])
        z[on] += d * 0.86 if i < 46 else np.maximum(d * 0.86, F32(0.01))      # those that graze an edge creep along it: they are helped on to what lies behind, or a line stays bare
        got = d < 0.004
        hit[on[got]] = True
        on = on[~got & (z[on] < 1.3)]
        if not on.size:
            break
    I = np.where(hit)[0]
    X, Y, Z, e = x[I], y[I], z[I], 0.012
    N = np.stack([field(X + e, Y, Z) - field(X - e, Y, Z), field(X, Y + e, Z) - field(X, Y - e, Z), field(X, Y, Z + e) - field(X, Y, Z - e)])
    N /= np.sqrt((N ** 2).sum(0)) + 1e-9
    lx, ly, lz = light
    near = np.clip(field(X + N[0] * 0.2, Y + N[1] * 0.2, Z + N[2] * 0.2) / 0.2, 0, 1)           # creases stay darker
    lit = np.ones(X.size)                                                     # its own shadow on itself
    t = 0.09
    for _ in range(9):
        d = field(X + lx * t, Y + ly * t, Z + lz * t)
        lit = np.minimum(lit, np.clip(9 * d / t + 0.35, 0, 1))
        t += 0.085
    v, gl, lean = _light(N, light, X, Y, near, lit)
    out = [np.zeros(w * h) for _ in range(3)]
    for q, t in zip(out, (v, gl, lean)):
        q[I] = t
    F = np.zeros((3, w * h))
    F[:, I] = N
    return hit.reshape(h, w), [q.reshape(h, w) for q in out] + [F.reshape(3, h, w)]


def _light(N, light, X, Y, near=1.0, lit=1.0):
    """How bright, how shiny and how far a surface leans, from the way it faces."""
    lx, ly, lz = light
    dif = N[0] * lx + N[1] * ly + N[2] * lz
    hz = lz - 1.0
    hl = math.sqrt(lx * lx + ly * ly + hz * hz)
    shine = np.clip((N[0] * lx + N[1] * ly + N[2] * hz) / hl, 0, 1)
    edge = np.clip(1 + N[2], 0, 1)
    v = 0.07 + 0.27 * near * (0.6 + 0.4 * N[1] * -1) + 0.5 * np.clip(dif * 0.88 + 0.12, 0, 1) * (0.3 + 0.7 * lit)
    v = v + 0.1 * edge ** 3 * np.clip(N[0] * -lx + N[1] * -ly, 0, 1)                             # a little light back from the page
    return np.clip(v, 0, 0.93), np.clip((shine - 0.945) / 0.04, 0, 1), 0.5 + 0.5 * np.clip(0.75 * N[1] * -1 + 0.6 * N[0] * -1 + 0.5 * np.sin(2.2 * X + 1.7 * Y), -1, 1)


def _soft(M, r):
    """Blur a mask with two box passes."""
    for ax in (0, 1, 0, 1):
        q = np.cumsum(np.pad(M, [(r + 1, r) if a == ax else (0, 0) for a in (0, 1)], mode="constant"), axis=ax)
        n = M.shape[ax]
        M = (np.take(q, np.arange(n) + 2 * r + 1, ax) - np.take(q, np.arange(n), ax)) / (2 * r + 1)
    return M


def _pixels(doc, layer, idx, px, cols, W, H):
    """Runs of one colour as rectangles, painted from the top left. Each reaches well under the runs painted after it, to the right
    and below, so no line can show between two pixels; where only the page follows it ends on the grid."""
    rows, n = idx.shape
    I = np.zeros((rows + 1, n + 1), int)
    I[:rows, :n] = idx
    e, L = px * 0.6, None

    def put(x, y, w, h, c):
        nonlocal L
        if L is None:
            L = doc.layer(layer)
        L.append(Shape(rect(x, y, w, h), fill=c))
    for j in range(rows):
        r, low = I[j], I[j + 1] > 0
        cut = np.where((np.diff(r) != 0) | (np.diff(low) != 0))[0] + 1
        cut = [0, *cut.tolist(), n]
        r, low = r.tolist(), low.tolist()
        for a, b in zip(cut, cut[1:]):
            if a >= b or not r[a]:
                continue
            down, right = low[a], r[b] > 0
            if right and down and not low[b]:                                 # nothing would cover the corner
                put(a * px, j * px, min(W, b * px + e) - a * px, min(H, (j + 1) * px) - j * px, cols[r[a]])
                right = False
            put(a * px, j * px, min(W, b * px + e * right) - a * px, min(H, (j + 1) * px + e * down) - j * px, cols[r[a]])


def dither_blobs(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    look = ch(["soft", "soft", "soft", "soft", "sheen", "sheen", "ink"])
    how = ch(["scatter", "scatter", "scatter", "pile", "pile", "giant", "grid"])
    nm, bg, C = ch({"soft": SOFT, "sheen": SHEEN, "ink": INK}[look])
    want = params.get().background                                            # a page asked for by name: a colour set that suits it
    if want == "dark" and luminance(bg) > 0.1:
        nm, bg, C = ch([q for q in {"soft": SOFT, "sheen": SHEEN, "ink": INK}[look] if luminance(q[1]) < 0.1])
    elif want in ("white", "light"):
        nm, bg, C = ch([q for q in {"soft": SOFT, "sheen": SHEEN, "ink": INK}[look] if luminance(q[1]) > 0.3])
        bg = "#FFFFFF" if want == "white" and look != "ink" else bg
    lit_up = clay.glows(rng)
    nm, bg, C = picks.dress((nm, bg, C)) if not lit_up else (lit_up[0], lit_up[1][0], lit_up[2])
    look = "glow" if lit_up else look
    m = min(W, H)
    px = m / ch([150, 180, 210] if how != "giant" else [130, 160, 190])
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    if cols * rows > 75000:
        px *= math.sqrt(cols * rows / 75000)
        cols, rows = math.ceil(W / px), math.ceil(H / px)
    M, A = m / px, cols / rows
    # ---- where they lie: x, y, half size, all in cells
    S = []
    if how == "grid":
        ny = ch([2, 3, 3, 4])
        nx = max(2, round(ny * A)) if A >= 1 else ny
        ny = ny if A >= 1 else max(2, round(nx / A))
        c = min(cols / nx, rows / ny)
        S = [(cols * (i + 0.5) / nx, rows * (j + 0.5) / ny, c * v(0.4, 0.44)) for j in range(ny) for i in range(nx)]
    elif how == "giant":
        n = ch([3, 4, 5]) + (max(A, 1 / A) > 1.7)
        for i in range(n):
            for _ in range(60):
                q = (v(0.05, 0.95) * cols, v(0.05, 0.95) * rows, M * v(0.3, 0.6) * (1 if i < 3 else 0.6))
                if all(math.hypot(q[0] - a, q[1] - b) > (q[2] + r) * 0.72 for a, b, r in S):
                    S.append(q)
                    break
    else:
        tight, big = (0.97, 0.2) if how == "scatter" else (0.7, 0.24)
        for i in range(1400):
            f = 1 - i / 1400
            r = M * (big * (0.5 + 0.5 * f) * v(0.72, 1.0))
            x, y = v(r, cols - r) if how == "scatter" else v(0, cols), v(r, rows - r) if how == "scatter" else v(0, rows)
            if all(math.hypot(x - a, y - b) > (r + c) * tight for a, b, c in S):
                S.append((x, y, r))
            if len(S) >= (60 if how == "pile" else 34):
                break
        S.sort(key=lambda q: q[2] * v(0.8, 1.2), reverse=how == "pile")
    sg = ch([-1, 1])
    L = (sg * v(0.4, 0.62), -v(0.5, 0.72), -0.75)
    q = math.sqrt(sum(a * a for a in L))
    L = tuple(a / q for a in L)
    # ---- one ramp for the page and one for each colour
    dark = sum(int(bg[i:i + 2], 16) for i in (1, 3, 5)) < 200
    page = [mix(bg, "#000000" if not dark else "#000000", 0.5), mix(bg, "#1B1436", 0.2 if not dark else 0.45), bg]
    if look == "ink":
        page = [C[0], bg] if bg == C[1] else [mix(bg, C[0], 0.9), bg]
        ramps = [C]
    elif look in ("sheen", "glow"):
        ramps = [C]
        page = list(lit_up[1]) if lit_up else page
    else:
        ramps = [[mix(mix(c, "#2A0F5C", 0.62), "#000000", 0.12), mix(c, "#4A1470", 0.26), c, mix(c, "#FFFFFF", 0.42), mix(c, "#FFFFFF", 0.9)] for c in C]
    R = np.zeros((rows, cols), int)
    V = np.ones((rows, cols))
    rng.shuffle(ramps)
    last = None
    far = {"scatter": 0.16, "grid": 0.16, "pile": 0.2, "giant": 0.12}[how]
    say = {"scatter": "Floating Soft Blobs", "pile": "Pile Of Overlapping Squishy Blobs", "giant": "Giant Close Up Blobs", "grid": "Rows Of Different Soft Blobs"}[how]
    title = f"Dithered 3D {say} In {nm} Colors, Retro Pixel Shading With Soft Shadows, Abstract Organic Shapes Background"
    info = _out("dither_blobs", "Dithered 3D Blobs", title, ["Dithered 3D Blobs", "Retro Pixel Blob Shapes", "Squishy Organic Shapes"], "Soft 3D blobs, no two alike, shaded with an ordered dither.",
                ["dither", "blob", "3d", "pixel", "retro", "organic", "abstract", "fluid", "puffy", "bitmap", "y2k", "squishy", "gradient", "metaball", nm.lower()], (C + C)[:3], bg)
    live, cuts = anim.t() is not None, []

    def shape():
        """Every blob of this moment, cut out: (its half size in pixels, what it is, its shadow and where that falls)."""
        out, was = [], None
        for x, y, r in S:
            n = max(8, round(2 * r * 1.05))
            hit, (lum, gl, lean) = _blob(rng, n, L, True)
            was = ch([k for k in range(len(ramps)) if k != was] or [0])
            val = shade(lum, gl, lean)
            b = max(1, round(r * 0.07))
            pad = 3 * b + 2
            sh = np.clip((_soft(np.pad(hit.astype(float), pad), b) - 0.14) / 0.86, 0, 1)
            out.append((n / 2, hit, np.where(hit, val, 0), was, sh * {"ink": 0.62, "glow": 0.0}.get(look, 0.56), -L[0] * r * far * 2.4 - pad, -L[1] * r * far * 2.4 - pad))
        return out

    def shade(lum, gl, lean):
        if look == "sheen":
            val = np.clip(0.1 + 0.62 * lean * (0.35 + 0.65 * np.clip(lum * 1.5, 0, 1)) + 0.26 * lum, 0, 0.9)
        elif look == "ink":
            val = np.clip(lum * 1.32 - 0.1, 0, 1)
        elif look == "glow":                                                  # it shines by itself
            val = np.clip(0.10 + 0.60 * np.clip(lean, 0, 1) + 0.26 * lum, 0, 0.95)
        else:
            val = lum * 0.86
        return np.clip(val + gl * (1 - val), 0, 1)

    def told(doc, V, R, O):
        """For effects on single blobs: whose each pixel is, and the same without dots."""
        from . import press
        if not press.wanted():
            return doc

        def smooth():
            from .geoart102 import _between
            a = np.zeros((rows, cols, 3), np.float32)
            for k, ramp in enumerate([page] + ramps):
                on = R == k
                a[on] = _between(ramp, V[on] * (len(ramp) - 1)) if len(ramp) > 1 else 0
            return a, O, px
        doc.parts = {"blobs": [(i + 1, r, 0 < x < cols and 0 < y < rows) for i, (x, y, r) in enumerate(S)], "whose": (O, px), "soft": smooth, "seed": round(sum(q[0] * 97 + q[1] for q in S) * 10) % 2 ** 31}
        return doc
    if live:
        cuts = clay.kept("dither_blobs", W, H, shape)
        doc, P = Doc(W, H, bg), clay.Tones(rows, cols, 1)
        P.D[:] = 1.0
        O, num = np.zeros((rows, cols), np.int64), {id(q): i + 1 for i, q in enumerate(cuts)}
        way = clay.path(["bounce", "bounce", "hover", "scroll"] if how in ("scatter", "grid") else ["hover", "scroll"])
        spots = clay.places(S, cols, rows, way)
        for first in (True, False) if dark else (None,):                      # on a dark page no shadow falls on another blob
            for cut, at, (ax, ay, z) in sorted(zip(cuts, spots, clay.depth(S, cols, rows)), key=lambda q: q[2][2]):
                half, hit, val, k, sh, dx, dy = cut
                for x, y in at:
                    q = P.at(sh, x - half + dx * (0.55 + 0.9 * z) + ax * 0.25, y - half + dy * (0.55 + 0.9 * z) + ay * 0.25) if first is not False else None
                    x, y = x + ax, y + ay
                    if q:
                        P.D[0][q[0]] *= np.where(P.R[q[0]] == 0, 1 - q[1], 1 - q[1] * (0.85 if look != "glow" else 0.12))
                    q = P.at(np.stack([hit, val]), x - half, y - half) if not first else None
                    if q:
                        on = q[1][0] > 0.5
                        P.D[0][q[0]] = np.where(on, q[1][1] / np.maximum(q[1][0], 1e-3), P.D[0][q[0]])
                        P.R[q[0]] = np.where(on, k + 1, P.R[q[0]])
                        O[q[0]] = np.where(on, num[id(cut)], O[q[0]])
        th, I, pal_ = clay.screen(rows, cols), np.zeros((rows, cols), int), []
        if look == "glow":
            P.D[0] = np.where(P.R == 0, clay.halo(rows, cols, [(x + ax, y + ay, half * 0.85) for (half, *_q), at, (ax, ay, _z) in zip(cuts, spots, clay.depth(S, cols, rows)) for x, y in at]) * 0.92, P.D[0])
        for k, ramp in enumerate([page] + ramps):
            on = P.R == k
            I[on] = (np.clip(np.floor(P.D[0] * (len(ramp) - 1) + th * 0.998), 0, len(ramp) - 1).astype(int) + len(pal_))[on]
            pal_ += ramp
        return told(clay.show(doc, I, pal_, px), P.D[0], P.R, O), info
    O = np.zeros((rows, cols), np.int64)
    for i, (x, y, r) in enumerate(S):
        n = max(8, round(2 * r * 1.05))
        hit, (lum, gl, lean) = _blob(rng, n, L)
        x0, y0 = round(x - n / 2), round(y - n / 2)
        pick = [k for k in range(len(ramps)) if k != last] or [0]
        last = ch(pick)
        val = shade(lum, gl, lean)
        # the shadow first: thrown away from the light, soft, over everything below
        dx, dy, b = round(-L[0] * r * far * 2.4), round(-L[1] * r * far * 2.4), max(1, round(r * 0.07))
        pad = 3 * b + 2
        sh = np.clip((_soft(np.pad(hit.astype(float), pad), b) - 0.14) / 0.86, 0, 1)
        for a, X0, Y0, what in ((sh, x0 + dx - pad, y0 + dy - pad, "shadow"), (hit, x0, y0, "blob")):
            h, w = a.shape
            u0, u1, w0, w1 = max(0, X0), min(cols, X0 + w), max(0, Y0), min(rows, Y0 + h)
            if u0 >= u1 or w0 >= w1:
                continue
            sl, src = (slice(w0, w1), slice(u0, u1)), (slice(w0 - Y0, w1 - Y0), slice(u0 - X0, u1 - X0))
            if what == "shadow":
                on = R[sl] == 0
                V[sl] *= np.where(on, 1 - a[src] * {"ink": 0.62, "glow": 0.0}.get(look, 0.56), 1 - a[src] * (0.55 if look != "glow" else 0.12))
            else:
                g = a[src]
                R[sl][g] = last + 1
                O[sl][g] = i + 1
                V[sl][g] = val[src][g]
    if look == "glow":
        V = np.where(R == 0, clay.halo(rows, cols, [(x, y, r * 0.85) for x, y, r in S]) * 0.92, V)
    th = np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2))[:rows, :cols]
    pal_, idx = [None], np.zeros((rows, cols), int)
    for i, ramp in enumerate([page] + ramps):
        on = R == i
        q = np.clip(np.floor(V * (len(ramp) - 1) + th * 0.998), 0, len(ramp) - 1).astype(int)
        idx[on] = q[on] + len(pal_)
        pal_ += ramp
    idx[idx == len(page)] = 0                                                 # the bare page needs no pixels
    doc = Doc(W, H, bg)
    _pixels(doc, "Blobs", idx, px, pal_, W, H)
    return told(doc, V, R, O), info


INKS = ["#00AEEF", "#EC008C", "#FFE600", "#231F20"]


def _screen(rows, cols, how, k, cell):
    """The threshold for one ink. pixel: the ordered dither, shifted for each ink. dot: round dots on a turned grid, as in print."""
    if how == "pixel":
        a, b = ((0, 0), (3, 5), (6, 2), (1, 4))[k]
        return np.roll(np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2)), (a, b), (0, 1))[:rows, :cols] * 0.98 + 0.01
    t = math.radians((15, 75, 0, 45)[k])
    y, x = np.mgrid[0:rows, 0:cols] + 0.5
    u, w = (x * math.cos(t) + y * math.sin(t)) / cell * TAU, (-x * math.sin(t) + y * math.cos(t)) / cell * TAU
    q = (2 - np.cos(u) - np.cos(w)) / 4                                       # 0 at the middle of a dot
    return np.clip(np.argsort(np.argsort(q.ravel())).reshape(q.shape) / q.size, 0.01, 0.99)


def cmyk_blobs(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    how = ch(["cross", "cross", "cross", "split", "split", "process", "process"])
    lay = ch({"cross": ["pile", "pile", "giant"], "split": ["scatter", "giant", "pile"], "process": ["scatter", "pile", "giant"]}[how])
    net = ch(["pixel", "pixel", "dot"])
    paper = ch(["#FFFFFF", "#F6F2E9", "#FBF6EA"])
    if params.get().background == "white":
        paper = "#FFFFFF"
    m, A = min(W, H), max(W / H, H / W)
    px = m / (ch([170, 200, 230]) if net == "pixel" else 330)
    top = 80000 if net == "pixel" else 150000
    if (W / px) * (H / px) > top:
        px = math.sqrt(W * H / top)
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    M = m / px
    S = []
    want, sizes, tight = {"pile": (26, (0.13, 0.27), 0.55 if how == "cross" else 0.72), "giant": (6, (0.26, 0.5), 0.62 if how != "cross" else 0.5), "scatter": (24, (0.09, 0.21) if how != "split" else (0.14, 0.24), 0.98)}[lay]
    want = round(want * min(2.2, A / 1.4))
    for i in range(1200):
        r = M * (sizes[1] + (sizes[0] - sizes[1]) * (i / 1200) ** 0.5) * v(0.85, 1.0)
        x, y = (v(r, cols - r), v(r, rows - r)) if lay == "scatter" else (v(0, cols), v(0, rows))
        if all(math.hypot(x - a, y - b) > (r + c) * tight for a, b, c in S):
            S.append((x, y, r))
            if len(S) >= want:
                break
    sg = ch([-1, 1])
    L = [sg * v(0.4, 0.6), -v(0.5, 0.7), -0.75]
    q = math.sqrt(sum(a * a for a in L))
    L = tuple(a / q for a in L)
    D = np.zeros((4, rows, cols))                                             # how much of each ink lies where

    def lay_on(P, g, val, X0, Y0, add=False):
        h, w = g.shape
        u0, u1, w0, w1 = max(0, X0), min(cols, X0 + w), max(0, Y0), min(rows, Y0 + h)
        if u0 < u1 and w0 < w1:
            sl, sr = (slice(w0, w1), slice(u0, u1)), (slice(w0 - Y0, w1 - Y0), slice(u0 - X0, u1 - X0))
            P[sl] = np.maximum(P[sl], val[sr]) if add else np.where(g[sr], val[sr], P[sl])
    a0 = v(0, TAU)
    off = [(math.cos(a0 + TAU * i / 3), math.sin(a0 + TAU * i / 3)) for i in range(3)]
    slip = v(0.05, 0.12)
    used, live, cuts = [], anim.t() is not None, []
    mixes = [(1, 0.12, 0), (0.1, 1, 0.1), (0, 0.2, 1), (0, 0.9, 1), (1, 0, 0.95), (0.9, 0.85, 0), (0, 0.5, 1), (0.6, 0, 0.9), (0.1, 0.75, 0.3)]
    rng.shuffle(mixes)
    dots = lambda: max(5.0, M / ch([48, 58, 68]))                             # (drawn after the blobs, always)
    pal_ = [paper] + [_blend(paper, INKS, k, "multiply") for k in range(1, 16)]
    say = {"cross": "Overlapping Transparent Blobs", "split": "Misregistered Color Split Blobs", "process": "Full Color Squishy Blobs"}[how]
    grain = "Pixel Dither" if net == "pixel" else "Halftone Dots"
    title = f"CMYK 3D {say} In {grain}, Cyan Magenta Yellow Overprint, Retro Print Style Abstract Organic Shapes Background"
    info = _out("cmyk_blobs", "CMYK 3D Blobs", title, ["CMYK 3D Blobs", "Overprint Blob Shapes", "Halftone Organic Shapes"], "Soft 3D blobs in cyan, magenta and yellow ink that mix where they cross; no two alike.",
                ["cmyk", "blob", "3d", "overprint", "halftone", "dither", "cyan", "magenta", "yellow", "print", "retro", "organic", "abstract", "riso", "screen print", "y2k"], INKS[:3], paper)

    def shape():
        """The blobs of this moment. Those whose inks mix: (ink, covered, how much, second ink, how much); the others cut out, with their shadow."""
        out = []
        raw = [_blob(rng, max(10, round(2.1 * r)), L, True) for _x, _y, r in S] if how != "cross" else None
        for i, (x, y, r) in enumerate(S):
            n = max(10, round(2.1 * r))
            hit, (lum, gl, lean) = raw[i] if raw else _blob(rng, n, L, True)
            dark, shine = np.clip((0.8 - lum) / 0.68, 0, 1), 1 - gl
            if how == "cross":
                near = [min([(math.hypot(x - a, y - b) / (r + c), v(0, 1)) for (a, b, c), z in zip(S, used) if z == q] or [(9, v(0, 1))]) for q in range(3)]
                k = near.index(max(near))
                used.append(k)
                k2 = (k + ch([1, 2])) % 3 if i % 3 == 0 else None
                out.append((n / 2, k, hit, np.clip(0.2 + 1.0 * dark ** 0.85, 0, 1) * shine, k2, np.clip(dark * 1.5 - 0.75, 0, 1) * shine * hit))
                continue
            if how == "split":
                d = r * slip * 2
                e_ = [(round(off[k][0] * d), round(off[k][1] * d)) for k in range(3)]
                p = max(max(abs(a), abs(b)) for a, b in e_)
                I, on = np.zeros((4, n + 2 * p, n + 2 * p), np.float32), np.zeros((n + 2 * p, n + 2 * p), bool)
                for k, (a, b) in enumerate(e_):
                    e = np.clip(dark * 1.12 + 0.3 * (np.clip(1 - np.abs(lean * 3 - k), 0, 1) - 0.45), 0, 1) * shine
                    sl = (slice(p + b, p + b + n), slice(p + a, p + a + n))
                    I[k][sl] = hit * e
                    on[sl] |= hit
                out.append((n / 2 + p, on, I, None, 0, 0))
                continue
            c = mixes[i % len(mixes)]
            b = max(1, round(r * 0.07))
            o = 3 * b + 8
            sh = np.clip((_soft(np.pad(hit.astype(float), o), b) - 0.14) / 0.86, 0, 1) * 0.5
            I = np.stack([np.clip(c[k] * (0.45 + 0.75 * dark) + 0.45 * np.clip(dark - 0.62, 0, 1), 0, 1) * shine for k in range(3)] + [np.clip(dark * 1.5 - 1.0, 0, 0.7)]) * hit
            out.append((n / 2, hit, I, sh, -o - L[0] * r * 0.3, -o - L[1] * r * 0.3))
        return out, dots()
    if live:
        cuts, cell = clay.kept("cmyk_blobs", W, H, shape)
        doc, P = Doc(W, H, paper), clay.Tones(rows, cols, 4)
        net_ = _nets(rows, cols, [], net, cell)
        spots = clay.places(S, cols, rows, clay.path(["bounce", "bounce", "hover", "scroll"] if lay == "scatter" else ["hover", "scroll"]))
        if how == "cross":                                                    # the inks mix on the page itself
            for (half, k, hit, a, k2, b), at, (ax, ay, _z) in zip(cuts, spots, clay.depth(S, cols, rows)):
                for x, y in at:
                    x, y = x + ax, y + ay
                    q = P.at(np.stack([hit, a * hit, b]), x - half, y - half)
                    if q:
                        P.D[k][q[0]] = np.where(q[1][0] > 0.5, q[1][1] / np.maximum(q[1][0], 1e-3), P.D[k][q[0]])
                        if k2 is not None:
                            P.D[k2][q[0]] = np.maximum(P.D[k2][q[0]], q[1][2])
        else:
            for (half, on, I, sh, dx, dy), at, (ax, ay, _z) in sorted(zip(cuts, spots, clay.depth(S, cols, rows)), key=lambda q: q[2][2]):
                for x, y in at:
                    q = P.at(sh, x - half + dx + ax * 0.25, y - half + dy + ay * 0.25) if sh is not None else None
                    x, y = x + ax, y + ay
                    if q:
                        P.D[3][q[0]] = np.maximum(P.D[3][q[0]], q[1])
                    q = P.at(np.concatenate([on[None], I]), x - half, y - half)
                    if q:                                                     # it covers whatever lay there
                        P.D[(slice(None),) + q[0]] = np.where(q[1][0] > 0.5, q[1][1:] / np.maximum(q[1][0], 1e-3), P.D[(slice(None),) + q[0]])
        return clay.show(doc, sum((P.D[k] > net_[k][:rows, :cols]).astype(int) << k for k in range(4)), pal_, px), info
    for i, (x, y, r) in enumerate(S):
        n = max(10, round(2.1 * r))
        hit, (lum, gl, lean) = _blob(rng, n, L)
        x0, y0 = round(x - n / 2), round(y - n / 2)
        dark = np.clip((0.8 - lum) / 0.68, 0, 1)                              # 0 in the light, 1 in the shade
        shine = 1 - gl
        if how == "cross":                                                    # one ink for each blob: they mix where they cross
            near = [min([(math.hypot(x - a, y - b) / (r + c), v(0, 1)) for (a, b, c), z in zip(S, used) if z == q] or [(9, v(0, 1))]) for q in range(3)]
            k = near.index(max(near))                                         # never the ink of the blob beside it, if it can be helped
            used.append(k)
            lay_on(D[k], hit, np.clip(0.2 + 1.0 * dark ** 0.85, 0, 1) * shine, x0, y0)
            if i % 3 == 0:                                                    # some get a second ink in the shade
                k2 = (k + ch([1, 2])) % 3
                lay_on(D[k2], hit, np.clip(dark * 1.5 - 0.75, 0, 1) * shine * hit, x0, y0, True)
        elif how == "split":                                                  # all three inks, printed a little beside each other
            d = r * slip * 2
            for k in range(3):
                e = np.clip(dark * 1.12 + 0.3 * (np.clip(1 - np.abs(lean * 3 - k), 0, 1) - 0.45), 0, 1) * shine
                lay_on(D[k], hit, e, x0 + round(off[k][0] * d), y0 + round(off[k][1] * d))
        else:                                                                 # process colour: a mix for each blob, black in the creases
            c = mixes[i % len(mixes)]
            pad = 8
            b = max(1, round(r * 0.07))
            sh = np.clip((_soft(np.pad(hit.astype(float), 3 * b + pad), b) - 0.14) / 0.86, 0, 1)
            o = 3 * b + pad
            lay_on(D[3], sh > 0, sh * 0.5, x0 - o - round(L[0] * r * 0.3), y0 - o - round(L[1] * r * 0.3), True)
            for k in range(3):
                lay_on(D[k], hit, np.clip(c[k] * (0.45 + 0.75 * dark) + 0.45 * np.clip(dark - 0.62, 0, 1), 0, 1) * shine, x0, y0)
            lay_on(D[3], hit, np.clip(dark * 1.5 - 1.0, 0, 0.7), x0, y0)
    idx, cell = np.zeros((rows, cols), int), dots()
    for k in range(4):
        idx += (D[k] > _screen(rows, cols, net, k, cell)).astype(int) << k
    doc = Doc(W, H, paper)
    _pixels(doc, "Inks", idx, px, pal_, W, H)
    return doc, info


_NETS = {}                                                                    # the screens of the last page: sorting them takes a while


def _nets(rows, cols, S, net, cell):
    z = round(2.4 * max(q[2] for q in S)) + 40 if S else 0
    key = (max(rows, z), max(cols, z), net, cell)
    if key not in _NETS:
        _NETS.clear()
        _NETS[key] = [_screen(key[0], key[1], net, k, cell) for k in range(4)]
    return _NETS[key]


def _own(gen):
    def make(rng, W, H, pal=None):
        doc, info = gen(rng, W, H, pal)
        info["own_page"] = True
        return doc, info
    return make


STYLES = {"dither_blobs": "Dithered 3D blobs", "cmyk_blobs": "CMYK 3D blobs"}
GENERATORS = {"dither_blobs": _own(dither_blobs), "cmyk_blobs": _own(cmyk_blobs)}
