"""The hung computer meets the dithered 3D things (own designs):
  os_popout - an alien, a clown, a fruit, an animal comes out of its window
  os_goo    - soft 3D blobs are smeared about between the windows
  os_melt   - windows full of wax that runs over the frame and drips"""
import math

import numpy as np

from . import anim
from .core import Shape, luminance, mix
from .retro_os2 import B8, SAY, blit, pointer
from .retro_os3 import _desk, _finish, dress, put
from .retro_os4 import ALL, BEHIND, RUNS
from .winmove import Moves

TAU = math.tau
LIGHT = (-0.5, -0.6, -0.62)


def _flow(cols, f):
    """A colour of the run at f, there and back again; in a video the colours stream along."""
    f = (f + (anim.t() or 0.0)) % 1.0
    f = 1 - abs(1 - 2 * f)
    f = min(0.9999, f) * (len(cols) - 1)
    i = int(f)
    return mix(cols[i], cols[i + 1], f - i)


def _tint(o, c):
    o.face, o.hi, o.lo = c, mix(c, "#FFFFFF", 0.6), mix(c, "#1A0A3A", 0.42)
    o.bar = (mix(c, "#12062E", 0.5), mix(c, "#12062E", 0.18))


def _line(rng, way, n):
    """A line over the page, 0..1 both ways."""
    v, ch = rng.uniform, rng.choice
    k, amp, p, q = ch([1.5, 2, 2.5]), v(0.1, 0.16), v(0, TAU), v(0, TAU)
    a, b = ch([(1, 2), (2, 3), (3, 2), (1, 3)])
    out = []
    for i in range(n):
        f = i / (n - 1)
        if way == "waves":
            x, y = f, 0.5 + 0.46 * math.sin(f * TAU * k + p)
        elif way == "loops":
            x, y = f * (1 - 2 * amp) + amp + amp * math.cos(f * TAU * round(k + 0.6) + math.pi), 0.5 + 0.46 * math.sin(f * TAU * round(k + 0.6))
        elif way == "ring":
            x, y = 0.5 + 0.49 * math.cos(f * TAU * 0.97 + p), 0.5 + 0.48 * math.sin(f * TAU * 0.97 + p)
        else:
            x, y = 0.5 + 0.49 * math.sin(a * f * TAU * 0.8 + p), 0.5 + 0.48 * math.sin(b * f * TAU * 0.8 + q)
        out.append((x, y))
    return out


def _smear(o, P, w, h, cols, z=0.8):
    m, t = o.m, o.t
    o.m, o.t = m * z, t * z
    keep = (o.face, o.hi, o.lo, o.bar)
    n = len(P)
    S = [((o.W - w) * min(1, max(0, x)), (o.H - h) * min(1, max(0, y)), w, h, 1.0, i / n) for i, (x, y) in enumerate(P)]
    if anim.t() is not None:
        S = [e[2] for e in Moves(o.rng, o.W, o.H).draw([S])]
    m1, t1 = o.m, o.t
    for x, y, a, b, q, f in S:
        _tint(o, _flow(cols, f))
        o.m, o.t = m1 * q, t1 * q
        o.win(x, y, a, b, "")
    o.m, o.t = m, t
    o.face, o.hi, o.lo, o.bar = keep


def _dither(o, M, V, ramp, i0, j0, px, L="Windows"):
    """A shaded thing in squares: M where it is, V how light (0..1). (i0, j0): its corner on the grid of the page."""
    h, w = M.shape
    jj, ii = np.mgrid[0:h, 0:w]
    th = B8[(jj + j0) % 8, (ii + i0) % 8]
    A = np.where(M, np.clip(np.floor(V * (len(ramp) - 1) + th * 0.998), 0, len(ramp) - 1).astype(int), -1)
    blit(o.doc, L, A, i0 * px, j0 * px, px, list(ramp))


def _shade(o, M, i0, j0, px, c="#120A2A"):
    """A shadow as old screens had it: every second square is dark."""
    h, w = M.shape
    jj, ii = np.mgrid[0:h, 0:w]
    blit(o.doc, o.L, np.where(M & ((ii + jj + i0 + j0) % 2 == 0), 0, -1), i0 * px, j0 * px, px, [c])


def _fat(M, r):
    from .geoart62 import _fat as fat
    return fat(np.pad(M, r + 1), r), r + 1


# ---------------------------------------------------------------- out of the window
def os_popout(rng, W, H, pal=None, th=None):
    from . import figures3, figures4, wire
    from .geoart53 import MAKER, NAMES, RAMP, SPIN, _far, _halo, _main, _suit, seen, tone_groups
    from .grain import rects
    from .overprint import _to_path
    o, skin = _desk(rng, W, H, th["skins"] if th else ["classic", "classic", "bubblegum", "mint", "night", "butter", "sky"])
    ch, v, m = rng.choice, rng.uniform, o.m
    A = W / H
    lay = ch(["hero", "hero", "hero", "row", "row"])
    name = ch(th["runs"] if th else list(RUNS))
    cols = ALL[name]
    o.bg = ch(BEHIND[name])
    o.doc.background = o.bg
    o.tint = cols[2]
    put_ = lambda P, c: o.doc.add("Windows", Shape(_to_path(P), fill=c, evenodd=True)) if P else None
    pool = [("cult", figures3.FOLK), ("clown", None), ("fruit", None), ("beast", None), ("snack", None), ("bot", ("boxbot", "rocket", "skull", "astronaut"))]
    if th:
        pool = [(th["group"], (k,)) for k in dict.fromkeys(MAKER[th["group"]][1])]
    rng.shuffle(pool)
    if lay == "hero":
        s = min(H * 0.6, W * 0.8 / 1.35) if A > 0.9 else min(W * 0.66, H * 0.42)
        x = W * ch([0.5, 0.5, 0.34, 0.66]) if A > 1.2 else W / 2
        spots = [(x - s * 0.62, H * 0.5 - s * 0.3, s * 1.24, s * 1.0)]
        P = _line(rng, ch(["waves", "loops", "scribble", "scribble", "ring"]), 110)
        w = m * v(0.26, 0.34)
        _smear(o, P, w, w * v(0.55, 0.75), cols)
    else:
        o.bg = ch([c for c in BEHIND[name] if luminance(c) < 0.8] or ["#2A5FD8"])
        o.doc.background = o.bg
        w = m * v(0.28, 0.36)
        _smear(o, _line(rng, ch(["waves", "loops", "scribble"]), 110), w, w * v(0.55, 0.75), cols)
        n = 3 if A > 1.2 else 2 if A > 0.9 else 1
        rows = 1 if A > 1.2 else 2 if A > 0.7 else 3
        cw, rh = W / n, H / rows
        s = min(cw * 0.76, rh * 0.66)
        spots = [(cw * (i + 0.5) - s * 0.56, rh * (j + 0.5) - s * 0.36, s * 1.12, s * 1.0) for j in range(rows) for i in range(n)]
    T = anim.t()
    made, first = [], None
    skins = rng.sample(["classic", "bubblegum", "mint", "night", "butter", "sky"], 6)
    if th:
        skins = [th["skins"][i % len(th["skins"])] for i in range(6)]
    for q, (x, y, w, h) in enumerate(spots):
        g, kinds = pool[q % len(pool)]
        kind = ch([k for k in (kinds or MAKER[g][1])])
        nets, view = MAKER[g][0](kind, rng)
        if kind in SPIN and g != "clown" and hasattr(nets, "mats"):
            nets.spin = True
        R = _suit(rng) if g == "hand" else dict(RAMP)
        s_ = _suit(rng)
        R.update({k: s_[k] for k in ("skin", "sleeve", "cuff")})
        if lay == "row":
            dress(o, skins[q % 6])
        elif q == 0:
            dress(o, skin)
        X, Y, a, b = o.win(x, y, w, h, ch([f"{NAMES[g][kind].upper().split()[0]}.EXE", "FREE.EXE", "ESCAPE.EXE", "LIVE.CAM", "HELLO.EXE"]))
        t = o.t
        o.bevel(X + t, Y + t, a - 2 * t, b - 2 * t, False)
        ix, iy, iw, ih = X + 4 * t, Y + 4 * t, a - 8 * t, b - 8 * t
        # what lies behind it: light that falls off in squares
        bust = g == "clown" or (g == "cult" and kind in figures3.BUSTS) or (g == "luck" and kind in figures4.BUSTS)
        cell = m / 200
        size = h * 1.34
        cx = X + a / 2
        box = [cx - size / 2, iy + ih - size * (0.985 if bust else 1.0), cx + size / 2, iy + ih + size * (0.015 if bust else 0.0)]
        S = wire.scan(nets, view, box, cell)
        main = _main(S if T is None else seen(nets, view, box, cell), nets, R)
        inks = [r for r in RUNS.values() if min(_far(r[2], c) for c in main) > 0.42] or [RUNS["Ink"]]
        if th:
            inks = [ALL[k] for k in th["runs"] if min(_far(ALL[k][2], c) for c in main) > 0.25] or [RUNS["Candy"], RUNS["Berry"]]
        r = ch(inks)
        px = iw / max(20, round(iw / (m / 130)))
        nw, nh = round(iw / px), int(ih / px)
        jj, ii = np.mgrid[0:nh, 0:nw]
        D = np.hypot((ii + 0.5) / nw - 0.5, ((jj + 0.5) / nh - 0.55) * 0.9)
        go = 0.05 * anim.wave(anim.per_loop(3))
        V = np.clip(1.0 - (D + go) * 1.5, 0, 0.999)
        bay = B8[jj % 8, ii % 8]
        ramp = [r[1], r[2], r[3]]
        o.r(ix, iy, iw, ih, ramp[0])
        blit(o.doc, "Windows", np.clip(np.floor(V * 2 + bay), 0, 2).astype(int), ix, iy + ih - nh * px, px, ramp)
        # the figure: nothing of it hangs below the lower frame
        S = {k: z for k, z in S.items() if (k[1] + 1) * cell <= iy + ih}
        E = [(i, j) for i, j in _halo(S, 2) if (j + 1) * cell <= iy + ih]
        put_(rects(E, cell), "#140D38")
        tone_groups(put_, S, nets, cell, "#140D38", None, 1, R)
        made.append((g, NAMES[g][kind], main))
        first = first or (x + w * 0.9, y + h * 0.88)
    if lay == "hero":                                                         # a word from the system beside it
        w = m * 0.36
        x, y, a, b = spots[0]
        left = x > W - x - a
        px_, py_ = (max(m * 0.02, x - w * 0.72) if left else min(W - w - m * 0.02, x + a - w * 0.28)), min(H - w * 0.46 - m * 0.03, y + b * 0.86)
        dress(o, ch([k for k in ("classic", "sky", "butter", "mint", "bubblegum") if k != skin]))
        first = put(o, "say", px_, py_, w, w * 0.46, rng.getstate(), ch(th["say"] if th else [("ALERT", "It got out.", "warn", ["OK", "OH NO"]), ("ERROR", "It will not go back in.", "stop", ["RETRY"]), ("WARNING", "Do not feed it.", "warn", ["OK", "TOO LATE"]), ("MESSAGE", "Hello from inside.", "info", ["HELLO"])]))
    pointer(o, *first)
    nm = made[0][1]
    alln = " And ".join(dict.fromkeys(q[1] for q in made[:3])) if len(made) > 1 else nm
    title = ch([f"Dithered 3D {alln} Coming Out Of A Retro Computer Window, 90s Pop Up, Y2K Pixel Art Poster", f"{alln} Escaping From Old Computer Windows, Dither Shading, Nostalgic Desktop Interface Collage"])
    return _finish(o, "os_popout", f"{nm} In A Computer Window", title, [f"{nm} Computer Window Pop Out", "Dithered 3D Desktop Art"], f"{nm} comes out of a computer window.", sorted({q[1].lower() for q in made}) + ["3d", "dither", "pop art", "colorful"], skin)


# ---------------------------------------------------------------- blobs between the windows
def _blobs(rng, n, turns):
    """One soft blob seen from all round: [(mask, light)]."""
    from .geoart61 import _balls, _march
    B, k, kind = _balls(rng)
    P = np.array([b[:3] for b in B], float)
    r = np.array([b[3] for b in B], float)
    P -= P.mean(0) * 0.7
    s = 0.93 / (np.sqrt((P ** 2).sum(1)) + r + k * 0.12).max()
    P, r, k = P * s, r * s, k * s
    st, out = rng.getstate(), []
    for i in range(turns):
        a = TAU * i / turns
        Q = P.copy()
        for a_, i_, j_ in ((0.5, 1, 2), (a, 0, 2), (-0.3, 0, 1)):
            c, s_ = math.cos(a_), math.sin(a_)
            Q[:, i_], Q[:, j_] = Q[:, i_] * c - Q[:, j_] * s_, Q[:, i_] * s_ + Q[:, j_] * c
        rng.setstate(st)
        hit, (lum, gl, _l, _N) = _march(rng, Q, r, k, LIGHT, n, n, n / 2.1)
        v = lum * 0.86
        out.append((hit, np.clip(v + gl * (1 - v), 0, 1)))
    return out


def _ramp(c):
    return [mix(mix(c, "#2A0F5C", 0.62), "#000000", 0.12), mix(c, "#4A1470", 0.26), c, mix(c, "#FFFFFF", 0.42), mix(c, "#FFFFFF", 0.9)]


def os_goo(rng, W, H, pal=None):
    o, skin = _desk(rng, W, H, ["classic", "classic", "bubblegum", "mint", "night", "butter", "sky", "one bit"])
    ch, v, m = rng.choice, rng.uniform, o.m
    name, name2 = rng.sample([k for k in RUNS if k not in ("Ink", "Mint", "Acid")] + ["Candy", "Rainbow"], 2)
    cols = RUNS[name][1:]
    o.bg = ch(BEHIND[name])
    o.doc.background = o.bg
    T = anim.t()
    px = m / 190
    lay = ch(["smear", "smear", "smear", "float", "float"])
    turns = 16
    back = ch(["smear", "smear", "windows", "none"]) if lay == "smear" else ch(["smear", "smear", "windows"])
    if back == "smear":
        w = m * v(0.24, 0.32)
        _smear(o, _line(rng, ch(["waves", "loops", "scribble"]), 100), w, w * v(0.55, 0.75), RUNS[name2] if skin != "one bit" else RUNS["Ink"])
    elif back == "windows":
        for _ in range(round(9 * max(W, H) / m)):
            w = m * v(0.3, 0.46)
            put(o, "say", v(-0.1, 1) * (W - w * 0.8), v(-0.05, 1) * (H - w * 0.4), w, w * 0.46, rng.getstate(), ch(SAY))
            rng.random()
    if lay == "smear":                                                        # one blob dragged along, turning as it goes
        from .geoart62 import Grid
        for _ in range(ch([1, 1, 2]) if max(W, H) / m < 1.8 else 2):
            n = round(m * v(0.24, 0.34) / px)
            F = _blobs(rng, n, turns)
            N = 84
            L = _line(rng, ch(["waves", "loops", "scribble", "scribble", "ring"]), N)
            g = Grid(W, H, o.bg, 190, 10 ** 7)
            run = 0 if T is None else int(T * turns * 2)
            for i, (x, y) in enumerate(L):
                M, V = F[(i // 2 + run) % turns]
                x0, y0 = round((g.cols - n) * min(1, max(0, x))), round((g.rows - n) * min(1, max(0, y)))
                g.cast(M, x0, y0, n * 0.02, n * 0.03, max(1, round(n * 0.03)), 0.42)
                g.put(M, x0, y0, _ramp(_flow(cols, i / N)), V)
            g.finish(o.doc, "Windows")
    else:                                                                     # many of them over the windows, with old style shadows
        S = []
        for i in range(500):
            r = m * (0.17 * (1 - i / 700) + 0.02) * v(0.8, 1.1)
            x, y = v(r * 0.6, W - r * 0.6), v(r * 0.6, H - r * 0.6)
            if all(math.hypot(x - a, y - b) > (r + c) * 1.05 for a, b, c in S):
                S.append((x, y, r))
            if len(S) >= round(9 * max(W, H) / m):
                break
        for i, (x, y, r) in enumerate(S):
            n = max(12, round(2 * r / px))
            st = rng.getstate()
            if T is None:
                M, V = _blobs(rng, n, 1)[0]
            else:
                M, V = _one(rng, n, T * (1 if i % 2 else -1))
            rng.setstate(st)
            rng.random()
            hop = round(r * 0.1 * anim.wave(anim.per_loop(3), i * 0.37) / px)
            i0, j0 = round((x - r) / px), round((y - r) / px) + hop
            E, e = _fat(M, 1)
            _shade(o, M, i0 + max(2, n // 9), j0 + max(3, n // 7) - hop, px)
            _dither(o, E, np.zeros(E.shape), ["#120A2A", "#120A2A"], i0 - e, j0 - e, px)
            _dither(o, M, V, _ramp(cols[i % len(cols)] if luminance(cols[i % len(cols)]) < 0.85 else mix(cols[i % len(cols)], cols[0], 0.3)), i0, j0, px)
    dress(o, skin)
    k = ch([1, 2, 2, 3])
    spot, at = None, []
    for i in range(k):                                                        # and some messages on top
        w = m * v(0.36, 0.46)
        x, y = max(((v(0.03, 0.97) * (W - w), v(0.05, 0.95) * (H - w * 0.46)) for _ in range(12)), key=lambda q: min([math.hypot(q[0] - a, (q[1] - b) * 1.5) for a, b in at] or [0]))
        at.append((x, y))
        spot = put(o, "say", x, y, w, w * 0.46, rng.getstate(), ch(SAY))
        rng.random()
    pointer(o, *spot)
    title = ch([f"Dithered 3D Blobs Smeared Between Retro Computer Windows, {name} Colors, Y2K Glitch Collage, Pop Up Messages", f"Soft 3D Blob Trail Over Old Computer Pop Ups In {name} Gradient, Pixel Dither, Abstract 90s Desktop Art"])
    return _finish(o, "os_goo", "Blobs And Computer Windows", title, ["Dithered Blobs And Pop Ups", "3D Blob Desktop Glitch"], "Soft blobs among old computer windows.", ["blob", "3d", "dither", "fluid", "abstract", "gradient", "colorful", name.lower(), "collage"], skin)


def _one(rng, n, t):
    """The same blob as in the still picture, turned."""
    st = rng.getstate()
    k = 24
    F = _turned.get((st[1][:6], n))
    if F is None:
        F = _blobs(rng, n, k)
        if len(_turned) > 60:
            _turned.clear()
        _turned[(st[1][:6], n)] = F
    return F[int((t * 1.0) * k) % k]


_turned = {}


# ---------------------------------------------------------------- windows that melt
def _wax(B, w, h, soft, base=None):
    """Balls (x, y, r) that run into each other: where the wax is, how light."""
    from .geoart61 import _light
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    Z = np.zeros((h, w))
    for x, y, r in B:
        Z += np.exp(np.clip((r * r - (xx - x) ** 2 - (yy - y) ** 2) / soft, -40, 60))
    if base is not None:                                                      # something that is there already (letters)
        Z += np.exp(np.clip(base / soft, -40, 60))
    z2 = np.log(Z + 1e-9) * soft
    Q = np.sqrt(np.clip(z2, 0, None) + 0.3)
    for _ in range(3):
        P = np.pad(Q, 1, mode="edge")
        Q = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] + 2 * Q) / 6
    P = np.pad(Q, 1, mode="edge")
    N = np.stack([-(P[1:-1, 2:] - P[1:-1, :-2]) / 2, -(P[2:, 1:-1] - P[:-2, 1:-1]) / 2, -np.ones((h, w))])
    N /= np.sqrt((N ** 2).sum(0))
    s = math.sqrt(sum(a * a for a in LIGHT))
    lum, gl, _l = _light(N, tuple(a / s for a in LIGHT), xx / 100, yy / 100)
    v = np.clip(0.12 + 0.86 * lum, 0, 0.84)
    return z2 > 0, np.clip(v + gl * (1 - v), 0, 1)


def os_melt(rng, W, H, pal=None, th=None):
    from .geoart62 import LAVA
    o, skin = _desk(rng, W, H, ["classic", "classic", "bubblegum", "mint", "night", "butter", "sky"])
    ch, v, m = rng.choice, rng.uniform, o.m
    A, T = W / H, anim.t()
    n = 1 if A > 0.9 else 1
    lay = ch(["one", "two", "three", "three"]) if A > 1.2 else ch(["one", "two"])
    n = {"one": 1, "two": 2, "three": 3}[lay]
    sets = rng.sample(th["lava"], len(th["lava"])) if th else rng.sample(LAVA, len(LAVA))
    o.bg = ch(["#FFF2DC", "#CFE8FF", "#FFD23A", "#FF9AC4", "#101018", "#1B2A6B", "#B8A2FF", "#8AE0B8", "#FF7A3A"] if not th else th["bgs"])
    o.doc.background = o.bg
    if rng.random() < 0.45:                                                   # some have left a trail as well
        name = ch(th["runs"] if th else list(RUNS))
        w = m * v(0.22, 0.28)
        _smear(o, _line(rng, ch(["waves", "loops"]), 90), w, w * 0.62, ALL[name])
        o.r(0, 0, 0, 0, o.bg)
    px = m / 190
    side = A > 0.9
    spot = None
    skins = rng.sample(["classic", "bubblegum", "mint", "night", "butter", "sky"], 6)
    if th:
        skins = [th["skins"][i % len(th["skins"])] for i in range(6)]
    for q in range(n):
        if side:
            cw = W / n
            w = min(cw * 0.84, m * (1.05 if n == 1 else 0.72))
            h = min(H * (0.54 if n == 1 else 0.46), w * 0.86)
            x, y = cw * (q + 0.5) - w / 2, H * (0.07 + (0.09 if q % 2 else 0))
        else:
            rh = H / n
            w = W * 0.8
            h = min(rh * 0.55, w * 0.7)
            x, y = W * 0.1, rh * q + rh * 0.08
        dress(o, skins[q % 6])
        nm, top, bot, C = sets[q % len(sets)]
        X, Y, a, b = o.win(x, y, w, h, ch(["MELT.EXE", "HOT.EXE", "GOO.BMP", "LAVA.GIF", "TOO WARM", "DRIP.EXE"]))
        t = o.t
        o.bevel(X + t, Y + t, a - 2 * t, b - 2 * t, False)
        ix, iy, iw, ih = X + 4 * t, Y + 4 * t, a - 8 * t, b - 8 * t
        nw, nh = math.ceil(iw / px), math.ceil(ih / px)
        # the picture inside, in squares; its rim is covered by the frame of the field below
        jj, ii = np.mgrid[0:nh, 0:nw]
        Vb = np.clip((jj + 0.5) / nh * 0.96, 0, 0.99)
        o.r(ix, iy, iw, ih, top)
        P = iw / nw
        blit(o.doc, "Windows", np.clip(np.floor(Vb * 3 + B8[jj % 8, ii % 8]), 0, 3).astype(int), ix, iy, (P, ih / nh), [mix(top, "#000000", 0.3), top, mix(top, bot, 0.5), bot])
        # wax: a pool in the lower half and streams over the edge
        low = int(((H if side else H / n * (q + 1)) - iy) / P * 0.97)
        fall = max(6, low - nh)
        gw, gh = nw + 12, nh + fall
        B = []
        k = max(5, round(nw / 15))
        for i in range(-1, k + 1):
            z = 0.5 * math.sin(i * 1.3 + q)
            up = 0.0 if T is None else 0.05 * nh * math.sin(TAU * (T * anim.per_loop(4) + i * 0.29))
            B.append((6 + nw * (i + 0.5) / k, nh * (0.86 + 0.06 * z) + up, nw / k * v(0.85, 1.1)))
        m_ = max(2, round(nw / 24))
        for i in range(m_):                                                   # the streams
            x_ = 6 + nw * (i + v(0.25, 0.75)) / m_
            r = nw / m_ * v(0.13, 0.24)
            L = fall * v(0.25, 0.86)
            if T is not None:
                L *= 0.72 + 0.28 * math.sin(TAU * (T * anim.per_loop(6) + v(0, 1)))
            else:
                v(0, 1)
            e = 0.0
            while e < L:
                f = e / max(1, L)
                B.append((x_ + 0.6 * math.sin(f * 4 + i), nh * 0.93 + e, r * (1.25 - 1.15 * f + 0.62 * f * f)))
                e += max(1.2, r * 0.42)
            B.append((x_ + 0.6 * math.sin(4 + i), nh * 0.93 + L, r * 1.12))
            if T is not None and i % 2 == 0:                                  # a drop lets go
                g = (T * anim.per_loop(4) + i * 0.31) % 1
                yy = nh * 0.93 + L + (g ** 2) * (fall * 1.3)
                B.append((x_, yy, r * 0.62))
            elif T is None and rng.random() < 0.5 and L < fall * 0.62:
                B.append((x_, nh * 0.93 + L + r * 3.4, r * 0.6))
        for i in range(max(2, round(nw * nh / 1500))):                        # lumps that float up inside
            x_, r = 6 + nw * v(0.1, 0.9), min(nw, nh) * v(0.05, 0.11)
            y_ = nh * v(0.14, 0.6)
            if T is not None:
                y_ += nh * 0.1 * math.sin(TAU * (T * anim.per_loop(5) + i * 0.41))
            B.append((x_, y_, r))
        M, V = _wax(B, gw, gh, max(1.6, (nw / 100) ** 2 * 2.4))
        jj, ii = np.mgrid[0:gh, 0:gw]
        M &= (ii >= 6) & (ii < 6 + nw) & (jj >= 0)                            # it leaves only over the lower edge
        bay = B8[jj % 8, ii % 8]
        C5 = [mix(C[0], "#1A0628", 0.35)] + list(C[1:])
        X_ = np.where(M, np.clip(np.floor(V * (len(C5) - 1) + bay * 0.998), 0, len(C5) - 1).astype(int), -1)
        out = M & (jj >= nh)                                                  # a dark line round what hangs outside
        F, e = _fat(out, 1)
        F[:nh + e] = False
        blit(o.doc, "Windows", np.where(F, 0, -1), ix - (6 + e) * P, iy - e * P, P, [mix(C[0], "#0A0214", 0.7)])
        blit(o.doc, "Windows", X_, ix - 6 * P, iy, P, C5)
        spot = spot or (x + w * 0.8, y + h * 0.3)
    dress(o, "classic")
    w = m * 0.34
    x, y = (W - w) * v(0.1, 0.9), H - w * 0.46 - m * 0.05
    spot = put(o, "say", x, y, w, w * 0.46, rng.getstate(), ch(th["say"] if th else [("WARNING", "Too hot to handle.", "warn", ["OK", "FAN"]), ("ALERT", "Your screen is melting.", "warn", ["COOL"]), ("ERROR", "Please wipe the desk.", "stop", ["OK", "LATER"])]))
    pointer(o, *spot)
    title = ch(["Melting Retro Computer Windows With Dripping Lava Wax, Dithered 3D Liquid, 90s Desktop, Y2K Surreal Pop Art", "Old Computer Window Overflowing With Glowing 3D Slime, Drips Over The Frame, Pixel Dither, Funny Glitch Poster"])
    return _finish(o, "os_melt", "Melting Computer Windows", title, ["Melting Computer Windows", "Dripping Desktop Pop Art"], "Wax runs out of old computer windows.", ["melting", "drip", "lava", "slime", "liquid", "3d", "dither", "surreal", "hot"], skin)


STYLES = {"os_popout": "3D figures coming out of computer windows", "os_goo": "Dithered blobs among computer windows", "os_melt": "Melting computer windows"}
GENERATORS = {"os_popout": os_popout, "os_goo": os_goo, "os_melt": os_melt}
