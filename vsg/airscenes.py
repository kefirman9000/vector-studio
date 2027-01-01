"""Pictures to spray behind airbrushed letters (airbrush.py): a lowrider, hot rod flames, roses, wings with a halo, space, the shapes of the eighties and a shore at sunset."""
import math

import numpy as np

from .core import mix
from .geoart import AND, SUB, _clip
from .metalfin import off
from .overprint import SC

TAU = math.tau
SINCE = 42                                                                    # params.word_set from which on they come by chance
BACKS = {"lowrider": "Lowrider", "flames": "Hot rod flames", "roses": "Roses", "wings": "Angel wings and halo", "space": "Planets and stars", "shapes": "80s checkerboard and shapes", "shore": "Shore at sunset", "hearts": "Two hearts and an arrow", "teddy": "Teddy bear", "lips": "Big lips", "winged": "Heart with wings", "locket": "Heart padlock and key", "cherries": "Cherries"}
NAMES = {"lowrider": "With a Lowrider on Wire Wheels", "flames": "in Hot Rod Flames", "roses": "With Red Roses", "wings": "With Angel Wings and Halo", "space": "Among Planets and Stars", "shapes": "on an 80s Checkerboard", "shore": "Before a Beach Sunset", "hearts": "on Two Hearts With an Arrow", "teddy": "With a Teddy Bear", "lips": "on Big Red Lips", "winged": "on a Winged Heart", "locket": "With a Heart Padlock and Key", "cherries": "With Cherries"}
TAGS = {"lowrider": "lowrider", "flames": "flames", "roses": "roses", "wings": "angel wings", "space": "galaxy", "shapes": "80s", "shore": "beach", "hearts": "hearts", "teddy": "teddy bear", "lips": "lips", "winged": "winged heart", "locket": "padlock", "cherries": "cherries"}
_s = lambda t: [q.strip() for q in t.split(",")]
SAY = {"lowrider": _s("LOWRIDER SUNDAY, CRUISIN, SUNDAY CRUISE, LOW AND SLOW, CANDY PAINT, HOP SEASON, ON SWITCHES, CLEAN RIDE, OLD SCHOOL, BOULEVARD, FAMILY CRUISE, LOW LIFE LOVE"),
       "flames": _s("TOO HOT, ON FIRE, HOT STUFF, HEATED, HOT ROD, BURN RUBBER, HOTHEAD, BRING THE HEAT, SPEED DEMON, FIREBALL"),
       "roses": _s("TRUE LOVE, FOREVER, MI AMOR, MY LOVE, MAMA, GRANDMA, QUEEN BEE, LOVE ALWAYS, FOREVER YOURS, MY HEART, BEAUTIFUL, ROSE"),
       "wings": _s("ANGEL, MY ANGEL, BLESSED, FOREVER LOVED, ALWAYS WITH US, FAITH, HEAVEN SENT, GRACE, GUARDIAN, FLY HIGH"),
       "space": _s("OUT OF THIS WORLD, SPACED OUT, COSMIC, STARDUST, FAR OUT, SPACE CADET, GALAXY GIRL, LOST IN SPACE, MOON CHILD, SUPERNOVA"),
       "shapes": _s("FRESH, SO FRESH, FUNKY FRESH, TOTALLY RAD, RADICAL, 80S BABY, 90S BABY, AS IF, BOOGIE, PARTY TIME, SKATE NIGHT"),
       "hearts": _s("TRUE LOVE, FOREVER, MY LOVE, BE MINE, MY BOO, LOVER BOY, LOVER GIRL, SWEETHEART, YOU AND ME, CRUSH, ALWAYS"),
       "teddy": _s("BEARY CUTE, HUG ME, CUDDLE BUG, MY BOO, BABY GIRL, SWEETIE, BEAR HUGS, SNUGGLES, CUTIE PIE"), "lips": _s("KISS ME, XOXO, MWAH, LIP GLOSS, SUGAR LIPS, KISSES, PUCKER UP, SMOOCH"),
       "winged": _s("LOVE, FOREVER, ANGEL, TRUE LOVE, MY ANGEL, FREE SPIRIT, FLY GIRL, LOVE ALWAYS"), "locket": _s("LOCKED IN, MY HEART, LOCKED UP IN LOVE, KEY TO MY HEART, FOREVER, TAKEN, OFF THE MARKET"),
       "cherries": _s("CHERRY BOMB, SO SWEET, CHERRY ON TOP, SWEET THANG, JUICY, SWEET TOOTH"),
       "shore": _s("SPRING BREAK, BEACH BUM, SUMMER LOVE, SUMMER VIBES, VACAY MODE, SURFS UP, SUNSET CLUB, MYRTLE BEACH, VENICE BEACH, PANAMA CITY, SALTY")}
# the share of the page that the letters get: left, top, right, bottom
ROOM = {"lowrider": (0.15, 0.085, 0.85, 0.47), "flames": (0.13, 0.28, 0.87, 0.82), "roses": (0.15, 0.20, 0.85, 0.80), "wings": (0.24, 0.34, 0.76, 0.74), "space": (0.17, 0.22, 0.83, 0.80), "shapes": (0.17, 0.22, 0.83, 0.78), "shore": (0.17, 0.14, 0.83, 0.66), "hearts": (0.16, 0.32, 0.84, 0.72), "teddy": (0.17, 0.57, 0.83, 0.89), "lips": (0.17, 0.33, 0.83, 0.69), "winged": (0.20, 0.50, 0.80, 0.83), "locket": (0.235, 0.27, 0.765, 0.73), "cherries": (0.17, 0.60, 0.83, 0.90)}


def room(kind, W, H, k=1.0):
    """Where the letters go."""
    a, b, c, d = ROOM[kind]
    w, h = min(W, 1.78 * H), H if kind in ("flames", "space", "shore") else min(H, W / 1.15)
    if kind == "wings":
        w = min(W, 1.55 * H)
    k = min(k, 1.06)
    x, y, q, r = (a + c) / 2, (b + d) / 2, (c - a) / 2 * k, (d - b) / 2 * k
    return W / 2 + (x - q - 0.5) * w, H / 2 + (y - r - 0.5) * h, W / 2 + (x + q - 0.5) * w, H / 2 + (y + r - 0.5) * h


sc = lambda P: [(int(x * SC), int(y * SC)) for x, y in P]


def smooth(P, n=8, closed=True):
    R, N = [], len(P)
    for i in range(N if closed else N - 1):
        a, b, c, d = [P[(i + k) % N] if closed else P[min(max(i + k, 0), N - 1)] for k in (-1, 0, 1, 2)]
        for j in range(n):
            t = j / n
            R.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return R if closed else R + [P[-1]]


def stroke(P, w, taper=True):
    """A brush stroke along P."""
    n = len(P)
    L, R = [], []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        q = w * (math.sin(math.pi * (i + 0.3) / (n - 0.4)) ** 0.6 if taper else 1) / 2
        L.append((x + nx * q, y + ny * q))
        R.append((x - nx * q, y - ny * q))
    return L + R[::-1]


def circ(x, y, r, n=60, sy=1.0):
    return [(x + r * math.cos(TAU * i / n), y + r * sy * math.sin(TAU * i / n)) for i in range(n)]


def union(P):
    import pyclipper as pc
    c = pc.Pyclipper()
    for p in P:
        if len(p) > 2 and abs(pc.Area(p)) > 1:
            c.AddPath(p if pc.Orientation(p) else p[::-1], pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


def body(S, P, base, dark, light, w, line="#0B0A0E", layer="Behind", edge=1.0, hi=1.0):
    """A thing sprayed over a mask: darker to the lower right, lighter to the upper left. w: how broad the spray is."""
    P = [sc(p) for p in P]
    if line:
        S.solid(off(P, 0.16 * w), line, layer)
    S.solid(P, base, layer)
    M = S.cover(P)
    k = max(1, int(w * S.k))
    b = S.soft(M, 0.8 * w)
    r = lambda n: np.roll(np.roll(b, n, 0), n, 1)
    S.put(np.clip((b - r(-k)) * 1.5 * edge, 0, 0.9), dark, layer, 0.0013, within=M)
    S.put(np.clip((b - r(k)) * 1.4 * hi, 0, 0.9), light, layer, 0.0013, within=M)
    return M


def ball(S, x, y, r, c, dark, light, layer="Behind", line=None):
    P = [sc(circ(x, y, r, 90))]
    if line:
        S.solid(off(P, 0.05 * r), line, layer)
    S.solid(P, c, layer)
    M = S.cover(P)
    u, v = (S.X - x) / r, (S.Y - y) / r
    S.put(np.clip((0.62 * u + 0.72 * v) * 0.95 + 0.16 * (u * u + v * v), 0, 0.9), dark, layer, 0.0013, within=M)
    S.put(0.92 * np.clip(1.15 - np.hypot(u + 0.38, v + 0.42) / 0.52, 0, 1) ** 1.3, light, layer, 0.0013, within=M)
    return M


def palm(x, y, h, lean, g):
    """A palm: its trunk, and leaves of many narrow blades."""
    at = lambda t: (x + lean * h * t * t, y - h * t)
    a, b = [], []
    for i in range(25):
        t = i / 24
        u, v = at(t)
        w = h * (0.026 * (1 - t) + 0.013) * (1 + 0.14 * (i % 2)) + h * 0.03 * max(0, 0.08 - t) * 6
        a.append((u - w, v))
        b.append((u + w, v))
    P = [sc(a + b[::-1])]
    cx, cy = at(1.0)
    for k in range(9):
        w = -math.pi * 1.16 + math.pi * 1.32 * k / 8 + g.uniform(-0.05, 0.05)
        L = h * g.uniform(0.40, 0.52)
        spine = [(cx + L * t * math.cos(w), cy + L * t * math.sin(w) + 0.52 * L * t * t) for t in np.linspace(0, 1, 27)]
        P.append(sc(stroke(spine, 0.022 * h)))
        for i in range(2, 27):
            t = i / 26
            (u, v), (p, q) = spine[i], spine[i - 1]
            d = math.atan2(v - q, u - p)
            n = 0.215 * L * math.sin(math.pi * min(1, 0.16 + 0.80 * t)) ** 0.7
            for s in (-1, 1):
                e = d + s * 0.85
                tip = (u + n * math.cos(e), v + n * math.sin(e) + 0.34 * n)
                P.append(sc(stroke([(u, v), (u + 0.5 * n * math.cos(e), v + 0.5 * n * math.sin(e) + 0.06 * n), tip], 0.013 * h)))
    for k in range(3):
        P.append(sc(circ(cx + (k - 1) * 0.03 * h, cy + 0.025 * h, 0.022 * h, 14)))
    return union(P)


# ---------------------------------------------------------------- the pictures
def lowrider(S, C, ground, box, g, glow):
    W, H, m = S.doc.width, S.doc.height, S.m
    wide, tall = min(W, 1.78 * H), min(H, W / 1.15)
    u = min(0.086 * wide, 0.118 * tall)
    cx, gy = W / 2, H / 2 + 0.43 * tall
    d = np.hypot((S.X - cx) / (5.1 * u), (S.Y - gy + 0.33 * tall) / (0.40 * tall))
    S.put(0.9 * np.exp(-((d - 0.75) / 0.24) ** 2), C[4], "Behind", ground=ground)
    S.put(0.85 * np.exp(-(((S.X - cx) / (4.9 * u)) ** 4 + ((S.Y - gy) / (0.16 * u)) ** 2)), "#1A1024" if ground != "#121214" else mix(C[3], "#FFFFFF", 0.1), "Behind")
    tilt, px = math.radians(4.2), 3.05                                        # its nose is up

    def T(x, y):
        X, Y = x - px, y + 0.72
        return cx + u * (px + X * math.cos(tilt) - Y * math.sin(tilt)), gy + u * (-0.72 + X * math.sin(tilt) + Y * math.cos(tilt))
    TT = lambda P: [T(*p) for p in P]
    solid = lambda P, c: S.solid([sc(P)], c, "Behind")
    arch = lambda x, r=0.80: [(x + r * math.cos(a), -0.66 - r * math.sin(a)) for a in np.linspace(0, math.pi, 22)]
    top = smooth([(-4.98, -0.75), (-5.06, -1.15), (-4.95, -1.55), (-4.3, -1.72), (-3, -1.80), (-1.75, -1.86)], 8, False)
    roof = smooth([(-1.75, -1.86), (-1.25, -2.30), (-0.78, -2.68), (0.3, -2.80), (1.45, -2.72), (2.1, -2.25), (2.75, -1.90)], 8, False)
    tail = smooth([(2.75, -1.90), (3.8, -1.84), (4.9, -1.80), (5.12, -1.60), (4.98, -1.1), (5.0, -0.70), (4.7, -0.48)], 8, False)
    shell = top + roof + tail + [(3.87, -0.46)] + arch(3.05) + [(2.23, -0.46), (-2.28, -0.46)] + arch(-3.1) + [(-3.92, -0.5), (-4.7, -0.55)]
    solid(TT([(-3.95, -1.45), (3.9, -1.45), (3.9, -0.5), (-3.95, -0.5)]), "#08060C")
    wheels = []
    for x in (-3.1, 3.05):                                                    # wire wheels of gold, white walls
        X, Y = T(x, -0.66) if x < 0 else (cx + u * x, gy - 0.72 * u)
        Y += 0.10 * u if x < 0 else 0
        wheels.append((X, Y))
        for r, c in ((0.72, "#08080B"), (0.69, "#1E1C22"), (0.60, "#FFFFFF"), (0.50, "#101014"), (0.47, "#8A5206"), (0.455, "#FFD25A"), (0.41, "#3A2004")):
            solid(circ(X, Y, r * u), c)
        for k in range(44):
            a = TAU * k / 44
            b = a + (0.38 if k % 2 else -0.38)
            solid(stroke([(X + 0.42 * u * math.cos(a), Y + 0.42 * u * math.sin(a)), (X + 0.10 * u * math.cos(b), Y + 0.10 * u * math.sin(b))], 0.019 * u, False), "#FFE08A" if k % 3 else "#C8861A")
        for r, c in ((0.135, "#7A4A08"), (0.115, "#FFC83A"), (0.06, "#FFF4C0")):
            solid(circ(X, Y, r * u), c)
    deep = mix(C[2], "#08001A", 0.75)
    M = body(S, [TT(shell)], C[2], deep, mix(C[1], "#FFFFFF", 0.15), 0.16 * u)
    y = (S.Y - gy) / u - (S.X - cx - px * u) / u * math.tan(tilt)
    for a, at, w, c in ((0.88, -1.60, 0.10, mix(C[0], "#FFFFFF", 0.6)), (0.80, -0.72, 0.16, deep), (0.60, -1.20, 0.10, C[1]), (0.55, -1.42, 0.05, deep)):
        S.put(a * np.exp(-((y - at) / w) ** 2), c, "Behind", 0.0011, within=M)
    for w, at in (([(-1.38, -1.90), (-0.70, -2.56), (0.28, -2.67), (0.28, -1.93)], 2.6), ([(0.42, -1.93), (0.42, -2.67), (1.38, -2.60), (1.90, -2.20), (2.25, -1.93)], 0.9)):
        q = [sc(TT(w))]
        S.solid(off(q, 0.045 * u), "#5A6270", "Behind")
        S.solid(off(q, 0.032 * u), "#F4F7FA", "Behind")
        S.solid(q, "#15182A", "Behind")
        N = S.cover(q)
        S.put(np.clip(0.95 * np.exp(-((y + 2.0) / 0.22) ** 2), 0, 0.9), "#58C8F0", "Behind", 0.0011, within=N)
        S.put(0.9 * np.exp(-(((S.X - cx) / u * 0.8 + y + at) / 0.13) ** 2), "#FFFFFF", "Behind", 0.0011, within=N)
    for P, w, c in (([(-4.9, -1.06), (4.95, -1.02)], 0.10, "#4A5262"), ([(-4.9, -1.075), (4.95, -1.035)], 0.065, "#FFFFFF"), ([(-4.9, -1.045), (4.95, -1.005)], 0.022, "#8A93A4"), ([(-2.25, -0.56), (2.2, -0.54)], 0.15, "#4A5262"),
                    ([(-2.22, -0.58), (2.17, -0.56)], 0.10, "#F4F7FA"), ([(-2.22, -0.54), (2.17, -0.52)], 0.035, "#7A8496"), ([(0.35, -1.9), (0.36, -0.62)], 0.022, "#0B0A0E"), ([(-1.55, -1.86), (-1.5, -0.62)], 0.022, "#0B0A0E"), ([(0.05, -1.52), (0.27, -1.52)], 0.05, "#FFFFFF"),
                    ([(-4.6, -1.30), (-1.7, -1.34), (2.6, -1.30), (4.7, -1.34)], 0.018, mix(C[0], "#FFFFFF", 0.7))):
        solid(stroke(TT(P), w * u, False), c)
    for P in ([(-5.20, -1.00), (-4.45, -0.93), (-4.45, -0.64), (-5.14, -0.70)], [(5.18, -1.00), (4.35, -0.93), (4.35, -0.60), (5.14, -0.68)]):
        q = [sc(TT(smooth(P, 5)))]
        S.solid(off(q, 0.02 * u), "#0B0A0E", "Behind")
        S.solid(q, "#E8EDF3", "Behind")
        N = S.cover(q)
        S.put(0.95 * np.exp(-((y + 0.80) / 0.045) ** 2), "#141824", "Behind", 0.0010, within=N)
        S.put(0.80 * np.exp(-((y + 0.69) / 0.05) ** 2), "#B8906A", "Behind", 0.0010, within=N)
    ball(S, *T(-4.86, -1.36), 0.17 * u, "#FFF2B0", "#C89A30", "#FFFFFF", line="#3A4250")
    solid(TT([(4.74, -1.62), (5.02, -1.60), (4.96, -1.25), (4.78, -1.25)]), "#FF2A3A")
    for x, y_ in (T(-4.86, -1.36), (wheels[0][0] - 0.3 * u, wheels[0][1] - 0.3 * u), T(4.9, -0.95)):
        S.flash(x, y_, 0.42 * u, "#FFFFFF", "#FFFFFF", 0.2)


def flames(S, C, ground, box, g, glow):
    W, H, m = S.doc.width, S.doc.height, S.m
    x0, y0, x1, y1 = box
    P, n, foot = [], 40, H + 0.10 * m
    reach = max(0.95 * m, foot - y0 + 0.16 * m)
    many = max(6, round(W / m * 9))
    for row in (0, 1):
        for i in range(many + 1):
            X = W * (i + 0.5 * row) / many
            L = ((0.74 if i % 2 else 0.96) - 0.24 * row + 0.06 * g.random()) * reach
            ph, way = g.uniform(-0.5, 0.5) + (i % 2) * 1.6, 1 if i % 2 else -1
            a, b = [], []
            for k in range(n + 1):
                q = k / n
                x = X + 0.055 * m * q ** 0.7 * math.sin(6.2 * q + ph) + 0.05 * m * q * q * way
                e = 0.112 * m * (1 - q) ** 0.72 * (1 + 0.30 * math.sin(5.5 * q + 0.6))
                a.append((x - e, foot - L * q))
                b.append((x + e, foot - L * q))
            P.append(sc(a + b[::-1]))
    for i in range(8):                                                        # sparks that came loose
        x, y = W * g.uniform(0.06, 0.94), foot - reach * g.uniform(0.72, 0.98)
        r = 0.014 * m * g.uniform(0.7, 1.3)
        P.append(sc([(x + r * math.sin(a) * (1 - 0.5 * max(0, math.cos(a))), y - r * 1.5 * math.cos(a)) for a in np.linspace(0, TAU, 24, False)]))
    U = union(P)
    S.put(S.soft(S.cover(off(U, 0.02 * m)), 0.022 * m) * 0.9, "#C0141A" if ground != "#121214" else "#FF3A1A", "Behind", ground=ground)
    M = S.cover(U)
    S.solid(U, "#E8281A", "Behind")
    low = np.clip(1 - (foot - S.Y) / reach, 0.05, 1) ** 0.6
    for o, c in ((0.008, "#FF6A14"), (0.018, "#FFA41E"), (0.030, "#FFD83A"), (0.046, "#FFF6B0")):
        S.put(S.soft(S.cover(off(U, -o * m)), 0.008 * m) * np.clip(low * 1.25, 0, 1), c, "Behind", 0.0012, within=M)
    S.solid(_clip(off(U, 0.0035 * m), off(U, -0.0015 * m), SUB), "#2A48E0", "Behind")


def rose(S, x, y, r, c, g, layer="Glow"):
    dark, light = mix(c, "#1A0006", 0.80), mix(c, "#FFFFFF", 0.60)
    for i in range(3):
        a = g.uniform(0, 1) + TAU * i / 3
        t = [(x + (0.7 + 1.30 * q) * r * math.cos(a), y + (0.7 + 1.30 * q) * r * math.sin(a)) for q in np.linspace(0, 1, 14)]
        body(S, [stroke(t, 0.72 * r)], "#1E9A4A", "#03240F", "#9AF0A0", 0.10 * r, layer=layer)
        S.solid([sc(stroke(t, 0.03 * r))], "#03240F", layer)
        for k in range(3, 11, 2):
            for s in (-1, 1):
                p = t[k]
                S.solid([sc(stroke([p, (p[0] + 0.24 * r * math.cos(a + s * 0.8), p[1] + 0.24 * r * math.sin(a + s * 0.8))], 0.018 * r))], "#03240F", layer)
    d = np.hypot(S.X - x, S.Y - y) / r
    for ring, (n, R, w) in enumerate(((6, 1.0, 0.62), (5, 0.76, 0.52), (4, 0.53, 0.42), (3, 0.31, 0.30))):
        for i in range(n):
            a = TAU * (i + 0.5 * ring) / n + 0.3 + 0.1 * g.random()
            px, py = x + (R - 0.55 * w) * 0.9 * r * math.cos(a), y + (R - 0.55 * w) * 0.9 * r * math.sin(a)
            p = []
            for b in np.linspace(0, TAU, 40, False):
                u, v = 1.15 * math.cos(b), 0.86 * math.sin(b) * (1 + 0.12 * math.cos(3 * b))
                p.append((px + w * r * (-u * math.sin(a) + v * math.cos(a)), py + w * r * (u * math.cos(a) + v * math.sin(a))))
            Q = [sc(p)]
            S.solid(off(Q, 0.022 * r), mix(c, "#100004", 0.88), layer)
            S.solid(Q, c, layer)
            M = S.cover(Q)
            S.put(np.clip((R * 0.90 - d) * 2.3 / w, 0, 0.94), dark, layer, 0.0011, within=M)
            S.put(np.clip(1 - np.abs(d - R * 0.99) / 0.085, 0, 1) * 0.85, light, layer, 0.0011, within=M)
    S.solid([sc(stroke([(x + 0.17 * r * q * math.cos(9 * q), y + 0.17 * r * q * math.sin(9 * q)) for q in np.linspace(0.1, 1, 30)], 0.05 * r))], mix(c, "#100004", 0.9), layer)


def roses(S, C, ground, box, g, glow):
    from .airbrush import _behind
    W, H, m = S.doc.width, S.doc.height, S.m
    x0, y0, x1, y1 = box
    _behind(S, "splash", C, ground, box, g, glow)
    c = "#E8143A" if S.rose is None else S.rose
    w = x1 - x0
    for x, y, r in ((x0 - 0.06 * m, y1 + 0.0 * m, 0.13), (x0 + 0.17 * m, y1 + 0.085 * m, 0.085), (x1 + 0.03 * m, y0 + 0.02 * m, 0.13), (x1 - 0.22 * m, y0 - 0.06 * m, 0.082)):
        r *= m * min(1.0, 0.45 + 0.5 * w / m)
        rose(S, min(max(x, 1.25 * r), W - 1.25 * r), min(max(y, 1.25 * r), H - 1.25 * r), r, c, g)


def wings(S, C, ground, box, g, glow):
    W, H, m = S.doc.width, S.doc.height, S.m
    cx, cy, rx = W / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) / 2
    d = np.hypot((S.X - cx) / (0.70 * m), (S.Y - cy) / (0.46 * m))
    S.put(np.clip(1.1 - d, 0, 1) ** 1.3 * 0.95, C[4], "Behind", ground=ground)
    k = min(1.0, (W / 2 - 0.02 * m - 0.30 * rx) / (0.62 * m))
    for s in (-1, 1):
        for row, (n, L0, w, out) in enumerate(((11, 0.60, 0.085, 0.0), (9, 0.40, 0.075, 0.02), (7, 0.24, 0.065, 0.03))):
            for i in range(n):
                t = i / (n - 1)
                a = math.radians(-62 + 112 * t)
                L = 0.74 * k * m * L0 * (1 - 0.42 * t) * (1.12 if row == 0 else 1)
                bx, by = cx + s * (0.30 * rx + k * (0.24 * (1 - t) + out) * m), cy - (0.13 - 0.30 * t) * k * m
                mid = [(bx + s * L * q * math.cos(a * (1 - 0.15 * q)), by + L * q * math.sin(a + 0.35 * q)) for q in np.linspace(0, 1, 18)]
                body(S, [stroke(mid, k * m * w)], "#EAF2FF", "#5A78C0", "#FFFFFF", 0.016 * k * m, "#2A3A7A", hi=0.8)
                S.solid([sc(stroke(mid, 0.004 * m))], "#8AA4DC", "Behind")
    hy = max(0.07 * m, box[1] - 0.09 * m)
    ring = _clip([sc(circ(cx, hy, 0.15 * m, 70, 0.30))], [sc(circ(cx, hy, 0.115 * m, 70, 0.24))], SUB)
    S.put(S.soft(S.cover(off(ring, 0.012 * m)), 0.02 * m), "#FFB82A", "Behind")
    S.solid(ring, "#FFE27A", "Behind")
    S.solid(_clip(ring, [[(a - int(0.006 * m * SC), b - int(0.007 * m * SC)) for a, b in q] for q in ring], AND), "#FFF8D8", "Behind")


def space(S, C, ground, box, g, glow):
    from .bling import _noise
    W, H, m = S.doc.width, S.doc.height, S.m
    dark = ground == "#121214"
    if not dark:                                                              # a window into it
        P = [sc(blob(W, H, 0.462, 0.455))]
        S.put(S.soft(S.cover(off(P, 0.012 * m)), 0.016 * m), C[3], "Behind")
        S.solid(P, "#120C24", "Behind")
        M = S.cover(P)
    else:
        M = None
    N, N2 = np.clip(_noise(S.g, S.h, S.w, S.w / 5), 0, 1), np.clip(_noise(S.g, S.h, S.w, S.w / 11), 0, 1)
    t = (S.Y / H - 0.5) + (S.X / W - 0.5) * 0.55
    for c, k, o in (("#3A1AA0", 0.0, 0.34), ("#C0289A", -0.06, 0.20), ("#1E9AE0", 0.13, 0.15), ("#FFB0E0", -0.02, 0.08)):
        S.put(np.clip(np.exp(-((t - k + 0.35 * (N - 0.5)) / o) ** 2) * (0.25 + 1.2 * N2 ** 1.5), 0, 0.92), c, "Behind", 0.0022, within=M)
    stars = {}
    for _ in range(420):
        r, x, y = m * 0.0011 * (1 + 3 * g.random() ** 4), g.uniform(0.05, 0.95) * W, g.uniform(0.07, 0.93) * H
        stars.setdefault(g.choice(["#FFFFFF", "#FFFFFF", "#BFE0FF", "#FFD8F0"]), []).append(sc(circ(x, y, r, 8)))
    for c, L in stars.items():
        S.solid(L, c, "Behind")

    def planet(x, y, r, c, d, light, ring=None):
        def half(p):
            E = lambda q: [(x + r * q * (0.94 * math.cos(a) + 0.095 * math.sin(a)), y + r * q * (-0.34 * math.cos(a) + 0.263 * math.sin(a))) for a in (np.linspace(math.pi, TAU, 50) if p == 0 else np.linspace(0, math.pi, 50))]
            for a, b, cc in ((1.95, 1.72, ring), (1.66, 1.42, mix(ring, "#FFFFFF", 0.4))):
                S.solid([sc(E(a) + E(b)[::-1])], cc, "Behind")
        if ring:
            half(0)
        S.put(np.clip(1.25 - np.hypot(S.X - x, S.Y - y) / r / 1.15, 0, 1) ** 0.8 * 0.7, light, "Behind")
        Q = ball(S, x, y, r, c, d, light)
        S.put(0.45 * np.clip(np.sin((S.Y - y) / r * 9 + 1.2 * np.sin((S.X - x) / r * 2)), 0, 1) ** 2, d, "Behind", 0.0012, within=Q)
        if ring:
            half(1)
    q = 0.0 if dark else 0.035
    planet((0.87 - q) * W, (0.20 + q) * H, 0.105 * m, "#FF8A3A", "#7A1450", "#FFE49A", "#F0B8FF")
    planet((0.11 + q) * W, (0.80 - q) * H, 0.135 * m, "#2AA8E8", "#0A1A6A", "#C8FAFF")
    planet((0.17 + q) * W, (0.17 + q) * H, 0.05 * m, "#E85AC0", "#4A0A6A", "#FFD0F4")
    for i in range(3):
        S.flash(g.uniform(0.28, 0.72) * W, (0.10 if i % 2 else 0.90) * H, 0.06 * m, "#FFFFFF", "#FFFFFF", 0)


def blob(W, H, a, b):
    """A page with soft corners, cut by hand."""
    return [(W / 2 + a * W * math.copysign(abs(math.cos(t)) ** 0.55, math.cos(t)) * (1 + 0.012 * math.sin(9 * t)), H / 2 + b * H * math.copysign(abs(math.sin(t)) ** 0.55, math.sin(t)) * (1 + 0.02 * math.sin(7 * t + 1))) for t in np.linspace(0, TAU, 160, False)]


def shapes(S, C, ground, box, g, glow):
    W, H, m = S.doc.width, S.doc.height, S.m
    cx, cy = W / 2, H / 2
    q = 0.05 * m
    wide, tall = min(W, 1.78 * H), min(H, W / 1.15)
    A, B_ = int(0.46 * wide / q) + 1, int(0.44 * tall / q) + 1
    R = [sc([(cx + (i + a) * q - (j + b) * q * 0.35, cy + (j + b) * q) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]) for i in range(-A, A) for j in range(-B_, B_) if (i + j) % 2 == 0]
    f = np.clip(1.35 - np.hypot((S.X - cx) / (0.40 * wide), (S.Y - cy) / (0.44 * tall)) * 1.1, 0, 1)
    S.put(S.cover(R) * np.clip(f * 1.6, 0, 1), C[3], "Behind", 0.0014)
    hues = ["#FFE02A", "#FF4AA8", "#22D0C8", "#FF8A2A"]
    for (x, y, k), c in zip(((-0.40, -0.31, "t"), (0.42, 0.29, "c"), (-0.395, 0.32, "z"), (0.40, -0.30, "q")), hues):
        X, Y, r = cx + x * wide, cy + y * tall, 0.085 * m
        if k == "c":
            S.solid([sc(circ(X + 0.016 * m, Y + 0.020 * m, 1.03 * r))], "#0B0A0E", "Behind")
            ball(S, X, Y, r, c, mix(c, "#300040", 0.6), "#FFFFFF", line="#0B0A0E")
            continue
        P = {"t": [(X + r * math.sin(TAU * i / 3 + 0.3), Y - r * math.cos(TAU * i / 3 + 0.3)) for i in range(3)], "q": [(X + r * 1.15 * math.cos(TAU * i / 4 + 1), Y + r * 1.15 * math.sin(TAU * i / 4 + 1)) for i in range(4)],
             "z": stroke([(X - 1.2 * r + 0.56 * r * i, Y + (0.48 if i % 2 else -0.48) * r) for i in range(6)], 0.36 * r, False)}[k]
        S.solid([[(a + int(0.018 * m * SC), b + int(0.022 * m * SC)) for a, b in sc(P)]], "#0B0A0E", "Behind")
        body(S, [P], c, mix(c, "#300040", 0.55), "#FFFFFF", 0.03 * m)
    for i in range(30):
        x, y = cx + g.uniform(-0.46, 0.46) * wide, cy + (g.uniform(0.37, 0.46)) * g.choice([-1, 1]) * tall
        a = g.uniform(0, TAU)
        S.solid([sc(stroke([(x, y), (x + 0.03 * m * math.cos(a), y + 0.03 * m * math.sin(a))], 0.007 * m, False))], g.choice(["#FF4AA8", "#22D0C8", "#FFC01A", "#7A3AF0"]), "Behind")


def shore(S, C, ground, box, g, glow):
    from .airbrush import _bands
    from .bling import _noise
    W, H, m = S.doc.width, S.doc.height, S.m
    P, hz, cx = [sc(blob(W, H, 0.465, 0.46))], 0.66 * H, W / 2
    S.put(S.soft(S.cover(off(P, 0.012 * m)), 0.016 * m), "#FF5A8A", "Behind")
    part = lambda a, b: _clip(P, [sc([(0, a), (W, a), (W, b), (0, b)])], AND)
    _bands(S, part(0, hz), [(0, "#3A1E9A"), (0.35, "#C02AA0"), (0.62, "#FF5A5A"), (0.84, "#FFB03A"), (1, "#FFF09A")], 0, hz, 70, "Behind")
    _bands(S, part(hz, H), [(0, "#FFD08A"), (0.12, "#E0608A"), (0.4, "#4A4AC0"), (1, "#0E1E6A")], hz, H, 50, "Behind")
    M = S.cover(P)
    S.put(np.clip(1.5 - np.hypot(S.X - cx, S.Y - hz) / (0.30 * m), 0, 1) ** 1.5 * 0.8, "#FFE88A", "Behind", within=M)
    S.solid(_clip([sc(circ(cx, hz, 0.23 * m))], part(0, hz), AND), "#FFFBE0", "Behind")
    N = np.clip(_noise(S.g, S.h, S.w, S.w / 16), 0, 1)
    S.put(0.75 * np.clip((N - 0.52) * 6, 0, 1) * np.exp(-((S.Y - 0.20 * H) / (0.11 * H)) ** 2), "#FFB0D0", "Behind", 0.0014, within=M)
    by = {}
    for _ in range(90):                                                       # light on the water
        s = 0.02 + 0.9 * g.random() ** 1.5
        y, x, w = hz + (H - hz) * s, cx + g.gauss(0, 0.07 * W + 0.2 * W * s), 0.026 * m * (1 + 3 * s)
        by.setdefault(g.choice(["#FFF2B0", "#FFC0A0", "#FFFFFF"]), []).append(sc(stroke([(x + w * q, y + 0.0015 * m * math.sin(5 * q)) for q in np.linspace(-1, 1, 9)], 0.0055 * m * (1 + 1.5 * s))))
    for c, L in by.items():
        S.solid(_clip(union(L), P, AND), c, "Behind")
    h = min(0.66 * H, 0.72 * m)
    for s in (-1, 1):
        S.solid(_clip(palm(cx + s * 0.385 * W, 0.97 * H, h * (1.0 if s < 0 else 0.9), -0.13 * s, g), P, AND), "#120A2A", "Behind")


def heart_(x, y, r, turn=0.0, n=90):
    c, s = math.cos(turn), math.sin(turn)
    P = [(0.0605 * 16 * math.sin(a) ** 3, -0.0605 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) - 0.16) for a in (TAU * i / n for i in range(n))]
    return [(x + r * (u * c - v * s), y + r * (u * s + v * c)) for u, v in P]


def glossy(S, x, y, r, turn, c, layer="Behind"):
    """A heart like a balloon: dark at its edge, a broad light at the upper left and a thin one at the lower right."""
    dark = mix(c, "#1A0010", 0.72)
    Q = [sc(heart_(x, y, r, turn))]
    S.solid(off(Q, 0.045 * r), "#0B0A0E", layer)
    S.solid(off(Q, 0.022 * r), "#FFFFFF", layer)
    S.solid(Q, c, layer)
    M = S.cover(Q)
    b = S.soft(M, 0.16 * r)
    S.put(np.clip(1.55 - 1.75 * b, 0, 0.9) * np.clip(0.55 + 0.45 * ((S.X - x) + (S.Y - y)) / r, 0.25, 1), dark, layer, 0.0013, within=M)
    u, v = (S.X - x) / r, (S.Y - y) / r
    co, si = math.cos(turn), math.sin(turn)
    u, v = u * co + v * si, v * co - u * si
    S.put(0.55 * np.clip(1.1 - np.hypot(u + 0.36, v + 0.30) / 0.62, 0, 1), mix(c, "#FFFFFF", 0.55), layer, 0.0013, within=M)
    S.put(np.clip(1.5 - np.hypot((u + 0.50) / 0.20, (v + 0.46) / 0.13), 0, 0.96), "#FFFFFF", layer, 0.0012, within=M)
    S.put(0.6 * np.clip(1 - np.abs(b - 0.72) / 0.10, 0, 1) * np.clip((u + v) * 1.6 - 0.5, 0, 1), mix(c, "#FFFFFF", 0.7), layer, 0.0012, within=M)


def hearts(S, C, ground, box, g, glow):
    W, H, m = S.doc.width, S.doc.height, S.m
    x0, y0, x1, y1 = box
    cx, cy, w = W / 2, H / 2, min(W, 1.6 * H)
    r = min(0.25 * w, 0.45 * H)
    d = np.hypot((S.X - cx) / (0.46 * w), (S.Y - cy) / (1.28 * r))
    S.put(np.clip(1.15 - d, 0, 1) ** 0.9 * 0.85, mix(C[4], ground, 0.15), "Behind", ground=ground)
    a, b = (cx - 0.43 * w, cy + 0.62 * r), (cx + 0.43 * w, cy - 0.78 * r)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    at = lambda t, n=0.0: (a[0] + ux * L * t - uy * n * r, a[1] + uy * L * t + ux * n * r)

    def shaft(t0, t1):
        for q, c in ((0.085, "#0B0A0E"), (0.052, "#C8861A"), (0.018, "#FFE9A0")):
            S.solid([sc(stroke([at(t0), at(t1)], q * r, False))], c, "Behind")
    shaft(0.06, 0.50)
    glossy(S, cx - 0.72 * r, cy - 0.10 * r, r, -0.26, C[2])
    shaft(0.40, 0.56)
    glossy(S, cx + 0.72 * r, cy + 0.02 * r, r * 0.94, 0.26, C[1])
    shaft(0.80, 0.97)
    body(S, [[at(1.06), at(0.945, 0.15), at(0.965), at(0.945, -0.15)]], "#E8EDF3", "#4A5262", "#FFFFFF", 0.05 * r)
    for i in range(4):                                                        # its feathers
        for s in (-1, 1):
            t = 0.012 + 0.030 * i
            body(S, [[at(t + 0.030), at(t - 0.030, s * 0.17), at(t - 0.058, s * 0.17), at(t, 0)]], "#FFFFFF", mix(C[2], "#FFFFFF", 0.3), "#FFFFFF", 0.03 * r)
    for i in range(9):                                                        # small ones that fly off
        t = g.uniform(0, TAU)
        x, y, q = cx + 0.47 * w * math.cos(t) * g.uniform(0.9, 1.02), cy + 0.45 * min(H, W / 1.15) * math.sin(t) * g.uniform(0.86, 1.0), m * g.uniform(0.016, 0.036)
        if math.hypot(x - at(1)[0], y - at(1)[1]) > 0.10 * m and math.hypot(x - a[0], y - a[1]) > 0.10 * m:
            P = [sc(heart_(x, y, q, g.uniform(-0.5, 0.5), 40))]
            S.put(S.soft(S.cover(off(P, 0.004 * m)), 0.006 * m), C[2] if i % 2 else C[1], "Behind", 0.0012)
            S.small((x - 0.34 * q, y - 0.30 * q), 0.20 * q, "#FFFFFF", 0.5)


def sprayed(S, kind, x, y, r, turn, c, c2, fur=False):
    """One of the things of holoart.py, sprayed part by part."""
    from . import holoart
    from .overprint import SC as K
    w = 0.030 * r
    P0 = holoart.outline(kind, x, y, r, turn)
    S.solid(off(P0, 0.050 * r), "#0B0A0E", "Behind")
    S.solid(off(P0, 0.026 * r), "#FFFFFF", "Behind")
    S.solid(off(P0, 0.004 * r), "#0B0A0E", "Behind")
    for rings, what in holoart.parts(kind):
        P = [[(a, b) for a, b in q] for q in holoart._turn(rings, x, y, r, turn)]
        if what == "ink":
            S.solid([sc(q) for q in P], "#120A12", "Behind")
            continue
        col = c if what == "a" else c2
        I = [sc(q) for q in P]
        S.solid(off(I, 0.010 * r), "#0B0A0E", "Behind")
        S.solid(off(I, -0.004 * r), col, "Behind")
        M = S.cover(I)
        wide = max(0.02 * r, min(0.20 * r, 0.62 * holoart._wide(I)))
        b = S.soft(M, 0.75 * wide)
        n = max(1, int(0.9 * wide * S.k))
        rl = lambda k: np.roll(np.roll(b, k, 0), k, 1)
        S.put(np.clip((b - rl(-n)) * 1.25 + 0.55 * np.clip(0.92 - b, 0, 1), 0, 0.88), mix(col, "#1A0010", 0.68), "Behind", 0.0013, within=M)
        S.put(np.clip((b - rl(n)) * 1.05, 0, 0.72), mix(col, "#FFFFFF", 0.62), "Behind", 0.0013, within=M)
        xs, ys = [q[0] for q in P[0]], [q[1] for q in P[0]]
        u, v = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        q = 0.5 * min(max(xs) - min(xs), max(ys) - min(ys))
        if q > 0.07 * r and len(P) == 1 and not fur:                          # the light on it
            S.put(np.clip(1.5 - np.hypot((S.X - u + 0.42 * q) / (0.24 * q), (S.Y - v + 0.46 * q) / (0.15 * q)), 0, 0.96), "#FFFFFF", "Behind", 0.0012, within=M)


def _alone(kind):
    def scene(S, C, ground, box, g, glow):
        W, H, m = S.doc.width, S.doc.height, S.m
        h = min(H, W / 1.15)
        red, other = ("#D40E2E", C[1]) if kind != "teddy" else ("#B8743A", "#F0CC9A")
        r, y = {"teddy": (0.300, -0.175), "lips": (0.455, -0.01), "winged": (0.400, -0.10), "cherries": (0.300, -0.145)}[kind]
        r = min(r * h, 0.40 * W / (1.35 if kind == "winged" else 1.05))
        d = np.hypot((S.X - W / 2) / (1.7 * r), (S.Y - H / 2 - y * h) / (1.35 * r))
        S.put(np.clip(1.15 - d, 0, 1) ** 0.9 * 0.85, mix(C[4], ground, 0.10), "Behind", ground=ground)
        for i in range(10):
            t = g.uniform(0, TAU)
            a, b, q = W / 2 + 0.47 * min(W, 1.6 * H) * math.cos(t) * g.uniform(0.88, 1.0), H / 2 + 0.45 * h * math.sin(t) * g.uniform(0.86, 1.0), m * g.uniform(0.014, 0.034)
            P = [sc(heart_(a, b, q, g.uniform(-0.5, 0.5), 40))]
            S.put(S.soft(S.cover(off(P, 0.004 * m)), 0.006 * m), C[2] if i % 2 else C[1], "Behind", 0.0012)
        sprayed(S, kind, W / 2, H / 2 + y * h, r, 0.0, red, other if kind != "cherries" else "#2E9A46", kind == "teddy")
        if kind == "teddy":                                                   # a bow for her ear
            sprayed(S, "bow", W / 2 + 0.62 * r, H / 2 + y * h - 0.70 * r, 0.34 * r, 0.42, C[2], C[1])
    return scene


def locket(S, C, ground, box, g, glow):
    from .airbrush import _behind
    W, H, m = S.doc.width, S.doc.height, S.m
    x0, y0, x1, y1 = box
    _behind(S, "splash", C, ground, box, g, glow)
    r = 0.20 * min(H, W / 1.15)
    sprayed(S, "lock", max(1.15 * r, x0 - 0.01 * W), min(H - 1.30 * r, y1 - 0.10 * r), r, -0.16, "#D40E2E", "#F0B43A")
    sprayed(S, "key", min(W - 1.05 * r, x1 + 0.02 * W), max(1.35 * r, y0 + 0.15 * r), r, 0.10, "#F0B43A", "#F0B43A")


DRAW = {"teddy": _alone("teddy"), "lips": _alone("lips"), "winged": _alone("winged"), "cherries": _alone("cherries"), "locket": locket, "hearts": hearts, "lowrider": lowrider, "flames": flames, "roses": roses, "wings": wings, "space": space, "shapes": shapes, "shore": shore}
