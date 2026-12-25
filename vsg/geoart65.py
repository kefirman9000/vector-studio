"""Liquid 3D blobs (own designs): the soft blobs meet the lava lamp. One mass of balls that drift, stretch, touch, join and let go
again, while the skin wobbles.
  blob_lava  - dithered light, colours that run into each other
  blob_ink   - cyan, magenta and yellow masses that mix where they cross, or one mass printed out of register
  blob_metal - chrome, gold and oil slick"""
import math

import numpy as np

from . import anim, params
from .core import Doc, luminance, mix
from .geoart import _out
from .geoart61 import INKS, SHEEN, SOFT, _pixels, _screen
from .geoart62 import LAVA, Grid, _behind, _float, _ramp, _shadow, _sun
from .retro3d import BAYER, _blend

TAU = math.tau


def _soft01(x):
    """0..1 with soft ends."""
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Mass:
    """Balls melted together over a whole page of w x h cells; m: its short side. Everything is a function of the loop time."""

    def __init__(s, rng, w, h, m, lay, size=1.0, colours=1, pools=(1, 1), edge=1.0, dens=1.0):
        v, ch = rng.uniform, rng.choice
        s.w, s.h, s.m, s.lay = w, h, m, lay
        s.S = [0.085 * m * edge if pools[0] else -0.3 * m, h - 0.105 * m * edge if pools[1] else h + 0.3 * m]                 # where the wax of the two pools ends
        s.B = []                                                              # x, y, size, colour, and how each moves
        A = w * h / (m * m)
        big = lambda x, y, r, c, far: s.B.append((x, y, r, c, [(1, v(0, TAU), v(0.4, 1.0) * far, v(0, TAU)) for _ in range(2)] + [(2, v(0, TAU), 0.25 * far, v(0, TAU))], None))
        col = lambda: rng.randrange(colours)
        if lay == "one":                                                      # a single heap in the middle that cannot keep still
            c0 = col()
            big(w / 2, h / 2, 0.27 * m * size, c0, 0.05)
            n, t0 = rng.randint(7, 10), v(0, TAU)
            for i in range(n):
                a = t0 + TAU * i / n + v(-0.2, 0.2)
                q = v(0.27, 0.40) * m
                big(w / 2 + q * math.cos(a) * (1.45 if w > h * 1.2 else 1), h / 2 + q * math.sin(a) * (1.45 if h > w * 1.2 else 1), v(0.09, 0.17) * m * size, (c0 + i) % colours, 0.13)
        elif lay == "few":                                                    # several, near enough to touch now and then
            n = max(2, round(v(5, 8) * A ** 0.8 * dens))
            P = []
            for i in range(600):
                x, y = v(0.08, 0.92) * w, v(0.08, 0.92) * h
                if all(math.hypot(x - a, y - b) > m * (0.34 if dens >= 1 else 0.40) for a, b in P):
                    P.append((x, y))
                    if len(P) >= n:
                        break
            for x, y in P:
                c, r = col(), v(0.10, 0.155) * m * size
                big(x, y, r, c, 0.06)
                for _ in range(rng.randint(1, 3)):
                    a = v(0, TAU)
                    big(x + r * 1.1 * math.cos(a), y + r * 1.1 * math.sin(a), r * v(0.45, 0.75), c if rng.random() < 0.6 else col(), 0.12)
        else:                                                                 # lava: pools above and below, and wax on its way between them
            s.lanes, x = [], v(-0.1, 0.12) * m
            while x < w + 0.1 * m:
                r = m * ch([v(0.052, 0.07), v(0.075, 0.10), v(0.10, 0.128)]) * size
                a = r * v(1.3, 1.65)                                          # it goes up on one side of its lane and comes down on the other
                x += a + r * 1.05
                s.lanes.append((x, r, a * ch([-1, 1]), rng.randint(5, 6) if r < 0.09 * m else 5, v(0, 1), col(), v(0, TAU), rng.random() < 0.5))
                x += a + r * 1.05 + v(0.0, 0.05) * m
            step = 0.075 * m
            s.pool = [(i * step, e, v(0.88, 1.12), v(0, TAU), c) for e in (0, 1) if pools[e] for c in (col(),) for i in range(-2, math.ceil(w / step) + 3)]
        s.skin = [(v(2.0, 4.2) * ch([-1, 1]), v(2.0, 4.2) * ch([-1, 1]), ch([1, 1, 2]) * ch([-1, 1]), v(0, TAU), v(0.007, 0.013)) for _ in range(4)]
        s.seed = v(0, 1)

    def at(s, T):
        """Where the balls are now, in units of the short side."""
        rate = {"calm": 0.6, "lively": 1.5}.get(anim._ACT.get(), 1.0)
        turns = anim.per_loop(11 / rate) if anim.t() is not None else 1
        amp = {"calm": 0.7, "lively": 1.35}.get(anim._ACT.get(), 1.0)
        out = []
        if s.lay == "lava":
            return s._lamp(T, rate, amp)
        for x, y, r, c, M, rise in s.B:
            dx = dy = 0.0
            for k, p, a, q in M:
                dx += a * amp * math.sin(TAU * k * turns * T + p)
                dy += a * amp * math.sin(TAU * k * turns * T + q)
            z = 0.0
            r *= 1 + 0.07 * math.sin(TAU * turns * T * 2 + x + y * 0 + c)
            out.append((x / s.m + dx, y / s.m + dy, z, r / s.m, c))
        return out

    def _lamp(s, T, rate, amp):
        """Wax as it moves in a lamp. A lump swells out of the pool, hangs on by a neck that gets thin and breaks, rounds itself
        off, climbs, and melts into the wax above; then the way back. Lumps keep to themselves: nothing reaches for anything."""
        h, m, live = s.h, s.m, anim.t() is not None
        out = []
        S = s.S
        ripple = anim.per_loop(8 / rate) if live else 1
        for x, e, q, p, c in s.pool:
            r = 0.17 * m * q
            y = S[e] + (r if e else -r) + 0.010 * m * amp * math.sin(TAU * ripple * T + p) + 0.012 * m * math.sin(x / m * 5 + p * 0.3)
            out.append((x, y, r, c))
        for x0, r, a, n, p0, c, p1, drop in s.lanes:
            way = S[1] - S[0] + 6 * r                                         # from deep inside one pool to deep inside the other
            n, step = anim.relay(23 * way / (0.8 * h) / rate, n, n - 1) if live else (n, 0)                       # every lump moves on to the place of the next
            for i in range(n):
                q = (i / n + p0 + step * T / n) % 1.0
                up = q < 0.45                                                 # sinking takes longer than rising
                f = _float(q / 0.45 if up else (q - 0.45) / 0.55, 0.3, 0.3)
                # it turns round so deep that nothing of it shows: up on one side of its lane, down on the other, never across
                lo, hi = S[1] + 3 * r, S[0] - 3 * r
                y = lo + (hi - lo) * f if up else hi + (lo - hi) * f
                x = x0 + (a if up else -a) * 0.92 + 0.012 * m * math.sin(TAU * f + p1)
                from_, to_, s_ = (S[1], S[0], 1) if up else (S[0], S[1], -1)  # the pool it leaves, the one it goes to, and which way the first one lies
                d, d2 = (from_ - y) * s_, (y - to_) * s_
                broke = 2.7 * r
                swing = math.exp(-1.3 * (d - broke) / r) * math.cos(3.0 * (d - broke) / r) if d > broke else _soft01(d / broke)
                e_ = r * (0.12 + 0.24 * swing)                                # a little longer than wide; after the break it swings itself round
                out.append((x, y - s_ * e_ * 0.35, r * (1 - 0.05 * swing), c))
                out.append((x, y + s_ * e_ * 0.65, r * (0.93 - 0.07 * swing), c))
                # the wax of the pool rises round a lump that goes in or comes out, and settles again
                for z, S_, t_ in ((_soft01((d + 1.5 * r) / (1.6 * r)) * (1 - _soft01((d - 0.3 * r) / (1.9 * r))), from_, s_), (_soft01((1.05 * r - d2) / (1.1 * r)) * _soft01((d2 + 2.2 * r) / (2.2 * r)), to_, -s_)):
                    if z > 0.01:
                        for g in (-1, 1):
                            out.append((x + g * 0.82 * r, S_ + t_ * r * (0.62 - 0.30 * z), 0.55 * r * z, c))
                if -0.5 * r < d < broke + 1.5 * r:                            # the neck: two horns, tip to tip until it breaks, then each goes back
                    grow = _soft01((d + 0.5 * r) / (1.3 * r))
                    mid = 0.46 * r * max(0.0, 1 - max(0.0, d - 0.5 * r) / (2.2 * r)) ** 1.25
                    t = max(0.0, (d - broke) / (1.5 * r))
                    L_ = max(0.0, d / 2 if t == 0 else broke / 2 * (1 - _soft01(t)))
                    for k in range(12):                                       # two cones, tip to tip: they part at one point, not all along
                        u = k / 11
                        z = mid + (0.72 * r - mid) * (1 - u) ** 1.35
                        z *= grow * (1 - t) ** 0.8
                        if z > 0.002 * m:
                            out.append((x, y + s_ * L_ * u, min(z, r * 0.9), c))
                            out.append((x, from_ - s_ * L_ * u + s_ * r * 0.25 * (1 - u), z, c))
                if drop and broke - 1.1 * r < d < broke + 3.4 * r:            # a bead that forms in the neck, is left between them, and catches up with its lump
                    k = max(0.0, d - broke) / (3.4 * r)
                    mid_ = from_ - s_ * (d / 2 if d < broke else broke / 2)
                    out.append((x, mid_ + (y + s_ * 0.8 * r - mid_) * k ** 1.6, r * 0.17 * _soft01((d - broke + 1.1 * r) / (1.1 * r)) * (1 - 0.2 * k), c))
        return [(x / m, y / m, 0.0, r / m, c) for x, y, r, c in out]

    def look(s, T, light, join=None, blend=0.05, shift=(0.0, 0.0)):
        """-> covered (h x w), way it faces (3 x h x w), depth in creases, and for each pixel the two nearest colours and how much of the second."""
        B = s.at(T)
        w, h, m = s.w, s.h, s.m
        join = join or (0.016 if s.lay == "lava" else 0.05)                   # wax joins where it touches, not before
        x = ((np.arange(w) + 0.5) / m).astype(np.float32) - np.float32(shift[0])
        y = ((np.arange(h) + 0.5) / m).astype(np.float32) - np.float32(shift[1])
        X, Y = np.meshgrid(x, y)
        turns = anim.per_loop(6) if anim.t() is not None else 1
        k = np.float32(join)
        # the skin: slow waves that run over it
        W_ = np.zeros_like(X)
        gx, gy = np.zeros_like(X), np.zeros_like(X)
        for a, b, n, p, q in s.skin:
            q = q * (0.45 if s.lay == "lava" else 1)
            f = (TAU * (a * X + b * Y) * 0.75 + p + TAU * n * turns * T).astype(np.float32)
            c = np.cos(f)
            W_ += q * np.sin(f)
            gx += q * c * TAU * a * 0.75
            gy += q * c * TAU * b * 0.75
        R2 = [((X - np.float32(bx)) ** 2 + (Y - np.float32(by)) ** 2) for bx, by, _z, _r, _c in B]
        # how far the page itself is from the mass: only where it reaches is there anything to look for
        e = np.zeros_like(X)
        for (bx, by, _z, r, _c), d2 in zip(B, R2):
            e += np.exp(-(np.sqrt(d2) - np.float32(r)) / k)
        d0 = -k * np.log(e + 1e-30) + W_
        hit = d0 < 0
        I = np.flatnonzero(hit)
        if not I.size:
            z0 = np.zeros((h, w))
            return hit, np.stack([z0, z0, z0 - 1]), z0 + 1, None
        D2 = np.stack([q.ravel()[I] for q in R2])                             # balls x pixels
        r = np.array([b[3] for b in B], np.float32)[:, None]
        ww = W_.ravel()[I]
        z = np.sqrt(np.maximum(((r + 0.06) ** 2 - D2).max(0), 1e-5))          # in front of everything, then down to the skin
        z = np.maximum(z, 0.02)
        for it in range(9):
            q = np.sqrt(D2 + z * z) + 1e-6
            E = np.exp(-(q - r) / k)
            S = E.sum(0) + 1e-30
            d = -k * np.log(S) + ww
            slope = ((E / q).sum(0) / S) * z                                  # how fast the distance grows with height
            z = np.clip(z - d / np.maximum(slope, 0.12), 0.0, 1.5)
        q = np.sqrt(D2 + z * z) + 1e-6
        E = np.exp(-(q - r) / k)
        S = E.sum(0) + 1e-30
        P = E / S
        bx = np.array([b[0] for b in B], np.float32)[:, None]
        by = np.array([b[1] for b in B], np.float32)[:, None]
        px, py = X.ravel()[I], Y.ravel()[I]
        N = np.stack([(P * (px - bx) / q).sum(0) + gx.ravel()[I], (P * (py - by) / q).sum(0) + gy.ravel()[I], -(P / q).sum(0) * z])
        N /= np.sqrt((N ** 2).sum(0)) + 1e-9
        # creases: how much of the mass stands round a point a little above the skin
        o = 0.05
        ax, ay, az = px + N[0] * o, py + N[1] * o, z - N[2] * o
        q = np.sqrt((ax - bx) ** 2 + (ay - by) ** 2 + az * az)
        near = np.clip((-k * np.log(np.exp(-(q - r) / k).sum(0) + 1e-30) + ww) / o, 0, 1)
        lx, ly, lz = light                                                    # and its own shadow
        lit = np.ones(I.size, np.float32)
        for t in (0.06, 0.12, 0.2, 0.3):
            q = np.sqrt((px + lx * t - bx) ** 2 + (py + ly * t - by) ** 2 + (z - lz * t) ** 2)
            d = -k * np.log(np.exp(-(q - r) / k).sum(0) + 1e-30)
            lit = np.minimum(lit, np.clip(8 * d / t + 0.4, 0, 1))
        full = lambda a, base: (lambda o_: (o_.__setitem__(I, a), o_.reshape(h, w))[1])(np.full(h * w, base, np.float32))
        F = np.stack([full(N[i], (0, 0, -1)[i]) for i in range(3)])
        cs = np.array([b[4] for b in B])
        K = int(cs.max()) + 1
        two = None
        if K > 1:
            q = np.sqrt(D2 + z * z) - r
            G = np.exp(-(q - q.min(0)) / np.float32(blend))
            C = np.stack([G[cs == c].sum(0) if (cs == c).any() else np.zeros(I.size, np.float32) for c in range(K)])
            o1 = C.argmax(0)
            c1 = np.take_along_axis(C, o1[None], 0)[0]
            np.put_along_axis(C, o1[None], -1, 0)
            o2 = C.argmax(0)
            c2 = np.maximum(0, np.take_along_axis(C, o2[None], 0)[0])
            two = full(o1, 0).astype(int), full(o2, 0).astype(int), full(c2 / (c1 + c2 + 1e-9), 0)
        return hit, F, (full(near, 1), full(lit, 1)), two


def _shade(N, L, near, lit):
    """Light 0..1 and shine 0..1."""
    lx, ly, lz = L
    dif = N[0] * lx + N[1] * ly + N[2] * lz
    hz = lz - 1.0
    n = math.sqrt(lx * lx + ly * ly + hz * hz)
    sh = np.clip((N[0] * lx + N[1] * ly + N[2] * hz) / n, 0, 1)
    edge = np.clip(1 + N[2], 0, 1)
    v = 0.05 + 0.28 * near * (0.6 - 0.4 * N[1]) + 0.55 * np.clip(dif * 0.88 + 0.12, 0, 1) * (0.35 + 0.65 * lit) + 0.12 * edge ** 3 * np.clip(-N[0] * lx - N[1] * ly, 0, 1)
    return np.clip(v, 0, 0.93), np.clip((sh - 0.94) / 0.045, 0, 1) * np.clip(near * 2.2 - 1.1, 0, 1)                        # nothing glints in a crease


def _metal(N, k=0.0):
    """How a studio shows in metal: a pale sky, a bright line, dark ground that lightens again. k: how far the room has turned."""
    e = N[1] + 0.15 * np.sin(N[0] * 3.1 + 0.7 + k) + 0.06 * np.sin(N[0] * 6.5 - k)
    sky = 0.93 - 0.52 * np.clip(-e / 0.62, 0, 1) ** 0.8 + 0.42 * np.clip((-e - 0.62) / 0.4, 0, 1)
    land = 0.03 + 0.62 * np.clip(e / 0.75, 0, 1) ** 1.25
    val = np.where(e < 0, sky, land)
    return np.where((e > -0.05) & (e <= 0.0), 1.0, val), e


def _page(g, rng, top, bot):
    """A page that runs from one colour to another in dithered steps."""
    yy = np.mgrid[0:g.rows, 0:g.cols][0] / g.rows
    k = 0.05 * anim.wave(anim.per_loop(8))
    g.bg, g.ramps[0] = top, [mix(top, "#0A0420", 0.6), mix(top, "#0A0420", 0.3), top, mix(top, bot, 0.5), bot]
    g.V = np.clip(0.5 + 0.5 * np.maximum(yy + k, 0) ** 1.2, 0.5, 1)


def _cast(g, hit, L, far, soft, k, V=None):
    _shadow(g, hit, L, g.ramps[0], g.V.copy() if V is None else V, far, soft, k * 0.8)


def _lay(rng):
    return rng.choice(["one", "one", "few", "few", "lava", "lava", "lava"])


SAY = {"one": "One Giant Melting Blob", "few": "Blobs That Merge And Split", "lava": "Lava Lamp Flow"}


def blob_lava(rng, W, H, pal=None):
    ch = rng.choice
    lay = _lay(rng)
    want = params.get().background
    look = ch(["many", "many", "lava", "lava", "sheen"])
    g = Grid(W, H, "#FFFFFF", ch([200, 230]), 95000)
    L = _sun(rng)
    if look == "many":
        P = [q for q in SOFT if (luminance(q[1]) < 0.1 if want == "dark" else luminance(q[1]) > 0.3 if want in ("white", "light") else True)] or SOFT
        nm, bg, C = ch(P)
        hue = lambda c: __import__("colorsys").rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))[0]
        c0 = ch(C)                                                            # neighbours on the colour wheel: opposites would mix to mud
        C = sorted(C, key=lambda c: abs((hue(c) - hue(c0) + 0.5) % 1 - 0.5))[:ch([2, 3, 3])]
        ramps = [_ramp(c) for c in C]
        bg = "#FFFFFF" if want == "white" else bg
        _page(g, rng, bg, mix(bg, C[0], 0.35))
    elif look == "lava":
        nm, bg, bot, C = ch([q for q in LAVA if want != "dark" or luminance(q[1]) < 0.1])
        ramps = [C]
        _page(g, rng, bg, bot)
    else:
        nm, bg, C = ch(SHEEN)
        ramps = [C]
        _page(g, rng, bg, mix(bg, C[len(C) // 2], 0.3))
    M = Mass(rng, g.cols, g.rows, g.m, lay, 1.0, len(ramps))
    T = anim.t() or 0.0
    hit, N, (near, lit), two = M.look(T, L)
    lum, gl = _shade(N, L, near, lit)
    yy = np.mgrid[0:g.rows, 0:g.cols][0] / g.rows
    if look == "lava":
        val = 0.06 + 0.3 * yy + 0.62 * lum
    elif look == "sheen":
        lean = 0.5 + 0.5 * np.clip(-0.75 * N[1] - 0.6 * N[0] + 0.35 * np.sin(5 * yy + TAU * T * anim.per_loop(6)), -1, 1)
        val = 0.1 + 0.62 * lean * (0.35 + 0.65 * np.clip(lum * 1.5, 0, 1)) + 0.26 * lum
    else:
        val = lum * 0.92
    val = np.clip(np.clip(val, 0, 0.88) + gl * (1 - np.clip(val, 0, 0.88)), 0, 1)
    page = g.V.copy()
    if look == "lava":                                                        # more wax far behind, small and dim, on its own slow way
        half = mix(bg, bot, 0.5)
        far, val2 = _behind(rng, g.cols, g.rows, g.m, L)
        g.put(far, 0, 0, [mix(half, c, t) for c, t in ((C[0], 0.55), (C[1], 0.4), (C[2], 0.42), (C[3], 0.4), (C[3], 0.6))], val2)
    _cast(g, hit, L, 0.05, 0.016, 0.5, page)
    if two is None:
        g.put(hit, 0, 0, ramps[0], val)
    else:                                                                     # where two colours meet they run into each other, in the same dither
        a, b, f = two
        th = np.roll(np.tile(BAYER, (g.rows // 8 + 2, g.cols // 8 + 2)), (3, 5), (0, 1))[:g.rows, :g.cols]
        c = np.where(th < f, b, a)
        for i, r in enumerate(ramps):
            g.put(hit & (c == i), 0, 0, r, val)
    doc = Doc(W, H, g.bg)
    g.finish(doc)
    title = f"Liquid 3D {SAY[lay]} In {nm} Colors, Dithered Pixel Shading, Melting Metaballs, Retro Y2K Abstract Fluid Background"
    inf = _out("blob_lava", "Dithered Liquid Blobs", title, ["Dithered Liquid 3D Blobs", "Melting Metaball Background", "Retro Lava Blob Art"], "Soft 3D blobs that stretch, join and let go like wax in a lava lamp.",
               ["blob", "liquid", "lava", "metaball", "dither", "3d", "pixel", "melting", "fluid", "gradient", "retro", "y2k", "abstract", "organic", "wax", nm.lower()], (list(C) * 3)[1:4], g.bg)
    inf["own_page"] = True
    return doc, inf


def blob_ink(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    how = ch(["cross", "cross", "cross", "split", "split", "foil"])
    lay = _lay(rng) if how != "cross" else ch(["one", "few", "few", "lava"])
    net = ch(["pixel", "pixel", "dot"])
    paper = "#FFFFFF" if params.get().background == "white" else ch(["#FFFFFF", "#F6F2E9", "#FBF6EA"])
    m, top = min(W, H), 80000 if net == "pixel" else 125000
    px = max(m / (ch([180, 210]) if net == "pixel" else 310), math.sqrt(W * H / top))
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    M = min(cols, rows)
    L = _sun(rng)
    T = anim.t() or 0.0
    D = np.zeros((4, rows, cols))
    if how == "cross":                                                        # a mass for each ink, each with a will of its own
        for k in range(3):
            hit, N, (near, lit), _ = Mass(rng, cols, rows, M, lay, 0.92).look(T, L)
            lum, gl = _shade(N, L, near, lit)
            dark = np.clip((0.82 - lum) / 0.7, 0, 1)
            D[k] = np.where(hit, np.clip(0.18 + 0.95 * dark ** 0.85, 0, 1) * (1 - gl), 0)
    else:
        B = Mass(rng, cols, rows, M, lay, 1.0)
        a0, slip = v(0, TAU), v(0.012, 0.024)
        for k in range(3):                                                    # the plates swing round the place where they ought to be
            a = a0 + TAU * k / 3 + TAU * T * (1 if anim.t() is not None else 0)
            hit, N, (near, lit), _ = B.look(T, L, shift=(slip * math.cos(a), slip * math.sin(a)))
            lum, gl = _shade(N, L, near, lit)
            if how == "foil":
                val, _e = _metal(N, k * 1.15)
                a_ = 0.62 * N[1] + 0.45 * N[0] + 0.25 * np.sin(2.6 * N[0] + TAU * T * anim.per_loop(8)) + k / 3
                d = (0.62 * np.clip(1.0 - val, 0, 1) + 0.75 * np.clip(1.25 - 3.4 * np.abs((a_ % 1.0) - 0.5), 0, 1) * (0.35 + 0.65 * (val < 0.97))) * (1 - gl)
            else:
                # a rainbow over the way it leans, one ink after another, and all three only where it is dark
                a_ = 0.42 * N[1] + 0.42 * N[0] + 0.12 + k / 3
                dark = np.clip((0.80 - lum) / 0.7, 0, 1)
                d = np.clip(0.92 * np.clip(1.35 - 3.6 * np.abs((a_ % 1.0) - 0.5), 0, 1) * (0.35 + 0.9 * dark) + 0.75 * np.clip(dark - 0.45, 0, 1), 0, 1) * (1 - gl)
            D[k] = np.where(hit, d, 0)
    idx = np.zeros((rows, cols), int)
    cell = max(5.0, M / ch([48, 58]))
    for k in range(3):
        idx += (D[k] > _screen(rows, cols, net, k, cell)).astype(int) << k
    pal_ = [paper] + [_blend(paper, INKS, k, "multiply") for k in range(1, 16)]
    doc = Doc(W, H, paper)
    _pixels(doc, "Inks", idx, px, pal_, W, H)
    say = {"cross": "Overlapping Transparent Liquid Blobs", "split": "Misregistered Melting Blobs", "foil": "Liquid Metal Blobs"}[how]
    grain = "Pixel Dither" if net == "pixel" else "Halftone Dots"
    title = f"CMYK 3D {say} In {grain}, Cyan Magenta Yellow Overprint, Lava Lamp Metaballs, Retro Print Abstract Fluid Background"
    inf = _out("blob_ink", "CMYK Liquid Blobs", title, ["CMYK Liquid 3D Blobs", "Overprint Metaball Art", "Halftone Lava Blobs"], "Liquid 3D blobs in cyan, magenta and yellow ink that mix where they cross.",
               ["cmyk", "blob", "liquid", "metaball", "lava", "3d", "overprint", "halftone", "dither", "cyan", "magenta", "yellow", "print", "retro", "abstract", "fluid", "riso", "y2k"], INKS[:3], paper)
    inf["own_page"] = True
    return doc, inf


METAL = [("Chrome", ["#0E1230", "#2B3A78", "#7D93C8", "#D3E0F2", "#FFFFFF"]), ("Chrome", ["#101014", "#44464F", "#9A9DA8", "#DADCE2", "#FFFFFF"]), ("Gold", ["#2E1206", "#8A4A10", "#DC9A22", "#FFDE7A", "#FFFBE4"]),
         ("Pink Chrome", ["#2A0A3A", "#8A1F7A", "#F05AA8", "#FFC0DA", "#FFFFFF"]), ("Acid Chrome", ["#08240E", "#1F6A1E", "#7AD82A", "#DCFF7A", "#FFFFFF"]), ("Copper", ["#240A08", "#7A2A18", "#D8683A", "#FFB98A", "#FFF4EA"]), ("Purple Chrome", ["#140830", "#43209A", "#8E66F0", "#D3C2FF", "#FFFFFF"])]
SLICK = [("Holographic", ["#1A1050", "#4A35E0", "#C050F0", "#FF7AB0", "#FFC27A", "#FFF49A", "#8AF0D0", "#7AC8FF", "#FFFFFF"]), ("Oil Slick", ["#0A0618", "#2A1478", "#A02AA8", "#F0506A", "#FFA83A", "#D8F05A", "#3AD8B0", "#3A8AF0", "#F4FFFB"])]
PAGES = [("#120A2E", "#5A1FB0"), ("#0A0A12", "#2A2A48"), ("#FF5A2E", "#FFC03A"), ("#2A4BFF", "#8AD0FF"), ("#FF8AC4", "#FFE0A8"), ("#C8F03C", "#3AD0A0"), ("#F2ECE0", "#FFB8A0"), ("#061E2A", "#0F7A8A"), ("#3A0A1E", "#E8304A"), ("#B8A4FF", "#FFD0F0")]


def blob_metal(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    lay = _lay(rng)
    slick = rng.random() < 0.36
    nm, C = ch(SLICK if slick else METAL)
    want = params.get().background
    far = lambda a, b: sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))
    P = [q for q in PAGES if (luminance(q[0]) < 0.06 if want == "dark" else luminance(q[0]) > 0.4 if want in ("white", "light") else True) and far(q[0], C[2]) > 190] or PAGES[:2]
    top, bot = ch(P)
    g = Grid(W, H, top, 250, 115000)
    _page(g, rng, "#FFFFFF" if want == "white" else top, bot)
    L = _sun(rng)
    T = anim.t() or 0.0
    hit, N, (near, lit), _ = Mass(rng, g.cols, g.rows, g.m, lay, 1.0).look(T, L)
    lum, gl = _shade(N, L, near, lit)
    k = 0.6 * anim.wave(anim.per_loop(9))
    val, e = _metal(N, k)
    _cast(g, hit, L, 0.05, 0.02, 0.6)
    if slick:                                                                 # the rainbow runs over it as over oil
        q = (0.62 * N[1] + 0.38 * N[0] + 0.16 * np.sin(2.4 * N[0] - 1.6 * N[1]) + v(0, 1) + T * anim.per_loop(5)) % 1.0
        q = 1 - np.abs(1 - 2 * q)
        val = np.clip(0.1 + 0.78 * q, 0, 0.9) * np.clip(0.35 + 0.75 * near, 0, 1)
        del e
        g.put(hit, 0, 0, C, np.clip(val + gl * (1 - val), 0, 1))
    else:
        val = val * np.clip(0.45 + 0.6 * near, 0, 1)
        gl = np.clip(gl * 1.5 - 0.2, 0, 1)
        g.put(hit, 0, 0, C, np.clip(val + gl, 0, 1))
        low = hit & (e > 0.62) & (gl < 0.3)                                   # the page shines back from underneath
        g.put(low, 0, 0, [C[1], C[2], mix(C[2], bot, 0.5), mix(bot, "#FFFFFF", 0.25)], np.clip(0.3 + 1.6 * (e - 0.62), 0, 1))
    doc = Doc(W, H, g.bg)
    g.finish(doc)
    title = f"Liquid {nm} 3D {SAY[lay]}, Molten Metal Metaballs With Reflections, Dithered Pixel Shading, Retro Y2K Abstract Background"
    inf = _out("blob_metal", f"Liquid {nm} Blobs", title, [f"Liquid {nm} Blobs", "Molten Metal Metaballs", "Dithered Y2K Chrome"], "Molten metal blobs that stretch, join and let go.",
               ["liquid metal", "chrome" if not slick else "iridescent", "blob", "metaball", "molten", "3d", "dither", "pixel", "reflection", "shiny", "y2k", "retro", "abstract", "fluid", "lava", nm.lower()], C[1:4], g.bg)
    inf["own_page"] = True
    return doc, inf


def _from(rng, cols, rows, side, L, T, size=1.0, edge=1.6):
    """Liquid that hangs on one side of the page (0 top, 1 right, 2 below, 3 left) and lets go of lumps that drift across."""
    w, h = (cols, rows) if side % 2 == 0 else (rows, cols)
    M = Mass(rng, w, h, min(w, h), "lava", size, 1, (1, 0), edge)
    lx, ly, lz = L
    for _ in range(side):                                                     # the light as it stands on a page turned back
        lx, ly = ly, -lx
    hit, N, (near, lit), _two = M.look(T, (lx, ly, lz))
    x, y = N[0], N[1]
    for _ in range(side):                                                     # and the page turned to its place, a quarter at a time
        hit, near, lit, z = (np.rot90(a, -1) for a in (hit, near, lit, N[2]))
        x, y = -np.rot90(y, -1), np.rot90(x, -1)
        N = np.stack([x, y, z])
    return hit, N, near, lit


def _sheets(rng, cols, rows, n, L, T):
    """n sheets of liquid, from the back to the front, each with a will of its own. -> how they lie, and the sheets."""
    M = min(cols, rows)
    how = rng.choice(["sides", "sides", "depth", "depth", "drift"])
    out = []
    if how == "sides":                                                        # each comes from another side
        S = [0, 2, 1, 3] if cols > rows * 1.1 or rng.random() < 0.5 else [0, 2, 3, 1]
        for i in range(n):
            out.append(_from(rng, cols, rows, S[i % 4], L, T, (1.25, 1.1, 0.95, 0.72)[i % 4], (2.0, 1.8, 1.7, 1.3)[i % 4]))
        return how, out
    for i in range(n):                                                        # large and slow at the back, small in front; or all alike
        z = (1.45, 1.1, 0.8, 0.52)[i % 4] if how == "depth" else (1.0, 0.95, 0.88, 0.6)[i % 4]
        few = (0.62, 0.62, 0.62, 0.6)[i % 4] if how == "depth" else (0.75, 0.68, 0.6, 0.5)[i % 4]                     # room to see the sheets below
        hit, N, (near, lit), _t = Mass(rng, cols, rows, M, "few", z, dens=few).look(T, L)
        out.append((hit, N, near, lit))
    return how, out


HOW = {"sides": "Pouring In From Every Side", "depth": "Large And Small One Over Another", "drift": "Drifting Through One Another"}


def ink_layers(rng, W, H, pal=None):
    ch = rng.choice
    net = ch(["pixel", "pixel", "dot"])
    paper = "#FFFFFF" if params.get().background == "white" else ch(["#FFFFFF", "#F6F2E9", "#FBF6EA"])
    m, top = min(W, H), 80000 if net == "pixel" else 125000
    px = max(m / (ch([180, 210]) if net == "pixel" else 310), math.sqrt(W * H / top))
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    M = min(cols, rows)
    L = _sun(rng)
    T = anim.t() or 0.0
    order = ch([[0, 1, 2], [1, 0, 2], [2, 1, 0], [0, 2, 1], [2, 0, 1], [1, 2, 0]]) + [3]                             # black always comes last, and small
    solid = rng.random() < 0.4
    how, sheets = _sheets(rng, cols, rows, 4, L, T)
    idx = np.zeros((rows, cols), int)
    cell = max(5.0, M / ch([48, 58]))
    for k, (hit, N, near, lit) in zip(order, sheets):
        lum, gl = _shade(N, L, near, lit)
        dark = np.clip((0.82 - lum) / 0.7, 0, 1)
        D = np.clip((0.30 if solid else 0.14) + (0.85 if k < 3 else 0.80) * dark ** 0.85, 0, 1) * (1 - gl)
        idx += (np.where(hit, D, 0) > _screen(rows, cols, net, k, cell)).astype(int) << k
    pal_ = [paper] + [_blend(paper, INKS, k, "multiply") for k in range(1, 16)]
    doc = Doc(W, H, paper)
    _pixels(doc, "Inks", idx, px, pal_, W, H)
    grain = "Pixel Dither" if net == "pixel" else "Halftone Dots"
    title = f"CMYK Layers Of Liquid 3D Blobs {HOW[how]}, One Layer For Every Ink, {grain} Overprint, Cyan Magenta Yellow Black Fluid Abstract Background"
    inf = _out("ink_layers", "CMYK Liquid Layers", title, ["CMYK Liquid Layers", "Overprinted Fluid Blobs", "Four Color Lava Art"], "Four layers of liquid blobs, one for each printing ink, that move through one another and mix.",
               ["cmyk", "layers", "liquid", "blob", "metaball", "lava", "3d", "overprint", "halftone", "dither", "cyan", "magenta", "yellow", "black", "print", "retro", "abstract", "fluid", "riso"], INKS[:3], paper)
    inf["own_page"] = True
    return doc, inf


def metal_layers(rng, W, H, pal=None):
    ch = rng.choice
    want = params.get().background
    P = [q for q in PAGES if (luminance(q[0]) < 0.06 if want == "dark" else luminance(q[0]) > 0.4 if want in ("white", "light") else True)] or PAGES[:2]
    top, bot = ch(P)
    g = Grid(W, H, top, 240, 110000)
    _page(g, rng, "#FFFFFF" if want == "white" else top, bot)
    L = _sun(rng)
    T = anim.t() or 0.0
    names = ["Chrome", "Gold", "Pink Chrome", "Acid Chrome", "Copper", "Purple Chrome"]
    rng.shuffle(names)
    if {"Gold", "Copper"} <= set(names[:4]) and rng.random() < 0.7:           # two that look alike never lie together
        names = [q for q in names if q != "Copper"]
    sets = [ch([c for nm, c in METAL if nm == q]) for q in names]
    slick = rng.random() < 0.4
    n = ch([3, 4, 4])
    if slick:
        i = rng.randrange(n)
        sets[i], names[i] = ch(SLICK)[1], "Oil Slick"
    how, sheets = _sheets(rng, g.cols, g.rows, n, L, T)
    from .geoart66 import _shadow_all
    for i, (hit, N, near, lit) in enumerate(sheets):
        _lum, gl = _shade(N, L, near, lit)
        C = sets[i]
        _shadow_all(g, hit, L, g.m, 0.52)
        k = 0.6 * anim.wave(anim.per_loop(9), i * 0.27)
        if names[i] == "Oil Slick":
            q = (0.62 * N[1] + 0.38 * N[0] + 0.16 * np.sin(2.4 * N[0] - 1.6 * N[1]) + T * anim.per_loop(6)) % 1.0
            val = np.clip(0.1 + 0.78 * (1 - np.abs(1 - 2 * q)), 0, 0.9) * np.clip(0.35 + 0.75 * near, 0, 1)
            g.put(hit, 0, 0, C, np.clip(val + gl * (1 - val), 0, 1))
        else:
            val, _e = _metal(N, k)
            g.put(hit, 0, 0, C, np.clip(val * np.clip(0.45 + 0.6 * near, 0, 1) + np.clip(gl * 1.5 - 0.2, 0, 1), 0, 1))
    doc = Doc(W, H, g.bg)
    g.finish(doc)
    title = f"Layers Of Liquid Metal Blobs {HOW[how]}, {names[0]}, {names[1]} And {names[2]}, Molten 3D Metaballs, Dithered Pixel Shading, Y2K Abstract Background"
    inf = _out("metal_layers", "Layers Of Liquid Metal", title, ["Layers Of Liquid Metal", "Molten Chrome And Gold", "Y2K Metal Blobs"], "Several liquid metals one over another, each with a will of its own.",
               ["liquid metal", "layers", "chrome", "gold", "molten", "blob", "metaball", "3d", "dither", "pixel", "reflection", "shiny", "y2k", "retro", "abstract", "fluid", "lava"] + [q.lower() for q in names[:n]], [c[2] for c in sets[:3]], g.bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"blob_lava": "Liquid blobs (dithered lava)", "blob_ink": "Liquid blobs in CMYK ink", "blob_metal": "Liquid metal blobs (chrome, gold, oil slick)", "ink_layers": "CMYK layers of liquid (one for each ink)", "metal_layers": "Layers of liquid metals"}
GENERATORS = {"blob_lava": blob_lava, "blob_ink": blob_ink, "blob_metal": blob_metal, "ink_layers": ink_layers, "metal_layers": metal_layers}
