"""More from the hung computer (own designs):
  os_drag   - a clown, an alien, a fruit is dragged over the page and leaves itself behind everywhere
  os_love   - the windows on Valentine's Day
  os_luck   - the windows on St Patrick's Day
  wax_type  - a poster of one word set again and again; one of the lines is wax and runs down over the others"""
import math

import numpy as np

from . import anim, params
from .core import Doc, luminance, mix
from .retro3d import seal
from .retro_os2 import blit
from .winmove import Moves
from .retro_os4 import BEHIND, RUNS
from .retro_os5 import _line, _wax

TAU = math.tau


# ---------------------------------------------------------------- a figure that hangs
def _cells(S, nets, cell, R):
    """The figure in squares: (numbers of colours, the colours, how light each is), and the place of its corner."""
    from . import wire
    from .geoart53 import _halo
    from .grain import level
    dark = "#140D38"
    I = [k[0] for k in S]
    J = [k[1] for k in S]
    i0, j0, i1, j1 = min(I) - 2, min(J) - 2, max(I) + 3, max(J) + 3
    A = np.full((j1 - j0, i1 - i0), -1)
    cols = [dark]
    for i, j in _halo(S, 2):
        if i0 <= i < i1 and j0 <= j < j1:
            A[j - j0, i - i0] = 0

    T = wire.lit(S, (-0.55, 0.65, 0.55))
    num = {dark: 0}
    for k, o in S.items():
        m = nets.mats[o[2]]
        if callable(m):
            m = m(min(1.0, max(0.0, o[3])), o[4] % 1.0 if o[4] != 1.0 else 1.0)
        C = [dark] + list(R[m])
        n = len(C) - 1
        t = min(1.0, max(0.0, T[k] * 1.1 + 0.04)) * n
        q = min(n, math.floor(min(t, n * 0.999) + level(*k)))
        c = C[q]
        if c not in num:
            num[c] = len(cols)
            cols.append(c)
        A[k[1] - j0, k[0] - i0] = num[c]
    return A, cols, i0, j0


def os_drag(rng, W, H, pal=None):
    from . import figures3, wire
    from .geoart53 import MAKER, NAMES, RAMP, SPIN, _suit, seen
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    T = anim.t()
    dice = rng.getstate()
    name = ch(list(RUNS))
    cols = RUNS[name] if rng.random() < 0.5 else RUNS[name][::-1]
    group, kinds = ch([("clown", None)] * 4 + [("cult", figures3.FOLK)] * 4 + [("beast", None), ("fruit", None), ("snack", None), ("eyes", None), ("bot", ("boxbot", "rocket", "skull", "astronaut")), ("hand", None)])
    kind = ch(list(kinds or MAKER[group][1]))
    nets, view = MAKER[group][0](kind, rng)
    turn = kind in SPIN and group != "clown" and hasattr(nets, "mats")
    if turn:
        nets.spin = True
    R, s_ = dict(RAMP), _suit(rng)
    R.update(s_ if group == "hand" else {k: s_[k] for k in ("skin", "sleeve", "cuff")})
    how = ch(["tint", "tint", "tint", "full"])                                # what it leaves behind: one colour after another, or itself
    way = ch(["waves", "loops", "scribble", "scribble", "ring", "deep", "deep"])
    cell = m / ch([170, 190, 210])
    gw, gh = math.ceil(W / cell), math.ceil(H / cell)
    size = m * (v(0.42, 0.52) if way != "deep" else v(0.72, 0.84))
    bg = ch([c for c in BEHIND[name] if c != "#FFFFFF"])
    with anim.still():
        S = wire.scan(nets, view, [0, 0, size, size], cell)
    A, C, i0, j0 = _cells(S, nets, cell, R)
    if T is not None and turn:
        S = seen(nets, view, [0, 0, size, size], cell)
        A, C, _i, _j = _cells(S, nets, cell, R)
    fh, fw = A.shape
    L = np.array([luminance(c) for c in C])
    order = np.argsort(np.argsort(L)) / max(1, len(C) - 1)
    # ---- the colours of the page: the ones of the figure, then five steps for each moment of the smear
    steps = 24
    pal_ = list(C)
    ground = len(pal_)
    pal_.append(bg)

    def step(i):
        """Five shades of the colour at step i."""
        f = i / (steps - 1)
        k = min(0.9999, f) * (len(cols) - 1)
        c = mix(cols[int(k)], cols[int(k) + 1], k - int(k))
        return [mix(c, deep, 0.84), mix(c, deep, 0.45), c, mix(c, "#FFFFFF", 0.4), mix(c, "#FFFFFF", 0.78)]
    deep = mix(min(cols, key=luminance), "#0C0620", 0.45)
    if how == "tint":
        for i in range(steps):
            pal_ += step(i)
    band = np.clip(np.floor(order * 4.99), 0, 4).astype(int)
    G = np.full((gh, gw), ground)
    N = 46 if way != "deep" else 40
    P = _line(rng, way if way != "deep" else "waves", N) if way != "deep" else None
    turn0, spin = v(0, TAU), v(0.8, 1.5) * ch([-1, 1])
    F = []
    for i in range(N):
        f = i / (N - 1)
        if way == "deep":                                                     # it comes from far away, one behind the other
            z = 0.13 + 0.87 * f ** 1.6
            a, r = turn0 + spin * TAU * (1 - f), min(1.0, (1 - f) * 1.9) * (0.75 + 0.25 * f)
            x, y = W / 2 + r * 0.5 * W * math.cos(a) - fw * cell * z / 2, H / 2 + r * 0.47 * H * math.sin(a) - fh * cell * z / 2
        else:
            z = 1.0
            x, y = P[i][0] * (W - fw * cell), P[i][1] * (H - fh * cell)
        F.append((x, y, z))
    run = 0.0 if T is None else T
    E = [(f / 1.0, x, y, z, i == N - 1) for i, (x, y, z) in enumerate(F) for f in (i / (N - 1),)]
    if T is not None:
        E = [(e[1], *e[2][:2], e[2][4], e[3]) for e in Moves(rng, W, H).draw([[(x, y, fw * cell * z, fh * cell * z, z, 0.0) for x, y, z in F]])]
    for f, x, y, z, front in E:
        Q = A
        if z < 0.999:
            hh, ww = max(4, round(fh * z)), max(4, round(fw * z))
            Q = A[np.minimum(fh - 1, ((np.arange(hh) + 0.5) / hh * fh).astype(int))][:, np.minimum(fw - 1, ((np.arange(ww) + 0.5) / ww * fw).astype(int))]
        u, w = round(x / cell), round(y / cell)
        a0, a1, b0, b1 = max(0, w), min(gh, w + Q.shape[0]), max(0, u), min(gw, u + Q.shape[1])
        if a0 >= a1 or b0 >= b1:
            continue
        q = Q[a0 - w:a1 - w, b0 - u:b1 - u]
        on = q >= 0
        if front or how == "full":
            G[a0:a1, b0:b1][on] = q[on]
        else:
            s = int(((f + run) % 1.0) * (steps - 1)) if T is not None else int(f * (steps - 1))
            G[a0:a1, b0:b1][on] = ground + 1 + s * 5 + band[q[on]]
    doc = Doc(W, H, bg)
    doc.layer("Picture")
    blit(doc, "Picture", np.where(G == ground, -1, G), 0, 0, cell, pal_)
    from . import deskback
    deskback.lay(doc, W, H, bg, dice, tint=cols[2])
    seal(doc, W, H)
    from .geoart import _out
    nm = NAMES[group][kind]
    title = ch([f"Dithered 3D {nm} Leaving A Glitch Trail Of Copies, Frozen Computer Effect, {name} Gradient, Y2K Pixel Art Poster", f"{nm} Repeated Again And Again In {name} Colors, Retro Lag Trail, Bitmap Dither Shading, Psychedelic Pop Art"])
    inf = _out("os_drag", f"{nm} trail", title, [f"{nm} Glitch Trail", f"Repeated {nm} Pop Art"], f"{nm} is dragged over the page and leaves copies behind.", [nm.lower(), "trail", "repeated", "echo", "glitch", "dither", "pixel", "3d", "retro", "y2k", "pop art", "lag", "psychedelic"], cols[:3], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- days of the year
LOVE = {"runs": ["Rose", "Kiss", "Valentine"], "skins": ["bubblegum", "bubblegum", "classic", "night"], "group": "love", "words": ["LOVE", "XO", "KISS", "HUG", "XOXO", "BABE", "YES"], "things": ["heart", "heart", "mail"], "ways": ["heart", "heart", "heart", "spiral", "ring"],
        "bgs": ["#FFC4D6", "#FF5A8A", "#D8264A", "#FFF1E4", "#4A0620", "#B8A2FF"],
        "say": [("HEART.EXE", "You are my favorite tab.", "info", ["AWW", "SAME"]), ("ERROR", "Cannot stop thinking of you.", "stop", ["RETRY", "GOOD"]), ("UPDATE", "Love is installing.", "info", ["YES", "PLEASE"]), ("WARNING", "Too many butterflies.", "warn", ["OK"]), ("MESSAGE", "Be my Valentine?", "ask", ["YES", "ALSO YES"]),
                ("SYSTEM", "Heart storage is full.", "warn", ["KEEP ALL"]), ("ALERT", "You are too cute.", "warn", ["I KNOW", "STOP"])],
        "lava": [("Pink", "#FFD6E6", "#FF7AAE", ["#9A0F4A", "#E8327F", "#FF6F9E", "#FFA8C4", "#FFDCE8", "#FFFFFF"]), ("Red", "#3A0618", "#A8123A", ["#6A0A1C", "#C4122E", "#FF3A4A", "#FF8A7A", "#FFD0C0", "#FFFFFF"]), ("Lilac", "#F0DCFF", "#C08AF0", ["#5A1E8A", "#9A4AE0", "#D08AF8", "#F0B8FF", "#FFE4FF", "#FFFFFF"]),
                 ("Candy", "#FFE9D0", "#FF9AC0", ["#9A1470", "#F0408A", "#FF7A9A", "#FFB0A8", "#FFE4C8", "#FFFFFF"])]}
LUCK = {"runs": ["Clover", "Lucky", "Irish"], "skins": ["mint", "mint", "classic", "butter"], "group": "luck", "words": ["LUCK", "GOLD", "LUCKY", "YES", "GO", "WIN"], "things": ["clover", "clover", "coin"], "ways": ["ring", "spiral", "wave", "eight", "stairs"], "bgs": ["#FFF4DC", "#0C2E1E", "#1F7A4A", "#FFC81E", "#8AE0B8", "#FF9A3A"],
        "say": [("LUCKY.EXE", "Luck found. Install now?", "ask", ["YES", "YES"]), ("ERROR", "Pot of gold not found.", "stop", ["LOOK AGAIN"]), ("WARNING", "You are not wearing green.", "warn", ["OOPS", "FIX IT"]), ("MESSAGE", "You have 4 new leaves.", "info", ["LUCKY ME"]), ("SYSTEM", "Rainbow is loading.", "info", ["WAIT"]), ("UPDATE", "Good luck is up to date.", "info", ["GREAT"])],
        "lava": [("Slime", "#E4F8D0", "#8AD86A", ["#0F4A1E", "#1F8A2E", "#4AC83A", "#A8F06A", "#E8FFC0", "#FFFFFF"]), ("Gold", "#0C2E1E", "#1F6A42", ["#8A4A0A", "#D88A12", "#FFC02E", "#FFE07A", "#FFF6D0", "#FFFFFF"]), ("Emerald", "#FFF0C0", "#FFC83A", ["#063A2A", "#0F7A4E", "#1FC07A", "#7AF0B0", "#E0FFE8", "#FFFFFF"])]}


def _day(key, th, day, tags):
    def gen(rng, W, H, pal=None):
        from .retro_os3 import os_popups
        from .retro_os4 import os_things, os_words
        from .retro_os5 import os_melt, os_popout
        f = rng.choice([os_popout, os_popout, os_popout, os_melt, os_melt, os_melt, os_popups, os_words, os_words, os_things])
        doc, inf = f(rng, W, H, None, th)
        a, b, c = inf["title_parts"]
        inf["title_parts"] = (f"{day} {a}", [f"{day} {q}" for q in b], c)
        inf["style"] = key
        inf["tags"] = tags + [t for t in inf["tags"] if t not in tags]
        inf["must"] = [tags[0]] + list(inf.get("must") or [])
        return doc, inf
    return gen


os_love = _day("os_love", LOVE, "Valentine's Day", ["valentines day", "love", "heart", "romantic", "funny valentine"])
os_luck = _day("os_luck", LUCK, "St Patrick's Day", ["st patricks day", "lucky", "irish", "green", "shamrock"])


# ---------------------------------------------------------------- one line of the poster is wax
SAYS = ["MELT", "TOO HOT", "SUMMER", "SLOW", "HEAT", "DRIP", "SOFT", "LAVA", "HOT", "SWEET", "FEVER", "GOLD", "SUGAR", "HONEY", "RELAX", "WAVY", "LAZY", "SUNDAY", "JULY", "MOOD"]


def wax_type(rng, W, H, pal=None):
    from PIL import Image, ImageDraw

    from . import geoart51 as b
    from .geoart62 import LAVA
    from .overprint import SC
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    T, A = anim.t(), W / H
    word = "".join(q for q in (params.get().word or "").upper() if q.isalnum() or q in "!?& ")[:14].strip()
    own = bool(word)
    word = word or ch(SAYS)
    nm, _top, _bot, C = ch(LAVA)
    papers = [("#F1EADB", "#141316"), ("#141316", "#F1EADB"), ("#FFCB1E", "#141316"), ("#2A4FE0", "#FFF6E0"), ("#FF9AC4", "#3A0A2A"), ("#8FDDF2", "#0F2050"), ("#FF6A3A", "#24081A"), ("#B8A2FF", "#1E0F4A"), ("#0E3A2A", "#E8FFD0"), ("#E8323A", "#FFF0DA")]
    rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    far = lambda a, c: math.dist(rgb(a), rgb(c))
    ok = [p for p in papers if min(far(p[0], C[2]), far(p[0], C[3])) > 150 and far(p[1], C[2]) > 110] or papers[:2]
    paper, ink = ch(ok)
    p = b.Page(W, H, paper, ink)
    M = m * 0.05
    rows = ch([3, 4, 4, 5]) if A > 0.9 else ch([4, 5, 6])
    if len(word) <= 4 and A > 0.9:
        rows = ch([2, 3])
    which = ch([0, 0, 1]) if rows > 2 else 0                                  # the line of wax stands high, so it has room to run
    grow = ch(["even", "even", "swell"])
    hs = [1.0] * rows if grow == "even" else [1.0 if i != which else 1.9 for i in range(rows)]
    gap = m * 0.018
    k = (H - 2 * M - gap * (rows - 1)) / sum(hs)
    y, box = M, []
    for h in hs:
        box.append((M, y, W - M, y + h * k))
        y += h * k + gap
    hollow = rng.random() < 0.35
    for i, q in enumerate(box):
        if i == which:
            continue
        P = p.word(word, *q)
        p.hollow(P, m * 0.0032) if hollow and i % 2 else p.put(P)
    # ---- the wax, in squares
    px = m / 210
    gw, gh = math.ceil(W / px), math.ceil(H / px)
    M_ = np.zeros((gh, gw), bool)
    for r in p.word(word, *box[which]):
        t = Image.new("1", (gw, gh), 0)
        ImageDraw.Draw(t).polygon([(x / SC / px, y / SC / px) for x, y in r], fill=1)
        M_ ^= np.asarray(t)
    from .geoart62 import _fat
    x0, y0, x1, y1 = [q / px for q in box[which]]
    M_ = _fat(M_, max(1, round((y1 - y0) * 0.012)))
    # how deep inside the letter: rings eaten away one by one
    D, E = np.zeros((gh, gw)), M_.copy()
    lim = max(4, round((y1 - y0) * 0.09))
    for _ in range(lim):
        D += E
        q = np.pad(E, 1)
        E = E & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]
        if _ % 2:
            E = E & q[:-2, :-2] & q[2:, 2:] & q[:-2, 2:] & q[2:, :-2]
    base = np.where(M_, 2 * lim * D - D * D, -float(lim * 3))
    low = np.where(M_.any(0), gh - 1 - np.argmax(M_[::-1], 0), -1)
    feet = np.where(low > y1 - (y1 - y0) * 0.16)[0]
    B = []
    if len(feet):
        for R in np.split(feet, np.where(np.diff(feet) > 1)[0] + 1):
            L = len(R)
            if L < 6:
                continue
            n = max(1, round(L / (gw * v(0.034, 0.055))))
            for i in range(n):
                x = R[0] + L * (i + 0.5) / n + v(-0.1, 0.1) * L / n
                r = min(L * 0.36, gw * v(0.0085, 0.0135))
                run = (gh - y1) * v(0.12, 0.5) if rng.random() < 0.55 else (gh - y1) * v(0.45, 0.9)
                a, c, g = v(0, 1), rng.random(), v(0, 1)
                if T is not None:
                    run *= 0.76 + 0.24 * math.cos(TAU * T)  if c < 0.5 else 0.8 + 0.2 * math.cos(TAU * T * anim.per_loop(5))
                top = low[int(min(gw - 1, max(0, x)))] - r * 1.6
                e = 0.0
                while e < run:
                    f = e / run
                    B.append((x + 0.5 * math.sin(f * 5 + a * 6), top + e, r * (1.45 - 1.25 * f + 0.65 * f * f if f > 0.05 else 1.6)))
                    e += max(1.0, r * 0.4)
                B.append((x + 0.5 * math.sin(5 + a * 6), top + run, r * 1.12))
                if T is not None and g < 0.4:                                 # drops let go
                    q = (T * anim.per_loop(4) + a) % 1.0
                    B.append((x, top + run + q * q * gh * 0.9, r * 0.66))
                elif T is None and g < 0.4:
                    B.append((x, top + run + r * 3.6, r * 0.62))
    N, V = _wax(B, gw, gh, max(1.4, (m / px / 100) ** 2 * 1.2), base)
    from .retro_os2 import B8
    jj, ii = np.mgrid[0:gh, 0:gw]
    C5 = [mix(C[0], "#1A0628", 0.3)] + list(C[1:])
    Q = np.where(N, np.clip(np.floor(V * (len(C5) - 1) + B8[jj % 8, ii % 8] * 0.998), 0, len(C5) - 1).astype(int), -1)
    edge = _fat(N, 1) & ~N
    blit(p.doc, "Wax", np.where(edge, 0, -1), 0, 0, px, [mix(C[0], "#0A0214", 0.75)])
    blit(p.doc, "Wax", Q, 0, 0, px, C5)
    seal(p.doc, W, H)
    w_ = word.title() if not own else "Your Word"
    title = ch([f"{w_} Typography Poster With Melting 3D Letters, {nm} Colors, Repeated Bold Type, Dithered Dripping Wax", f"Melting {w_} Lettering, Heavy Type Repeated In Rows, One Line Drips Over The Others, Dithered {nm} Gradient, Modern Poster"])
    from .geoart import _out
    inf = _out("wax_type", f"Melting {w_} poster", title, [f"Melting {w_} Typography", "Dripping Letter Poster"], "One word in rows of heavy type; one row melts and runs over the rest.", ["melting", "typography", "lettering", "drip", "wax", "liquid", "poster", "bold", "dither", "3d", "word", word.lower(), "modern", "hot"], C[1:4], paper)
    inf["own_page"] = True
    return p.doc, inf


STYLES = {"os_drag": "Clown and alien smears (copies left behind)", "wax_type": "Poster type that melts"}
GENERATORS = {"os_drag": os_drag, "wax_type": wax_type}
DAY = {"os_love": "Valentine computer windows", "os_luck": "St Patrick's Day computer windows"}
DAY_GEN = {"os_love": os_love, "os_luck": os_luck}
