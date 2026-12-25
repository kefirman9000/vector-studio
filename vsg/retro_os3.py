"""Windows without end (own designs, in the looks of vsg/retro_os2):
  os_popups - one window again and again along a path: stairs, a heart, a ring, a burst, columns...
  os_trail  - the smear a hung window leaves when it is dragged over the screen
  os_tunnel - a window in a window in a window
  os_storm  - all kinds of windows pop up all over the page
In a video the pointer clicks once and then stays where it is, while the windows come by themselves."""
import math

from . import anim
from .core import Doc, mix
from .retro_os import _tags
from .retro_os2 import NAMES, SAY, SKINS, WINDOWS, Desk, _marks, pointer, w_say
from .trends2 import _info
from .winmove import Moves, soft

TAU = math.tau
RAINBOW = [("#E8323A", "#FF8A6A"), ("#F0742A", "#FFB85A"), ("#D8A010", "#FFDF5A"), ("#2E9E4A", "#8AE07A"), ("#1E9AA8", "#7AE0DC"), ("#2A5FD8", "#7AB4FF"), ("#6A3FD0", "#B89AFF"), ("#D03FA0", "#FF9AD8")]
GROUNDS = ["#008080", "#1B2A6B", "#EFE7D6", "#FF7AB4", "#FFD23A", "#FF6A3A", "#8AD0F0", "#B8A2FF", "#FFFFFF", "#111118"]


def dress(o, skin):
    """Other clothes for the windows that follow."""
    o.face, o.hi, o.lo, o.ink, o.field, bars, o.tt, o.how, _p = SKINS[skin]
    o.skin, o.bar = skin, o.rng.choice(bars)
    from .core import luminance
    o.dark = luminance(o.face) < 0.15
    o.accent = o.bar[0] if luminance(o.bar[0]) < 0.6 or o.dark else o.ink


def _desk(rng, W, H, pool=None):
    skin = rng.choice(pool or ["classic", "classic", "classic", "bubblegum", "mint", "one bit", "night", "amber", "butter", "sky"])
    o = Desk(rng, W, H, skin)
    o.bag = lambda _n, things: o.rng.choice(things)
    o.dice, o.tint = rng.getstate(), o.bar[0]
    if skin == "classic":
        o.bg = rng.choice(GROUNDS)
    elif skin == "one bit":
        o.bg = rng.choice(["#FFD23A", "#FF9AC4", "#8AD0F0", "#FF6A3A", "#FFFFFF"])
    o.doc.background = o.bg
    o.t = o.m * 0.0036
    return o, skin


def put(o, kind, x, y, w, h, state, msg=None, press=False):
    """One window with its own buttons. The same state gives the same window. -> the middle of its last button, or None."""
    o.rng.setstate(state)
    o.keys = []
    if kind == "say":
        w_say(o, x, y, w, h, msg)
    else:
        WINDOWS[kind][0](o, x, y, w, h)
    spot = None
    mono = o.skin in ("one bit", "amber")
    for j, (a, b, c, d, label, cap, mark) in enumerate(o.keys):
        p = press and j == len(o.keys) - 1
        o.bevel(a, b, c, d, not p or mono, o.ink if p and mono else o.face, L=o.L)
        s, ink = o.t if p else 0, o.face if p and mono else o.ink
        if label:
            o.text(label, a + c / 2 + s, b + d / 2 + s, cap or min(d * 0.4, o.m * 0.0165), c * 0.84, ink, True)
        if mark:
            _marks(o, mark, a + c / 2 + s, b + d / 2 + s, min(c, d) * 0.2, ink, o.L)
        spot = (a + c * 0.6, b + d * 0.6)
    return spot


def _path(rng, way, W, H, w, h):
    """Places for a window w x h one after another (upper left corners)."""
    A, B, wide, P = W - w, H - h, W > H * 1.1, []
    m = min(W, H)
    if way == "stairs":
        runs = 3 if W > H * 1.2 else 2
        n = 11 if runs == 3 else 14
        for r in range(runs):
            a = A * (r / max(1, runs - 1)) * 0.62
            P += [(min(A, a + W * (0.38 if wide else 0.34) * i / (n - 1)), B * i / (n - 1)) for i in range(n)]
    elif way == "bounce":
        x, y, vx, vy = 0.0, rng.uniform(0, 0.4) * B, m * 0.047, m * 0.036
        for _ in range(46):
            P.append((x, y))
            x, y = x + vx, y + vy
            if not 0 <= x <= A:
                vx, x = -vx, min(A, max(0, x))
            if not 0 <= y <= B:
                vy, y = -vy, min(B, max(0, y))
    elif way == "spiral":
        for i in range(34):
            f = i / 33
            r = (1 - f) ** 0.8
            P.append((A / 2 * (1 + r * math.cos(f * TAU * 2.2)), B / 2 * (1 + r * math.sin(f * TAU * 2.2))))
    elif way == "wave":
        P = [(A * i / 39, B / 2 * (1 + 0.92 * math.sin(i / 39 * TAU * (1.5 if wide else 1)))) for i in range(40)]
    elif way == "fan":
        P = [(A / 2 * (1 + 0.96 * math.sin((i / 25 - 0.5) * 2.6)), B * (0.04 + 0.92 * (1 - math.cos((i / 25 - 0.5) * 2.6)) / (1 - math.cos(1.3)))) for i in range(26)]
    elif way == "heart":                                                      # both halves down from the notch, in turns
        n = 25
        k = min(A / 33, B / 29.5)
        q = [(16 * math.sin(a) ** 3, -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (math.pi * i / (n - 1) for i in range(n))]
        for a, b in q:
            for s in ((-1, 1) if a > 0.3 else (1,)):
                P.append((A / 2 + s * a * k, B / 2 + (b - 2.5) * k))
    elif way == "ring":
        n = 24
        P = [(A / 2 * (1 + 0.98 * math.cos(TAU * i / n - 1.9)), B / 2 * (1 + 0.98 * math.sin(TAU * i / n - 1.9))) for i in range(n)]
    elif way == "eight":
        n = 40
        P = [((A / 2 * (1 + 0.98 * math.sin(TAU * i / n + 0.4)), B / 2 * (1 + 0.95 * math.sin(2 * (TAU * i / n + 0.4)))) if wide else (A / 2 * (1 + 0.95 * math.sin(2 * (TAU * i / n + 0.4))), B / 2 * (1 + 0.98 * math.sin(TAU * i / n + 0.4)))) for i in range(n)]
    elif way == "zigzag":
        k, n = (4, 9) if wide else (5, 7)
        for r in range(k):
            for i in range(n):
                f = i / n if r % 2 == 0 else 1 - i / n
                P.append((A * (r + i / n) / k, B * f) if wide else (A * f, B * (r + i / n) / k))
        P.append((A, B * (k % 2)) if wide else (A * (k % 2), B))
    elif way == "burst":                                                      # rays from the rim to the middle
        k = 12 if wide else 10
        for i in range(5, -1, -1):
            for q in range(k if i else 1):
                a = TAU * q / k + 0.26
                P.append((A / 2 * (1 + 1.08 * i / 5 * math.cos(a)), B / 2 * (1 + 1.08 * i / 5 * math.sin(a))))
        P = [(min(A, max(0, x)), min(B, max(0, y))) for x, y in P]
    elif way == "columns":                                                    # piles that lean the same way
        k = max(2, round(W / (w * 1.18)))
        gx = (W - k * w * 1.0) / (k + 0.6)
        n = max(7, round(B / (m * 0.066)))
        for i in range(n):
            for c in range(k):
                P.append((gx * 0.8 + c * (w + gx) + gx * 0.0 + (m * 0.02 * math.sin(i * 0.8)), B * (0.03 + 0.94 * i / (n - 1))))
    else:                                                                     # rows, like bricks
        k, n = max(2, round(W / (w * 0.92))), max(3, round(H / (h * 0.86)))
        for j in range(n):
            for i in range(k + j % 2):
                P.append(((i - 0.5 * (j % 2)) * (W / k) + (W / k - w) / 2, j * (H / n) + (H / n - h) / 2))
    return P


WAYS = {"stairs": "Stairs", "bounce": "Zigzag", "spiral": "Spiral", "wave": "Wave", "fan": "Arch", "heart": "Heart Shape", "ring": "Circle", "eight": "Figure Eight", "zigzag": "Zigzag", "burst": "Star Burst", "columns": "Tall Piles", "bricks": "Rows"}
WHAT = {"say": "Pop Up Message", "pic": "Picture Window", "play": "Music Player", "calc": "Calculator", "clock": "Clock", "load": "Loading Bar", "term": "Terminal", "chat": "Chat Window", "paint": "Paint Program", "mix": "Settings"}


def _finish(o, key, noun, title, shorts, desc, more, skin):
    nm = NAMES[skin]
    if key != "os_tunnel":                                                    # (that one fills the page)
        from . import deskback
        back = deskback.lay(o.doc, o.W, o.H, o.bg, o.dice, tint=o.tint)
        more = more + {"stars": ["stars"], "clouds": ["clouds", "sky"], "grid": ["perspective grid"], "sky": ["dither"], "stripes": ["stripes"], "checks": ["checkerboard"], "dots": ["dots"], "rays": ["rays"], "waves": ["waves"]}.get(back, [])
    inf = _info(key, f"{nm} {noun}", ["computer windows", "pop up windows", "retro computer"], _tags(["y2k", "glitch", "crash", "cascade", "repeated", "background", "vaporwave", nm.lower()] + more), [o.bg, o.bar[0], o.face], o.bg, title, shorts, desc, kind="background", key="background")
    inf["own_page"] = True
    return o.doc, inf


def _rows(way, P):
    """The places of a pattern as trails that can all set off at once."""
    if way == "stairs":
        n = 11 if len(P) == 33 else 14
        return [P[i:i + n] for i in range(0, len(P), n)]
    if way == "heart":
        return _halves(P)
    if way == "burst":
        k = (len(P) - 1) // 5
        return [[P[i * k + q] for i in range(5)] + [P[-1]] for q in range(k)]
    if way in ("columns", "bricks"):
        ys = {}
        for x, y in P:
            ys.setdefault(round(y, 3), []).append((x, y))
        rows = [ys[y] for y in sorted(ys)]
        return rows if way == "bricks" else [list(c) for c in zip(*rows)]
    return [P]


def _halves(P):
    """The two sides of the heart, each from the notch down to the tip."""
    c = P[0][0]
    return [[p for p in P if abs(p[0] - c) < 1e-6 or (p[0] > c) == right] for right in (False, True)]


def _rainbow(o, f):
    k = min(0.9999, max(0.0, f)) * (len(RAINBOW) - 1)
    p_, q_ = RAINBOW[int(k)], RAINBOW[int(k) + 1]
    o.bar = (mix(p_[0], q_[0], k % 1), mix(p_[1], q_[1], k % 1))
    o.accent = o.bar[0]


def _where(o, kind, x, y, w, h, st, msg):
    """Where the button of a window is, without drawing the window."""
    doc, o.doc = o.doc, Doc(o.W, o.H, o.bg)
    try:
        return put(o, kind, x, y, w, h, st, msg) or (x + w * 0.6, y + h * 0.7)
    finally:
        o.doc = doc


def os_popups(rng, W, H, pal=None, th=None):
    o, skin = _desk(rng, W, H, th and th["skins"])
    ch, m = rng.choice, o.m
    kind = ch(["say"] * 9 + ["pic", "pic", "pic", "play", "calc", "clock", "load", "load", "term", "chat", "paint", "mix"] if not th else ["say"])
    msg = ch(th["say"] if th else SAY)
    way = ch(th["ways"] if th else ["stairs", "stairs", "bounce", "spiral", "wave", "fan", "heart", "heart", "ring", "eight", "zigzag", "burst", "columns", "bricks"])
    r = {"say": 0.44}.get(kind) or sum(WINDOWS[kind][1:3]) / 2
    w = m * rng.uniform(0.48, 0.6) * (0.6 if way == "heart" else 0.8 if way in ("ring", "burst", "bricks", "columns") else 1) * (0.76 if r > 0.7 else 0.9 if r > 0.5 else 1)
    P = _path(rng, way, W, H, w, w * r)
    if rng.random() < 0.5 and way not in ("heart", "burst", "bricks"):
        P = [(W - w - x, y) for x, y in P]
    if th:
        o.bg = o.doc.background = ch(th["bgs"])
    many = skin not in ("one bit", "amber") and not th and rng.random() < 0.35           # title bars in all colours
    st = rng.getstate()
    spot = None
    if anim.t() is not None:                                                  # every row at once, on one clock
        mv = Moves(rng, W, H, way in ("heart", "burst", "ring", "spiral"), many)
        G = _rows(way, P)
        for q, f, (x, y, a, b, z, c), _front in mv.draw([[(x, y, w, w * r, 1.0, i / max(1, len(g) - 1)) for i, (x, y) in enumerate(g)] for g in G], way in ("stairs", "bricks")):
            if many:
                _rainbow(o, c)
            m0, t0 = o.m, o.t
            o.m, o.t = m0 * z, t0 * z
            put(o, kind, x, y, a, b, st, msg, f < 1e-6 and q == 0 and mv.click())
            o.m, o.t = m0, t0
        spot = _where(o, kind, *P[0], w, w * r, st, msg)
        P = []
    for i, (x, y) in enumerate(P):
        if many:
            o.bar = RAINBOW[(i // (2 if way == "heart" else 1)) % len(RAINBOW)]
            o.accent = o.bar[0]
        spot = put(o, kind, x, y, w, w * r, st, msg) or (x + w * 0.6, y + w * r * 0.7)
    pointer(o, *spot)                                                         # in a video it stays where it clicked
    nm = NAMES[skin]
    what, how = WHAT[kind], WAYS[way]
    title = ch([f"Endless Retro Computer {what} Windows In {how}, {nm} 90s Desktop, Repeated Pop Up Cascade, Y2K Nostalgia Background", f"{nm} Old Computer {what} Repeated In {how}, Funny Pop Up Window Trail, 90s Interface Wallpaper"])
    return _finish(o, "os_popups", "Computer Pop Up Trail", title, [f"Retro {what} Windows In {how}", "Endless Pop Up Windows", "Computer Window Cascade"], "A window that keeps coming back.", ["error message", what.lower(), how.lower()] + (["rainbow"] if many else []) + (["heart", "love"] if way == "heart" else []), skin)


def os_trail(rng, W, H, pal=None):
    """The computer hangs, and the window that is dragged leaves itself behind everywhere."""
    o, skin = _desk(rng, W, H)
    ch, m, v = rng.choice, o.m, rng.uniform
    kind, msg = "say" if rng.random() < 0.7 else ch(["pic", "load", "play"]), ch(SAY)
    r = 0.44 if kind == "say" else sum(WINDOWS[kind][1:3]) / 2
    w = m * v(0.44, 0.56) * (0.85 if r > 0.6 else 1)
    h = w * r
    A, B = W - w, H - h
    way = ch(["loops", "loops", "scribble", "scribble", "scribble", "rounds", "sweep", "sweep", "heart", "waves", "waves"])
    n = 150
    k_, amp, fx, fy, up = ch([2, 3, 4]) if W > H else ch([1, 2, 3]), v(0.08, 0.17), rng.random() < 0.5, rng.random() < 0.5, H > W * 1.1
    a, b, p, q = ch([(1, 2), (2, 3), (3, 2), (1, 3)]) + (v(0, TAU), v(0, TAU))
    P = []
    for i in range(n):
        f = i / (n - 1)
        if way == "loops":                                                    # loop after loop from side to side
            x, y = f * (1 - 2 * amp) + amp + amp * math.cos(f * TAU * k_ + math.pi), 0.5 + 0.47 * math.sin(f * TAU * k_)
            x, y = (y, x) if up else (x, y)
        elif way == "waves":
            x, y = f, 0.5 + (0.48 - 0.3 * f * (amp > 0.12)) * math.sin(f * TAU * (k_ - 0.5) + p)
            x, y = (y, x) if up else (x, y)
        elif way == "heart":
            z = TAU * (f * 1.0 + 0.0)
            q_ = min(A / 33, B / 29.5)
            x, y = 0.5 + 16 * math.sin(z) ** 3 * q_ / A, 0.5 - (13 * math.cos(z) - 5 * math.cos(2 * z) - 2 * math.cos(3 * z) - math.cos(4 * z) + 2.5) * q_ / B
        elif way == "scribble":
            x, y = 0.5 + 0.48 * math.sin(a * f * TAU + p), 0.5 + 0.48 * math.sin(b * f * TAU + q)
        elif way == "rounds":
            s = 1 - 0.72 * f
            x, y = 0.5 + 0.49 * s * math.cos(f * TAU * 3 + p), 0.5 + 0.49 * s * math.sin(f * TAU * 3 + p)
        else:                                                                 # to and fro, lower every time
            k = 5
            z = f * k % 2
            x, y = z if z < 1 else 2 - z, f
            x = x * x * (3 - 2 * x)
        x, y = 1 - x if fx else x, 1 - y if fy and way != "heart" else y
        P.append((A * min(1, max(0, x)), B * min(1, max(0, y))))
    many = skin not in ("one bit", "amber") and rng.random() < 0.5
    st = rng.getstate()
    far = n
    spot = None
    if anim.t() is not None:
        mv = Moves(rng, W, H, way == "heart", many)
        for _q, f, (x, y, a_, b_, z, c), front in mv.draw([[(x, y, w, h, 1.0, i / (n - 1)) for i, (x, y) in enumerate(P)]]):
            if many:
                _rainbow(o, c)
            m0, t0 = o.m, o.t
            o.m, o.t = m0 * z, t0 * z
            if front:
                put(o, kind, x, y, a_, b_, st, msg)
            else:
                o.win(x, y, a_, b_, "")
            o.m, o.t = m0, t0
        P = []
    for i, (x, y) in enumerate(P):
        if many:
            k = i / n * len(RAINBOW) * 1.0
            p_, q_ = RAINBOW[int(k) % len(RAINBOW)], RAINBOW[(int(k) + 1) % len(RAINBOW)]
            o.bar = (mix(p_[0], q_[0], k % 1), mix(p_[1], q_[1], k % 1))
            o.accent = o.bar[0]
        if i == far - 1:
            spot = put(o, kind, x, y, w, h, st, msg) or (x + w * 0.6, y + h * 0.7)
        else:                                                                 # of those below only edges are seen
            o.win(x, y, w, h, "")
    if anim.t() is None:                                                      # (in the video it would have to follow: there it is left out)
        pointer(o, *spot)
    nm = NAMES[skin]
    title = ch([f"Frozen Computer Window Drag Trail, Retro 90s Desktop Glitch In {nm}, Smeared Pop Up Windows, Y2K Crash Aesthetic Background", f"{nm} Hung Window Smear Effect, Old Computer Lag Trail, Repeated Dialog Box Pattern, Nostalgic Glitch Art"])
    return _finish(o, "os_trail", "Frozen Window Trail", title, ["Frozen Window Drag Trail", "Retro Computer Lag Glitch", "Window Smear Effect"], "A hung window dragged over the screen leaves itself behind.", ["lag", "frozen", "drag", "trail", "smear"] + (["rainbow"] if many else []), skin)


def os_tunnel(rng, W, H, pal=None):
    """A window in a window in a window. In a video one falls into it for ever."""
    o, skin = _desk(rng, W, H)
    ch, v = rng.choice, rng.uniform
    many = skin not in ("one bit", "amber") and rng.random() < 0.6
    f = v(0.74, 0.8)
    cx, cy = W * v(0.42, 0.58), H * v(0.46, 0.56)
    names = ["LOOK.EXE", "DEEPER.EXE", "MIRROR", "INSIDE", "HELLO?", "WINDOW", "AGAIN.EXE", "ECHO.WAV"]
    rng.shuffle(names)
    turns = len(RAINBOW)                                                      # so many windows go by in a loop: then the colours are back where they were
    T = anim.t()
    run = 0.0 if T is None else T * turns
    base = int(run)
    m0, t0 = o.m, o.t
    grounds = [mix(o.face, o.bg, 0.5), o.field]
    # each lies a little beside the middle of the one round it, and the side goes round: the tunnel winds
    turn, lean = ch([1, 1, 2, -1]) / turns, v(0.55, 0.95)
    off = [(lean * 0.46 * W * (1 - f) * math.cos(TAU * turn * q), lean * 0.26 * H * (1 - f) * math.sin(TAU * turn * q)) for q in range(turns)]
    D = [tuple(-sum(off[(q + p) % turns][e] * f ** p for p in range(70)) for e in (0, 1)) for q in range(turns)]
    for i in range(-5, 15):
        s = f ** (i - (run - base))
        k = (i + base) % turns
        w, h = W * 0.94 * s, H * 0.9 * s
        if w > W * 4:
            continue
        o.m, o.t = m0 * min(2.4, s ** 0.8) * 1.1, t0 * min(2.4, s ** 0.8)
        if many:
            o.bar = RAINBOW[k]
        X, Y, a, b = o.win(cx + D[k][0] * s - w / 2, cy + D[k][1] * s - h / 2, w, h, names[k % len(names)])
        o.r(X, Y, a, b, mix(o.bar[1], o.field, 0.55) if many else grounds[k % 2])
    o.m, o.t = m0, t0
    if T is None:
        pointer(o, cx + W * 0.02, cy + H * 0.03)
    nm = NAMES[skin]
    title = ch([f"Window Inside A Window Infinite Tunnel, Retro Computer Desktop In {nm}, 90s Interface Optical Illusion, Endless Zoom Background", f"{nm} Nested Computer Windows, Infinite Mirror Effect, Old Interface Tunnel, Y2K Hypnotic Wallpaper"])
    return _finish(o, "os_tunnel", "Window Tunnel", title, ["Infinite Window Tunnel", "Nested Retro Windows", "Endless Computer Zoom"], "A window in a window in a window.", ["tunnel", "infinite", "optical illusion", "zoom", "nested", "hypnotic"] + (["rainbow"] if many else []), skin)


def os_storm(rng, W, H, pal=None):
    """Everything at once."""
    o, skin = _desk(rng, W, H)
    ch, v, m = rng.choice, rng.uniform, o.m
    mixed = rng.random() < 0.5                                                # every window from another computer
    n = round((30 if W > H * 1.1 or H > W * 1.1 else 24) * min(1.8, max(W, H) / m / 1.4) ** 0.7)
    kinds = [k for k in WINDOWS if k not in ("keys", "icons", "cat", "snake", "mines", "files")]
    P = []
    for i in range(n):                                                        # always where the most room is left
        kind = "say" if rng.random() < 0.42 else ch(kinds)
        r = 0.46 if kind == "say" else sum(WINDOWS[kind][1:3]) / 2
        w = m * v(0.36, 0.5) * (0.78 if r > 0.8 else 1)
        h = w * r
        best = max(((v(-0.12, 1.02 - 0.88 * w / W) * W, v(-0.06, 1.0 - 0.9 * h / H) * H) for _ in range(9)), key=lambda q: min([math.hypot(q[0] + w / 2 - a - c / 2, q[1] + h / 2 - b - d / 2) for _k, a, b, c, d, *_z in P[-14:]] or [0]))
        P.append((kind, *best, w, h, ch(SAY), ch(["classic", "bubblegum", "mint", "night", "butter", "sky", "one bit"]) if mixed else skin, rng.randrange(1 << 30)))
    k0, w = "say", m * 0.56                                                   # one clear message in the middle, on top of all
    P.append((k0, (W - w) / 2, (H - w * 0.44) / 2, w, w * 0.44, ch(SAY), "classic" if mixed else skin, 7))
    P = [P[-1]] + P[:-1] + [P[-1]]
    st, spot, t1 = rng.getstate(), None, o.t
    T, N = anim.t(), len(P)
    for i, (kind, x, y, w, h, msg, sk, sd) in enumerate(P):
        if T is not None:                                                     # each opens from its middle, many at the same time; they all shut together
            z = 1.0 if i == 0 else soft((T - 0.05 - 0.5 * i / N) / 0.07) * (1 - soft((T - 0.86 - 0.03 * (1 - i / N)) / 0.09))
            if z < 0.12:
                continue
            x, y, w, h = x + w * (1 - z) / 2, y + h * (1 - z) / 2, w * z, h * z
            o.m, o.t = m * z, t1 * z
        o.rng.seed(sd)
        if mixed or sk != o.skin:
            dress(o, sk)
        last = put(o, kind, x, y, w, h, o.rng.getstate(), msg, i == 0 and T is not None and 0.015 < T < 0.05)
        o.m, o.t = m, t1
        if i == 0:
            spot = last
    rng.setstate(st)
    pointer(o, *spot)
    nm = "Colorful" if mixed else NAMES[skin]
    title = ch([f"Retro Computer Pop Up Storm, {nm} 90s Desktop Full Of Windows, Error Messages, Players And Chats, Chaotic Y2K Background", f"{nm} Information Overload, Old Computer Screen Covered In Pop Up Windows, Funny Desktop Chaos Collage"])
    d, inf = _finish(o, "os_storm", "Pop Up Storm", title, ["Retro Pop Up Storm", "90s Desktop Chaos", "Computer Window Overload"], "Windows pop up all over the screen.", ["chaos", "overload", "error message", "collage", "distraction", "colorful"], skin)
    return d, inf


STYLES = {"os_popups": "Endless pop up windows (heart, stairs, ring, burst...)", "os_trail": "Frozen window trail (retro computer lag)", "os_tunnel": "Window inside a window tunnel", "os_storm": "Pop up storm (retro computer chaos)"}
GENERATORS = {"os_popups": os_popups, "os_trail": os_trail, "os_tunnel": os_tunnel, "os_storm": os_storm}
