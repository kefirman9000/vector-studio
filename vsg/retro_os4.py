"""What a hung computer paints with its windows (own designs, windows from vsg/retro_os2):
  os_words   - a window is dragged about and its smear writes a word
  os_shell   - windows that shrink along a spiral, like a shell or a horn
  os_mandala - the same smear mirrored round the middle
  os_braid   - several windows dragged at once, over and under one another
  os_things  - smears of folders, hearts, disks, ghosts, arrows"""
import math

from . import anim
from .core import luminance, mix
from .retro_os2 import ARROW, SAY, SPRITES, pointer
from .retro_os3 import RAINBOW, _desk, _finish, put
from .winmove import Moves

TAU = math.tau
#          colours that follow one another along a smear
RUNS = {"Sunset": ["#3A1A6A", "#B02A7A", "#F0504A", "#FF9A3A", "#FFE07A"], "Ocean": ["#0E2A5A", "#1F6FC0", "#2EC0D0", "#A8F0D8", "#FFFFFF"], "Candy": ["#FF5AA8", "#FFA0D0", "#FFF0A8", "#8AE0F0", "#A08AFF"], "Acid": ["#0E3A2A", "#1FA85A", "#B8F03A", "#FFF36A", "#FF5AC0"],
        "Fire": ["#2A0A12", "#A8162A", "#F0522A", "#FFB02E", "#FFF3B0"], "Rainbow": ["#E8323A", "#FF9A2E", "#FFE04A", "#3FC06A", "#2A8AF0", "#8A4AE8", "#F05AB0"], "Berry": ["#22104A", "#5A2AB0", "#C04AE0", "#FF8AC8", "#FFE0EC"], "Mint": ["#0F4A4A", "#2E9E8A", "#8AE0B8", "#F4FFE8", "#FFC8A8"],
        "Ink": ["#111118", "#4A4A5A", "#9A9AA8", "#E4E4EA", "#FFFFFF"]}
#          the page behind each
BEHIND = {"Sunset": ["#160A30", "#FFD9A0", "#2A5FD8"], "Ocean": ["#07142E", "#FF7A5A", "#FFE9C8"], "Candy": ["#2A1A6A", "#FFFFFF", "#FFE04A"], "Acid": ["#081A12", "#FF7AD0", "#F4FFE0"], "Fire": ["#12060A", "#8AD8F0", "#FFF0D8"], "Rainbow": ["#101018", "#FFFFFF", "#F6EBD8"],
          "Berry": ["#100624", "#FFE04A", "#C8F0E0"], "Mint": ["#062420", "#FF8A6A", "#FFF6E0"], "Ink": ["#FF5A2E", "#FFD23A", "#FF8AC0", "#8AD0F0"]}

#          runs for the days of the year
DAYS = {"Rose": ["#5A0A2A", "#D8264A", "#FF6A8A", "#FFB8CC", "#FFF0F4"], "Kiss": ["#7A0F5A", "#F0408A", "#FF9AC0", "#FFE0A8", "#FFFFFF"], "Valentine": ["#C2122E", "#FF5A7A", "#FFD0DC", "#B86AE8", "#FF8AC8"],
        "Clover": ["#0B3A22", "#1F8A4A", "#5AC85A", "#D0F08A", "#FFF6C8"], "Lucky": ["#0E4A3A", "#2EA86A", "#FFD23A", "#FFF0A8", "#FFFFFF"], "Irish": ["#0F6A3A", "#8AE08A", "#FFFFFF", "#FFC07A", "#FF8A2E"]}
BEHIND.update({"Rose": ["#2A0616", "#FFC4D6", "#FFF1E4"], "Kiss": ["#FFD6E6", "#3A0A3A", "#FF5A8A"], "Valentine": ["#FFE6EC", "#4A0620", "#FF9AC4"], "Clover": ["#062418", "#FFF4DC", "#FFC81E"], "Lucky": ["#0C2E1E", "#FFF4DC", "#1F7A4A"], "Irish": ["#0A3A24", "#FFE27A", "#EAF8E0"]})
ALL = {**RUNS, **DAYS}


def _run(cols, f):
    f = min(0.9999, max(0.0, f)) * (len(cols) - 1)
    i = int(f)
    return mix(cols[i], cols[i + 1], f - i)


class Paint:
    """How the windows of a smear are coloured along the way."""

    def __init__(p, o, rng, skin, th=None):
        p.o, p.how = o, rng.choice(["whole", "whole", "whole", "bars", "plain"]) if skin not in ("one bit", "amber") else "plain"
        p.name = rng.choice(th["runs"] if th else list(RUNS))
        p.cols = ALL[p.name]
        p.how = "whole" if th else p.how
        if rng.random() < 0.5:
            p.cols = p.cols[::-1]
        if p.how == "whole":
            o.bg = rng.choice(BEHIND[p.name])
            o.doc.background = o.bg
            o.tint = p.cols[2]
        p.keep = (o.face, o.hi, o.lo, o.bar, o.ink, o.field, o.accent, o.dark)

    def at(p, f):
        o = p.o
        if p.how == "plain":
            return
        if p.how == "bars":
            k = (f % 1.0) * len(RAINBOW)
            a, b = RAINBOW[int(k) % len(RAINBOW)], RAINBOW[(int(k) + 1) % len(RAINBOW)]
            o.bar = (mix(a[0], b[0], k % 1), mix(a[1], b[1], k % 1))
            return
        c = _run(p.cols, f)
        o.face, o.hi, o.lo = c, mix(c, "#FFFFFF", 0.6), mix(c, "#1A0A3A", 0.42)
        o.bar = (mix(c, "#12062E", 0.5), mix(c, "#12062E", 0.18))

    def off(p):
        """The last window is a real one."""
        p.o.face, p.o.hi, p.o.lo, p.o.bar, p.o.ink, p.o.field, p.o.accent, p.o.dark = p.keep


def _even(P, step):
    """Points at the same distance along a line."""
    out, left = [P[0]], step
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        d = math.hypot(bx - ax, by - ay)
        while d > left:
            f = left / d
            ax, ay = ax + (bx - ax) * f, ay + (by - ay) * f
            out.append((ax, ay))
            d -= left
            left = step
        left -= d
    return out


def _arc(cx, cy, rx, ry, a0, a1, n=28):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


#         one line letters in a box 1 x 1 (y down), each a list of strokes
FONT = {"C": [_arc(0.5, 0.5, 0.5, 0.5, -48, -312, 40)], "O": [_arc(0.5, 0.5, 0.5, 0.5, -90, 270, 60)], "0": [_arc(0.5, 0.5, 0.42, 0.5, -90, 270, 60)], "K": [[(0, 0), (0, 1)], [(0.95, 0), (0.05, 0.55), (1, 1)]], "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]], "L": [[(0, 0), (0, 1), (0.9, 1)]],
        "H": [[(0, 0), (0, 1)], [(0, 0.5), (1, 0.5)], [(1, 0), (1, 1)]], "I": [[(0.5, 0), (0.5, 1)]], "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, 0.5), (0.85, 0.5)]], "W": [[(0, 0), (0.25, 1), (0.5, 0.25), (0.75, 1), (1, 0)]], "M": [[(0, 1), (0, 0), (0.5, 0.7), (1, 0), (1, 1)]],
        "Y": [[(0, 0), (0.5, 0.5)], [(1, 0), (0.5, 0.5), (0.5, 1)]], "S": [_arc(0.5, 0.25, 0.46, 0.25, -30, -270, 30) + _arc(0.5, 0.75, 0.46, 0.25, -90, 150, 30)], "4": [[(0.75, 1), (0.75, 0), (0, 0.68), (1, 0.68)]], "P": [[(0, 1), (0, 0), (0.5, 0)] + _arc(0.5, 0.27, 0.45, 0.27, -90, 90, 20) + [(0, 0.54)]],
        "V": [[(0, 0), (0.5, 1), (1, 0)]], "X": [[(0, 0), (1, 1)], [(1, 0), (0, 1)]], "U": [[(0, 0), (0, 0.5)] + _arc(0.5, 0.5, 0.5, 0.5, 180, 0, 30) + [(1, 0)]], "A": [[(0, 1), (0.5, 0), (1, 1)], [(0.2, 0.66), (0.8, 0.66)]], "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
        "R": [[(0, 1), (0, 0), (0.5, 0)] + _arc(0.5, 0.26, 0.45, 0.26, -90, 90, 20) + [(0, 0.52), (0.45, 0.52), (1, 1)]], "G": [_arc(0.5, 0.5, 0.5, 0.5, -45, -360, 40) + [(0.55, 0.5)]], "B": [[(0, 1), (0, 0), (0.45, 0)] + _arc(0.45, 0.24, 0.4, 0.24, -90, 90, 16) + [(0, 0.48), (0.5, 0.48)] + _arc(0.5, 0.74, 0.46, 0.26, -90, 90, 16) + [(0, 1)]],
        "Z": [[(0, 0), (1, 0), (0, 1), (1, 1)]], "D": [[(0, 1), (0, 0), (0.45, 0)] + _arc(0.45, 0.5, 0.52, 0.5, -90, 90, 24) + [(0, 1)]]}
WORDS = ["OK", "NO", "HI", "LOL", "404", "WOW", "YES", "HEY", "OOPS", "LOVE", "HELP", "NOPE", "BYE", "OMG", "MEH", "ZZZ", "WHY", "LAG", "HELLO", "ERROR"]


def _windows(o, S, paint, ends=None, name=""):
    """S: places (x, y, w, h, scale of the title bar, where in the run of colours); ends: which of them are real windows."""
    m, t = o.m, o.t
    for i, (x, y, w, h, z, f) in enumerate(S):
        if ends and ends[i]:
            paint.off()
        else:
            paint.at(f)
        o.m, o.t = m * z, t * (z if ends and ends[i] else max(0.35, z))
        o.win(x, y, w, h, name if ends and ends[i] else "")
    o.m, o.t = m, t
    paint.off()


def _side(S, k):
    """k trails that lie in S side by side, one place of each in turn."""
    return [S[q::k] for q in range(k)]


def _state(o):
    return o.rng.getstate()


def os_words(rng, W, H, pal=None, th=None):
    o, skin = _desk(rng, W, H, th and th["skins"])
    ch, m = rng.choice, o.m
    paint = Paint(o, rng, skin, th)
    A = W / H
    word = ch([w for w in (th["words"] if th else WORDS) if (len(w) <= 3 if A > 0.9 else len(w) <= 2 or len(w) == 4) or (A > 1.35 and len(w) <= 5)])
    rows = [word] if A > 0.9 or len(word) <= 2 else [word[:2], word[2:]]
    n = max(len(r) for r in rows)
    M = m * 0.05
    cw, rh = (W - 2 * M) / n, (H - 2 * M) / len(rows)
    ww = min(cw * 0.36, m * 0.24, rh * 0.42)
    hh = ww * 0.62
    S = []
    G = []                                                                    # where each stroke begins
    total = sum(len(FONT[c]) for c in word)
    done = 0
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            gw = min(cw * 0.94 - ww, rh * 0.95 - hh) if c != "I" else cw * 0.3
            gh = min(rh * 0.94 - hh, (cw * 0.94 - ww) * 1.7)
            gw = min(cw * 0.94 - ww, gh * 1.15) if c != "I" else gw
            x0 = M + (W - 2 * M - cw * len(r)) / 2 + cw * (i + 0.5) - gw / 2 - ww / 2
            y0 = M + rh * (j + 0.5) - gh / 2 - hh / 2
            for st in FONT[c]:
                G.append(len(S))
                P = _even([(x0 + a * gw, y0 + b * gh) for a, b in st] , m * 0.0125)
                for q, (x, y) in enumerate(P):
                    S.append((x, y, ww, hh, min(1.0, ww / (m * 0.24)) * 0.95, (done + q / len(P)) / total))
                done += 1
    T = anim.t()
    x, y, w, h, z, _f = S[-1]
    called = ch(["HELP", "WORD.EXE", "PEN.EXE", "HUNG"])
    if T is None:
        _windows(o, S + [S[-1]], paint, [False] * len(S) + [True], called)    # the last one with its name on it
    else:                                                                     # all strokes of all letters are written at once
        E = Moves(rng, W, H, False, paint.how != "plain").draw([S[a:b] for a, b in zip(G, G[1:] + [len(S)])], True)
        _windows(o, [e[2] for e in E], paint, [e[3] for e in E], "")
    if T is None:
        pointer(o, x + w * 0.55, y + h * 0.55)
    nice = word.title() if len(word) > 3 else word
    title = ch([f"The Word {nice} Written By A Frozen Computer Window, Retro Desktop Glitch Typography, Smeared Pop Up Trail, Y2K Art", f"{nice} Lettering Made Of Repeated Computer Windows, 90s Lag Trail Type, Nostalgic Glitch Poster"])
    d, inf = _finish(o, "os_words", f"Window Smear Word {nice}", title, [f"{nice} Glitch Window Typography", "Computer Lag Lettering"], f"A hung window writes {nice}.", [word.lower(), "typography", "lettering", "word", "lag", "trail", "abstract"], skin)
    return d, inf


def os_shell(rng, W, H, pal=None):
    o, skin = _desk(rng, W, H)
    ch, v, m = rng.choice, rng.uniform, o.m
    paint = Paint(o, rng, skin)
    way = ch(["shell", "shell", "horn", "horn", "arms", "cone"])
    r = v(0.55, 0.8)
    n = 150
    S = []
    way_ = -1 if rng.random() < 0.5 else 1
    a0 = v(0, TAU)
    if way in ("shell", "arms"):
        arms = 1 if way == "shell" else ch([3, 4, 5])
        n = 170 if arms == 1 else 58
        cx, cy = W * (v(0.4, 0.6) if arms == 1 else 0.5), H * (v(0.42, 0.58) if arms == 1 else 0.5)
        turns = v(2.4, 3.4) if arms == 1 else v(0.7, 1.1)
        for i in range(n):
            f = i / (n - 1)
            z = (1 - f) ** 1.5 * 0.97 + 0.03
            for k in range(arms):
                a = a0 + way_ * f * TAU * turns + TAU * k / arms
                R = z * 0.62
                w = m * (0.5 if arms == 1 else 0.4) * z
                S.append((cx + R * W * 0.8 * math.cos(a) - w / 2, cy + R * H * 0.86 * math.sin(a) - w * r / 2, w, w * r, max(0.12, z) * 0.95, f))
    elif way == "horn":                                                       # it swings from side to side and comes nearer
        k, p = v(1.2, 2.2), v(0, TAU)
        up = H > W * 1.1
        for i in range(n):
            f = i / (n - 1)
            z = 0.06 + 0.94 * f ** 1.4
            w = m * 0.56 * z
            u, q = 0.06 + 0.74 * f, 0.5 + (0.42 - 0.16 * f) * math.sin(k * TAU * f + p)
            x, y = (q, u) if up else (u if way_ > 0 else 1 - u, q)
            S.append((x * W - w / 2, y * H - w * r / 2, w, w * r, z, 1 - f))
    else:                                                                     # straight to a point far away, a bundle of them
        px, py = W * v(0.4, 0.6), H * v(0.3, 0.6)
        k = ch([4, 6, 8])
        rays = [a0 * 0 + TAU * (q + 0.5) / k for q in range(k)]
        n = 34
        for i in range(n):
            f = i / (n - 1)
            z = 0.05 + 0.95 * f ** 1.8
            w = m * 0.42 * z
            for q, a in enumerate(rays):
                a2 = a + way_ * 0.55 * (1 - f)
                S.append((px + W * 0.62 * z * math.cos(a2) - w / 2, py + H * 0.66 * z * math.sin(a2) - w * r / 2, w, w * r, z, 1 - f))
    if anim.t() is not None:
        E = Moves(rng, W, H, way != "horn", paint.how != "plain").draw(_side(S, arms if way == "arms" else k if way == "cone" else 1))
        S = [e[2] for e in E]
    x, y, w, h, z, _f = S[-1]
    _windows(o, S, paint)
    if way == "horn":                                                         # the near end is a real window
        z0 = min(1.0, z)
        o.m, o.t, keep = o.m * max(0.3, z0), o.t * max(0.35, z0), (o.m, o.t)
        put(o, "say", x, y, w, h, o.rng.getstate(), ch(SAY))
        o.m, o.t = keep
    if anim.t() is None:
        pointer(o, min(W * 0.93, max(W * 0.04, x + w * 0.6)), min(H * 0.9, max(H * 0.04, y + h * 0.6)))
    how = {"shell": "Spiral Shell", "arms": "Spiral Arms", "horn": "Horn", "cone": "Vortex"}[way]
    title = ch([f"Computer Windows In A {how}, Retro Desktop Lag Glitch, Abstract Y2K Geometric Background, Endless Repeated Frames", f"{how} Made Of Old Computer Windows, 90s Interface Smear, Hypnotic Glitch Art Wallpaper"])
    return _finish(o, "os_shell", f"Window {how}", title, [f"Retro Window {how}", "Computer Window Spiral"], "Windows that shrink along a curve.", ["spiral", "vortex", how.lower(), "abstract", "hypnotic", "geometric", "lag"], skin)


def os_mandala(rng, W, H, pal=None):
    o, skin = _desk(rng, W, H)
    ch, v, m = rng.choice, rng.uniform, o.m
    paint = Paint(o, rng, skin)
    way = ch(["rose", "rose", "mirror", "mirror", "rings"])
    r = v(0.5, 0.75)
    S, G = [], []
    if way == "rose":                                                         # a rose curve, all petals growing at once
        k = ch([3, 4, 5, 6])
        w = m * v(0.2, 0.28)
        n = 46
        for i in range(n):
            f = i / (n - 1)
            for q in range(k):
                a = TAU * q / k - TAU / 4
                b = (f - 0.5) * TAU / k * 1.0
                R = math.cos((f - 0.5) * math.pi) ** 0.8
                S.append((W / 2 + (W - w) / 2 * 0.97 * R * math.cos(a + b) - w / 2, H / 2 + (H - w * r) / 2 * 0.97 * R * math.sin(a + b) - w * r / 2, w, w * r, 0.72, f))
    elif way == "mirror":                                                     # one wild line and its reflections
        w = m * v(0.22, 0.3)
        a, b, p, q = ch([1, 2, 3]), ch([1, 2, 3]), v(0, TAU), v(0, TAU)
        if a == b:
            b = a % 3 + 1
        n = 64
        for i in range(n):
            f = i / (n - 1)
            x, y = 0.5 + 0.5 * math.sin(a * f * TAU * 0.75 + p), 0.5 + 0.5 * math.sin(b * f * TAU * 0.75 + q)
            x, y = 0.5 * x, 0.5 * y
            for fx, fy in ((0, 0), (1, 1), (1, 0), (0, 1)):
                S.append(((W - w) * (1 - x if fx else x), (H - w * r) * (1 - y if fy else y), w, w * r, 0.76, f))
    else:                                                                     # ring in ring
        w = m * v(0.22, 0.28)
        for j in range(5, 0, -1):
            n = 9 * j + 5
            for i in range(n):
                a = TAU * i / n - TAU / 4 + 0.3 * j
                if i == 0:
                    G.append(len(S))
                S.append((W / 2 + (W - w) / 2 * 0.98 * j / 5 * math.cos(a) - w / 2, H / 2 + (H - w * r) / 2 * 0.98 * j / 5 * math.sin(a) - w * r / 2, w, w * r, 0.74, (5 - j) / 5 + 0.2 * i / n))
    if anim.t() is not None:                                                  # every petal, every ring sets off and stops together with the others
        mv = Moves(rng, W, H, True, paint.how != "plain")
        E = mv.draw([S[a:b] for a, b in zip(G, G[1:] + [len(S)])], True) if way == "rings" else mv.draw(_side(S, k if way == "rose" else 4))
        S = [e[2] for e in E]
    st, msg = _state(o), ch(SAY)
    _windows(o, S, paint)
    w = m * 0.42
    spot = put(o, "say", W / 2 - w / 2, H / 2 - w * 0.23, w, w * 0.46, st, msg)       # a message in the middle of it all
    pointer(o, *spot)
    how = {"rose": "Flower Mandala", "mirror": "Kaleidoscope", "rings": "Target Rings"}[way]
    title = ch([f"Computer Window {how}, Symmetrical Retro Desktop Glitch Pattern, Repeated Pop Up Frames, Y2K Abstract Art", f"{how} Made Of Old Computer Windows With Pop Up Message, 90s Interface Smear, Hypnotic Symmetry Background"])
    return _finish(o, "os_mandala", f"Window {how}", title, [f"Retro Window {how}", "Symmetrical Computer Glitch"], "A smear of windows mirrored round the middle.", ["mandala", "kaleidoscope", "symmetry", "symmetrical", "flower", "abstract", "pattern"], skin)


def os_braid(rng, W, H, pal=None):
    o, skin = _desk(rng, W, H, ["classic", "classic", "bubblegum", "mint", "night", "butter", "sky"])
    ch, v, m = rng.choice, rng.uniform, o.m
    paint = Paint(o, rng, skin)
    paint.how = "whole"
    k = ch([2, 3, 3, 4])
    names = rng.sample(list(RUNS), k)
    o.bg = ch(["#101018", "#FFFFFF", "#F6EBD8", "#1B2A6B", "#FFD23A", "#FF7AB4", "#008080"])
    o.doc.background = o.bg
    way = ch(["braid", "braid", "cross", "knots"])
    up = H > W * 1.1
    w = m * v(0.24, 0.32)
    h = w * v(0.55, 0.75)
    n = 96
    turns, p = v(1.4, 2.6) if way == "braid" else v(0.8, 1.4), v(0, TAU)
    L = [(ch([1, 2, 3]), ch([1, 2, 3]), v(0, TAU), v(0, TAU)) for _ in range(k)]
    S, D = [], []
    for i in range(n):
        f = i / (n - 1)
        now = []
        for q in range(k):
            if way == "braid":
                a = f * TAU * turns + TAU * q / k + p
                x, y, z = f, 0.5 + 0.46 * math.sin(a), math.cos(a)
            elif way == "cross":
                y0 = (q + 0.5) / k
                x, y, z = (f if q % 2 else 1 - f), 0.5 + 0.48 * math.sin(f * TAU * (0.5 + 0.25 * q) + TAU * y0), q
            else:
                a, b, c, d = L[q]
                b = b if a != b else a % 3 + 1
                x, y, z = 0.5 + 0.49 * math.sin(a * f * TAU * 0.6 + c), 0.5 + 0.49 * math.sin(b * f * TAU * 0.6 + d), q
            x, y = (y, x) if up else (x, y)
            now.append((z, q, x * (W - w), y * (H - h), f))
        for z, q, x, y, f_ in sorted(now):                                    # who is nearer lies on top
            S.append((x, y, w, h, 0.8, f_))
            D.append(q)
    if anim.t() is not None:
        near = (lambda q, f: math.cos(f * TAU * turns + TAU * q / k + p)) if way == "braid" else (lambda q, f: q)
        E = Moves(rng, W, H).draw([[s for s, d in zip(S, D) if d == q] for q in range(k)], False, near)
        S, D = [e[2] for e in E], [e[0] for e in E]
    m0, t0 = o.m, o.t
    o.m, o.t = m0 * 0.8, t0 * 0.8
    for (x, y, a, b, _z, f), q in zip(S, D):
        paint.cols = RUNS[names[q]]
        paint.at(0.08 + 0.84 * f)
        o.win(x, y, a, b, "")
    o.m, o.t = m0, t0
    paint.off()
    if anim.t() is None:
        x, y = S[-1][:2]
        pointer(o, x + w * 0.5, y + h * 0.5)
    title = ch([f"{k} Computer Windows Braided Together, Colorful Retro Lag Trails, 90s Desktop Glitch, Abstract Ribbon Background, Y2K Art", "Overlapping Computer Window Smears In Bright Gradient Colors, Frozen Desktop Trails, Woven Ribbons, Nostalgic Glitch Wallpaper"])
    return _finish(o, "os_braid", "Braided Window Trails", title, ["Braided Computer Window Trails", "Colorful Lag Ribbons"], "Several hung windows dragged at once.", ["ribbon", "braid", "woven", "gradient", "colorful", "abstract", "lag", "trail"], skin)


MORE = {"clover": (["...ooo.ooo...", "..ogggoggglo.", ".oggggogggggo", ".ogggggggggo.", "..oogggggoo..", ".oggggggggglo", "ogggggogggggo", "oggggooogggo.", ".oooo.o.ooo..", "......oo.....", ".......oo....", "........oo..."], {"g": "#2EA84E", "l": "#A8F07A"}),
        "coin": (["....ooooo....", "..ooyyyyyoo..", ".oywwyyyyydo.", ".oywyoooyydo.", "oywyoyyyyyydo", "oywyoyyyyyydo", "oyyyoyooyyydo", "oyyyoyyoyyydo", ".oyyyoooyydo.", ".oyyyyyyyddo.", "..ooyyyddoo..", "....ooooo...."], {"y": "#FFC82E", "w": "#FFF6C8", "d": "#D88A12"})}


def os_things(rng, W, H, pal=None, th=None):
    """Not only windows hang."""
    import numpy as np

    from .retro_os2 import blit
    o, skin = _desk(rng, W, H, ["classic"])
    ch, v, m = rng.choice, rng.uniform, o.m
    kind = ch(["arrow", "arrow", "arrow", "folder", "heart", "disk", "ghost", "star", "mail", "cup", "bomb", "disc"] if not th else th["things"])
    name = ch(th["runs"] if th else list(RUNS))
    cols = ALL[name] if rng.random() < 0.5 else ALL[name][::-1]
    o.bg, o.tint = ch(BEHIND[name]), cols[2]
    o.doc.background = o.bg
    if kind == "arrow":
        rows, pal_ = ARROW, {"w": "#FFFFFF"}
    else:
        rows, pal_ = SPRITES.get(kind) or MORE[kind]
    a_, b_ = max(len(r) for r in rows), len(rows)
    A = np.full((b_, a_), -1)
    keys = ["o"] + list(pal_)
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in keys:
                A[j, i] = keys.index(c)
    line = [k for k in range(len(keys)) if keys[k] != "o"]
    flat = np.where(A > 0, 1, A)                                              # in the smear only an outline and one colour
    way = ch(["loops", "waves", "scribble", "rounds", "swarm", "swarm"])
    size = m * (v(0.2, 0.3) if way != "swarm" else v(0.13, 0.18))
    px = size / max(a_, b_)
    w, h = a_ * px, b_ * px
    n, up = 130, H > W * 1.1
    k_, amp, p, q = ch([2, 3, 4]) if not up else ch([1, 2, 3]), v(0.1, 0.17), v(0, TAU), v(0, TAU)
    a, b = ch([(1, 2), (2, 3), (3, 2), (1, 3)])
    R = []
    if way == "swarm":                                                        # many, all swept along the same way
        cnt = round(11 * max(W, H) / m)
        n = 20
        base = v(0, TAU)
        H_ = []
        for _ in range(cnt * 40):
            x, y = v(0.02, 0.98) * W, v(0.02, 0.98) * H
            if all(math.hypot(x - c, y - d) > size * 1.35 for c, d in H_):
                H_.append((x, y))
            if len(H_) >= cnt:
                break
        flow = lambda x, y: base + 1.5 * math.sin(x / W * 3.1 + p) + 1.3 * math.cos(y / H * 2.7 + q)
        ways = []
        for x, y in H_:                                                       # back along the stream, then forward to where it is
            P = [(x, y)]
            for _ in range(n - 1):
                t = flow(x, y)
                x, y = x - math.cos(t) * px * 1.9, y - math.sin(t) * px * 1.9
                P.append((x, y))
            ways.append(P[::-1])
        for i in range(n):
            for P in ways:
                R.append((P[i][0] - w / 2, P[i][1] - h / 2, i / (n - 1), i == n - 1))
    else:
        for i in range(n):
            f = i / (n - 1)
            if way == "loops":
                x, y = f * (1 - 2 * amp) + amp + amp * math.cos(f * TAU * k_ + math.pi), 0.5 + 0.47 * math.sin(f * TAU * k_)
            elif way == "waves":
                x, y = f, 0.5 + 0.47 * math.sin(f * TAU * (k_ - 0.5) + p)
            elif way == "scribble":
                x, y = 0.5 + 0.49 * math.sin(a * f * TAU + p), 0.5 + 0.49 * math.sin(b * f * TAU + q)
            else:
                s = 1 - 0.75 * f
                x, y = 0.5 + 0.49 * s * math.cos(f * TAU * 3 + p), 0.5 + 0.49 * s * math.sin(f * TAU * 3 + p)
            x, y = (y, x) if up and way in ("loops", "waves") else (x, y)
            R.append(((W - w) * min(1, max(0, x)), (H - h) * min(1, max(0, y)), f, i == n - 1))
    T = anim.t()
    R = [(*q, 1.0) for q in R]
    if T is not None:
        k = len(R) // n
        E = Moves(rng, W, H).draw([[(x, y, w, h, 1.0, f) for x, y, f, *_e in R[q::k]] for q in range(k)])
        R = [(e[2][0], e[2][1], e[2][5], e[3], e[2][4]) for e in E]
    low = min(cols, key=luminance)
    dark = mix(_run(cols, 0.0 if luminance(cols[0]) < luminance(cols[-1]) else 1.0), "#0A0618", 0.6)
    real = [dark if name != "Ink" else "#111118"] + [pal_[k] for k in pal_]
    for x, y, f, end, z in R:
        if T is None:
            x, y = round(x / px * 2) * px / 2, round(y / px * 2) * px / 2     # from square to square, as on the screen
        if end:
            blit(o.doc, "Windows", A, x, y, px * z, real)
        else:
            c = _run(cols, f)
            blit(o.doc, "Windows", flat, x, y, px * z, [mix(c, mix(low, "#0A0618", 0.4), 0.85), c])
    del line
    nm = {"arrow": "Mouse Pointer", "folder": "Folder", "heart": "Heart", "disk": "Floppy Disk", "ghost": "Ghost", "star": "Star", "mail": "Envelope", "cup": "Coffee Cup", "bomb": "Bomb", "disc": "Compact Disc", "clover": "Shamrock", "coin": "Gold Coin"}[kind]
    title = ch([f"Pixel {nm} Trail In {name} Colors, Retro Computer Lag Glitch, Smeared 90s Desktop Icon, Abstract Y2K Background", f"Frozen {nm} Icon Smear, Old Computer Trail Effect, {name} Gradient, 8 Bit Pixel Art, Nostalgic Glitch Wallpaper"])
    d, inf = _finish(o, "os_things", f"{nm} Trail", title, [f"Pixel {nm} Trail", "Retro Computer Lag Art"], f"A {nm.lower()} that leaves itself behind.", [nm.lower(), "pixel", "8 bit", "icon", "trail", "lag", "abstract", name.lower(), "gradient"], "classic")
    inf["subject"] = f"Retro {nm} Trail" if "subject" in inf else inf.get("subject")
    return d, inf


STYLES = {"os_words": "Words written by a frozen window", "os_shell": "Spirals and shells of computer windows", "os_mandala": "Mandalas of computer windows", "os_braid": "Braided window trails", "os_things": "Smears of pointers, folders, hearts, disks"}
GENERATORS = {"os_words": os_words, "os_shell": os_shell, "os_mandala": os_mandala, "os_braid": os_braid, "os_things": os_things}
