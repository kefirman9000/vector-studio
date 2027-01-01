"""Glitter graphics, the gangster kind: iced out numbers on a plate of gold, money that rains, a lowrider that hops, a grill that blinks, dice, crowns and spinning rims. As in
glitter.py all of it is three frames of a few hundred points. (params.word: a / starts a new line)"""
import math
import random

import numpy as np

from . import gifkit as K
from . import glitter as G
from .glitter import _dial, _lines, _p, _pick, _roll, back, box, edge, flashes, paint, picture, text

TAU = math.tau
SAY = [q.strip() for q in """BIG MONEY, PAID IN FULL, ICED OUT, HUSTLE HARD, BALLIN OUT, CA$H MONEY MOOD, STAY FLY, BOSS, KING OF THE BLOCK, ALL ABOUT THE $$$, SO GANGSTA, MONEY TALKS, PIMP MY PAGE, TRUNK RATTLE, SOUTHSIDE, WESTSIDE,
EASTSIDE, NORTHSIDE, GRILLZ, LOW N SLOW, SHAWTY, RIDIN CLEAN, DIAMOND CUTZ, HOOD FAMOUS, REAL RECOGNIZE REAL, BLING BLING, MO MONEY, HATERS WELCOME, TOO FLY, CANDY PAINT, THUG LUV, GHETTO FABULOUS,
OFF THE CHAIN, CRUNK, GET CRUNK, HOLLA, WHATS REALLY GOOD, WHAT IT DO, PLAYA, PLAYA 4 LIFE, MACK DADDY, BIG BALLER, SHOT CALLER, RIDE OR DIE, HOMIES, MY HOMIES, HOMEGIRL, 24 INCH RIMS, SPINNERS, DUBS, WHIP GAME,
TRILL, TRILL LIVIN, G CODE, OG, YOUNG N PAID, GOLD CHAIN, ICY, STAY ICY, FROSTED, CARATS, PLATINUM, GONE PLATINUM, MIXTAPE, MIXTAPE KING, STREET TEAM, HOT OFF THE BLOCK, BLOCK PARTY, TALL TEE,
FITTED CAP, FRESH KICKS, FRESH 2 DEF, FRESH, BUMPIN, BASS HEAVY, SUBWOOFER, CHOPPED N SCREWED, SLAB LIFE, 3 WHEEL MOTION, SWITCHES, CHEDDAR, STACKS, STACK PAPER, CHASIN PAPER, MAKE IT RAIN, DOLLA DOLLA,
CA$H ONLY, VIP, ROPED OFF, BOTTLE SERVICE, HATE ON IT, HATERS GONNA H8, BRUSH IT OFF, NO LOVE LOST, RESPECT, LOYALTY, FAMILY FIRST, MY HOOD, REP UR CITY, 404, 713, 901, 305, 504, GET RICH OR NAP TRYIN""".split(",")]
OPTIONS = ((("gang_iced", "gang_plate", "gang_cash", "gang_crown", "gang_ride", "gang_grill", "gang_dice", "gang_spin", "gang_wall", "gang_fire"), G.OPTIONS[0][1]),)
GOLDS = ["gold", "gold", "gold", "silver", "silver"]


def gang_plate(o, rng):
    """Numbers and names of diamond static on polished metal."""
    a, b, fill = _roll(rng, ["silver", "silver", "silver", "gold", "blue", "red", "hot"], ["noise", "noise", "pave", "pave", "glitter"])
    plate = b if b in ("gold", "silver") else "gold" if a != "gold" else "silver"
    back(o, _pick("gl_back", rng.choice(["metal"] * 4 + ["black"])), plate, rng)
    L = _lines(rng, [q for q in SAY if 1 < len(q.split()) < 4], 2)
    w, h = o.w, o.h
    font = _pick("gl_font", rng.choice(["montserrat_bold", "montserrat_bold", "arvo", "abril", "bebas"]))
    first, rest = (L[0], " ".join(L[1:])) if len(L) > 1 else (L[0], "")
    bx = (0.07 * w, 0.09 * h, 0.93 * w, (0.66 if rest else 0.91) * h)
    S = K.line(w, h, first, font, bx, 0.045 + 0.03 * (_dial("lt_weight", 0.3, 3.5) - 1))[0]
    A = np.any(S, 0) if S else np.zeros((h, w), bool)
    D = np.roll(np.roll(K.grow(A, 3), 3, 0), 3, 1)                            # its shadow
    o.fill(None, "#000000", np.clip(K.blur(D.astype(float), 2), 0, 1) * 0.6)
    how = _pick("gl_edge", "plate")
    if how == "plate":
        q = K.grow(A, 3 * o.size)
        o.fill(q, K.RAMPS[plate][1])
        o.bevel(q, 3, 0.9)
        o.fill(K.grow(A, 1), K.RAMPS[plate][0])
    else:
        edge(o, A, how, a)
    paint(o, A, fill, a)
    if rest:
        T = K.line(w, h, rest, font, (0.07 * w, 0.72 * h, 0.93 * w, 0.92 * h), 0.03)[0]
        B = np.any(T, 0) if T else np.zeros((h, w), bool)
        o.fill(K.grow(B, 2 * o.size), K.RAMPS[plate][0])
        v = 0.5 + 0.5 * np.sin(o.Y / h * 26 + o.X / w * 5 + 0.8 * o.f)
        C = np.array([K.rgb(c) for c in K.RAMPS[plate]])
        o.fill(B, C[1] + (C[5] - C[1]) * np.clip(v, 0, 1)[..., None] ** 1.5)
        o.bevel(B, 2, 0.8)
        o.twinkles(B, 10, (2, 8), tilt=0.5)
    o.twinkles(A, 12, (4, 16), tilt=0.5)
    flashes(o, K.grow(A, 3), rng, 2)
    return " ".join(L), "Diamond Letters on a Metal Plate", ["diamonds", "gold", "hip hop"]


def _dollar(w, h, x, y, tall, turn=0.0):
    P, wd = K.glyphs("$", "chewy", 0.0)
    c, s = math.cos(turn) * tall, math.sin(turn) * tall
    return K.mask(w, h, [[(x + (u - wd / 2) * c - (v - 0.5) * s, y + (u - wd / 2) * s + (v - 0.5) * c) for u, v in r] for g in P for r in g])


def gang_cash(o, rng):
    """Money comes down, a word of gold glitter in front of it."""
    a, b, fill = _roll(rng, ["gold", "gold", "silver", "lime", "red"], ["pave", "pave", "glitter", "halves"])
    back(o, _pick("gl_back", "cash"), b, rng)
    L = _lines(rng, SAY, 3)
    A, out = text(o, L, box(o, 0.84, 0.66), _pick("gl_font", rng.choice(["tag", "tag", "pirate", "blackletter", "rocker", "shrikhand"])), [(fill, a)], _pick("gl_edge", rng.choice(["iced", "iced", "stones", "triple"]) if a != "gold" else rng.choice(["icedsilver", "stones", "triple"])), rng, gap=0.12)
    for s in (-1, 1):
        M = _dollar(o.w, o.h, o.w * (0.5 + s * 0.43), o.h * 0.80, 0.30 * o.h, 0.2 * s)
        edge(o, M, "white", a)
        paint(o, M, "glitter", "lime" if a != "lime" else "gold")
        o.twinkles(M, 5, (2, 7))
    o.twinkles(A, 18, (2, 9))
    flashes(o, out, rng, 3)
    return " ".join(L), "Glitter Words in Raining Money", ["money", "dollar", "cash", "rich"]


def gang_crown(o, rng):
    """Old English under a crown, on leopard or smoke."""
    a, b, fill = _roll(rng, ["gold", "gold", "silver", "red", "purple", "blue"], ["pave", "glitter", "pave", "halves"])
    bg = _pick("gl_back", rng.choice(["leopard", "smoke", "black", "glitter"]))
    back(o, bg, rng.choice(["orange", "red", "purple"]) if bg != "smoke" else rng.choice(["red", "blue", "purple"]), rng)
    w, h = o.w, o.h
    L = _lines(rng, [q for q in SAY if len(q) < 14], 2)
    picture(o, _pick("gl_pic", "crown"), w / 2, 0.24 * h, 0.17 * h, "gold" if a != "gold" else "silver", "red", "glitter", "triple")
    A, out = text(o, L, (0.07 * w, 0.44 * h, 0.93 * w, 0.93 * h), _pick("gl_font", rng.choice(["blackletter", "blackletter", "pirate"])), [(fill, a)], _pick("gl_edge", rng.choice(["iced", "iced", "stones", "triple", "neon"])), rng, gap=0.10)
    for s in (-1, 1):
        picture(o, rng.choice(["dice", "diamond", "spade"]), w * (0.5 + s * 0.36), 0.24 * h, 0.11 * h, "red" if s < 0 else "blue", "purple", "flat", "white", 0.2 * s)
    o.twinkles(A, 22, (2, 8))
    flashes(o, out, rng, 3)
    return " ".join(L), "Old English Glitter Letters Under a Crown", ["crown", "king", "old english", "blackletter"]


def _rim(o, x, y, r, c, turn):
    """A wire wheel in a white wall tire: crossed spokes that spin, a knock-off in the middle."""
    D, T = np.hypot(o.X - x, o.Y - y) / r, np.arctan2(o.Y - y, o.X - x)
    C = np.array([K.rgb(k) for k in K.RAMPS[c]])
    o.fill(D < 1.12, "#0A0A0C")
    o.fill((D < 1.08) & (D > 1.02) & (np.cos(T + 2.2) > 0.5), "#4A4A52")       # light on the rubber
    o.fill((D < 0.96) & (D > 0.84), "#F6F6F2")
    o.fill(D < 0.79, C[1])
    o.fill((D < 0.79) & (D > 0.70), C[3] + (C[5] - C[3]) * np.clip(np.cos(2 * T - 0.9), 0, 1)[..., None])
    o.fill(D < 0.69, "#16161A")
    k = np.abs(np.sin(8 * (T - turn) + 1.5 * D)) < 0.34
    l = np.abs(np.sin(8 * (T - turn) - 1.5 * D)) < 0.34
    o.fill((D < 0.69) & l, C[2])
    o.fill((D < 0.69) & k, C[4])
    o.fill(D < 0.27, C[2])
    o.fill((D < 0.24) & (np.cos(2 * T - 1.2) > 0), C[5])
    B = (D < 0.42) & (np.cos(3 * (T - turn)) > 0.80 + 0.35 * D)                # its three blades
    o.fill(K.grow(B, 1) & (D < 0.46), "#1A1206")
    o.fill(B, K.RAMPS["gold" if c != "gold" else "silver"][4])
    o.fill(D < 0.10, "#FFFFFF")


def gang_ride(o, rng):
    """A lowrider hops, its rims spin."""
    a, b, _f = _roll(rng, ["purple", "red", "blue", "lime", "hot", "aqua", "gold"], ["gel"])
    w, h = o.w, o.h
    bg = _pick("gl_back", rng.choice(["fade", "black", "smoke", "cash"]))
    back(o, bg, rng.choice(["purple", "orange", "blue"]), rng)
    if bg in ("fade", "black", "smoke"):                                      # a town behind it, its windows go on and off
        r = random.Random(int(o.s.integers(1 << 30)))
        x = 0
        while x < w:
            d, t = int(r.uniform(0.05, 0.11) * w), int(r.uniform(0.20, 0.46) * h)
            M = (o.X >= x) & (o.X < x + d - 2) & (o.Y > 0.78 * h - t) & (o.Y < 0.80 * h)
            o.fill(M, "#05030C")
            lit = o.s.random((h // 6 + 1, w // 5 + 1))[o.Y.astype(int) // 6, o.X.astype(int) // 5] + 0.25 * np.sin(o.f * 2.1 + o.X // 5)
            o.fill(M & (lit > 0.80) & (o.Y % 6 > 2) & (o.X % 5 > 1) & (o.Y > 0.80 * h - t), "#FFE070")
            x += d
    o.fill(o.Y > 0.79 * h, "#15151B")
    o.fill((o.Y > 0.88 * h) & (o.Y < 0.90 * h) & ((o.X + o.f * 9 * o.size) % (26 * o.size) < 15 * o.size), "#FFE14A")
    z = min(0.405 * w, 0.68 * h)
    up = (0.0, 0.13, 0.05)[o.f % 3] if o.many < 6 else 0.13 * abs(math.sin(TAU * o.f / o.many))
    cx, cy = 0.50 * w, 0.897 * h - 0.335 * z
    tilt = -up * 0.95
    c_, s_ = math.cos(tilt), math.sin(tilt)
    px, py = -0.66, 0.14                                                      # it turns about its rear wheel
    at = lambda u, v: (cx + z * (px + (u - px) * c_ - (v - py) * s_), cy + z * (py + (u - px) * s_ + (v - py) * c_))
    M = lambda P: K.mask(w, h, [[at(u, v) for u, v in P]])
    line = lambda P, t=0.007: M(K._band(P, t))
    col = a if a in K.RAMPS else "purple"
    C = K.RAMPS[col]
    top = rng.choice(["white", "white", "black", col])                        # the roof is often of another colour
    trim = "gold" if b == "gold" else "silver"
    body = [(-1.10, 0.13), (-1.13, 0.02), (-1.15, -0.10), (-1.08, -0.115), (-0.56, -0.125), (0.30, -0.125), (0.66, -0.118), (1.04, -0.095), (1.10, -0.075), (1.115, 0.02), (1.09, 0.13), (1.02, 0.175), (-1.04, 0.175)]
    roof = K._curve([(-0.66, -0.115), (-0.50, -0.31), (-0.42, -0.362), (-0.10, -0.378), (0.03, -0.365), (0.10, -0.31), (0.27, -0.115)], 5)
    glass = [[(-0.465, -0.135), (-0.40, -0.29), (-0.36, -0.325), (-0.175, -0.333), (-0.175, -0.135)], [(-0.145, -0.135), (-0.145, -0.333), (-0.02, -0.325), (0.035, -0.29), (0.175, -0.135)]]
    o.fill(K.mask(w, h, [K._ell(cx, cy + 0.335 * z, 1.12 * z, 0.045 * z)]), "#000000", 0.75)
    B, Q = M(body), M(roof)
    edge(o, B | Q, "white" if bg == "black" else "thin", a)
    o.glow(M([(-0.95, 0.20), (0.95, 0.20), (0.95, 0.24), (-0.95, 0.24)]), C[3], 10 * o.size, 1.0)      # neon under it
    wheels = []
    for u, j in ((-0.66, 0), (0.70, 1)):
        x, y = at(u, 0.14)
        wheels.append((u, x, cy + 0.15 * z + (0.0 if not j else 0.02 * z * (up > 0)), j))
    if top == col:
        o.gel(Q, col)
    else:                                                                     # vinyl, with its grain
        o.fill(Q, "#E9E6DC" if top == "white" else "#1C1C22")
        o.fill(Q & (o.grains(0.0) > 0.72), "#C9C5B8" if top == "white" else "#34343E")
    for q in glass:
        G_ = M(q)
        o.chrome(K.grow(G_, max(1, 1.6 * o.size)) & Q, trim)
        o.fill(G_, "#0A121C")
        o.fill(G_ & (((o.X - at(0, 0)[0]) + 0.6 * (o.Y - at(0, 0)[1])) / z % 0.30 < 0.07), "#47627F")      # the sky in it
    o.fill(line([(0.055, -0.14), (0.02, -0.20)], 0.010) & M(glass[1]), "#E8E8E8")      # the steering wheel
    # -- the paint: light on the shoulder, dark below the crease, flakes
    v = ((o.Y - cy) * c_ - (o.X - cx - z * px) * s_) / z + (py - py * c_)
    G5 = np.array([K.rgb(c) for c in C])
    k = np.interp(v, [-0.13, -0.085, -0.05, -0.02, 0.005, 0.06, 0.18], [3.3, 4.6, 3.4, 2.6, 1.4, 2.5, 0.9])
    k = np.clip(k + 0.35 * (K.BAYER[o.Y.astype(int) % 4, o.X.astype(int) % 4] - 0.5), 0, 4.99)
    n = k.astype(int)
    o.fill(B, G5[n] + (G5[np.minimum(n + 1, 5)] - G5[n]) * (k - n)[..., None])
    second = b if b in K.RAMPS and b not in (col, "silver") else "gold"
    P = [(-1.10, 0.035), (-0.20, 0.022), (0.62, 0.012), (1.02, 0.004), (0.60, 0.055), (-0.20, 0.078), (-1.09, 0.088)]      # a spear of another colour along the side
    o.glitter(M(P) & B, second)
    o.fill((B | Q & (top == col)) & (o.grains(0.3) > 0.90), "#FFFFFF", 0.75)
    for L_ in ([(-1.10, 0.030), (-0.20, 0.017), (0.62, 0.007), (1.03, 0.0)], [(1.03, 0.003), (0.60, 0.060), (-0.20, 0.083), (-1.09, 0.093)], [(-1.04, 0.163), (1.03, 0.163)], [(-1.10, -0.118), (-0.55, -0.128), (0.30, -0.128), (0.66, -0.121), (1.06, -0.097)]):
        o.chrome(line(L_, 0.0095) & K.grow(B, 1), trim)
    dark = C[0]
    for L_ in ([(-0.19, -0.12), (-0.19, 0.155)], [(0.24, -0.12), (0.255, 0.0), (0.215, 0.155)], [(-0.60, -0.12), (-0.58, -0.07), (-1.10, -0.065)], [(0.36, -0.12), (0.37, -0.075), (1.08, -0.045)]):
        o.fill(line(L_, 0.0045) & B, dark)
    o.chrome(line([(-0.15, -0.045), (-0.07, -0.045)], 0.011), trim)
    for L_ in (K._curve([(0.44, -0.095), (0.58, -0.070), (0.72, -0.095), (0.86, -0.066), (1.00, -0.078)], 6), K._curve([(-0.66, -0.090), (-0.80, -0.070), (-0.92, -0.092), (-1.04, -0.076)], 6)):
        o.fill(line(L_, 0.0035) & B, K.RAMPS[second][5])                      # a pinstripe, drawn by hand
    # -- its ends: bumpers, lights, aerial
    for P_, c in (([(1.05, 0.085), (1.155, 0.085), (1.16, 0.155), (1.04, 0.165)], None), ([(-1.165, 0.085), (-1.06, 0.085), (-1.05, 0.165), (-1.165, 0.155)], None), ([(-1.15, -0.085), (-1.085, -0.09), (-1.09, 0.02), (-1.135, 0.02)], "#FF1818"), ([(-1.145, -0.05), (-1.09, -0.05), (-1.09, -0.035), (-1.143, -0.035)], "#FFB0A0")):
        o.chrome(M(P_), trim) if c is None else o.fill(M(P_), c)
    for y_ in (-0.045, 0.030):
        q = M(K._ell(1.085, y_, 0.030, 0.034))
        o.chrome(K.grow(q, 1.5 * o.size), trim)
        o.fill(q, "#FFF8C8")
    x, y = at(1.12, -0.01)
    d = np.clip((o.X - x) / (0.30 * w), 0, 1)
    o.fill((o.X > x) & (np.abs(o.Y - y - (o.X - x) * s_) < (0.03 + 0.28 * d) * z), "#FFF6C0", 0.42 * (1 - d))
    sway = (0.0, -0.05, 0.03)[o.f % 3] if o.many < 6 else 0.05 * math.sin(TAU * o.f / o.many)
    o.fill(line(K._curve([(-0.98, -0.115), (-1.00 + 0.4 * sway, -0.30), (-1.05 + sway, -0.46)], 6), 0.0055), "#DADDE4")
    # -- wheels, in arches; the rear ones half under a skirt
    for u, x, y, j in wheels:
        o.fill((np.hypot(o.X - at(u, 0.15)[0], o.Y - at(u, 0.15)[1]) < 0.235 * z) & B, "#060608")
        if j and up:                                                          # the spring that lifts it
            X0, Y0 = at(u, 0.02)
            q = (np.abs(o.X - x) < 0.035 * z) & (o.Y > Y0) & (o.Y < y)
            o.fill(q, "#101014")
            o.fill(q & ((o.Y + 0.5 * (o.X - x)) % (0.036 * z) < 0.018 * z), "#FFD34A")
        _rim(o, x, y, 0.165 * z, trim, TAU / 8 * (o.f / o.many + 0.15))
    skirt = M(K._curve([(-0.92, -0.01), (-0.66, -0.06), (-0.40, -0.01), (-0.42, 0.075), (-0.90, 0.075)], 5)) & B
    o.fill(skirt, G5[n] + (G5[np.minimum(n + 1, 5)] - G5[n]) * (k - n)[..., None])
    o.glitter(skirt & M(P), second)
    o.chrome(line([(-0.92, 0.078), (-0.40, 0.078)], 0.010), trim)
    if up > 0.08:                                                             # the tail scrapes the road
        g = random.Random(int(o.s.integers(1 << 30)) + o.f)
        x0, y0 = at(-1.06, 0.17)
        for _ in range(26):
            t, l = g.uniform(math.pi * 0.95, math.pi * 1.45), g.uniform(0.02, 0.24) * z
            o.star(x0 + l * math.cos(t), min(cy + 0.32 * z, y0 + 0.04 * z + l * math.sin(t) * 0.7), g.choice([1, 1, 2, 3]) * o.size, g.choice(["#FFE27A", "#FFFFFF", "#FFA02A"]))
    R = Q
    L = _lines(rng, ["LOW N SLOW", "RIDIN CLEAN", "CANDY PAINT", "TRUNK RATTLE", "BOUNCE", "SOUTHSIDE", "TOO FLY", "SUNDAY CRUISE"], 1)
    A, out = text(o, L, (0.07 * w, 0.045 * h, 0.93 * w, 0.33 * h), _pick("gl_font", rng.choice(["blackletter", "tag", "pirate", "lobster"])), [(_pick("gl_fill", "glitter"), "silver" if a != "silver" else "gold")], _pick("gl_edge", rng.choice(["triple", "neon", "white"])), rng, light=False)
    o.twinkles(B | R, 9, (3, 11))
    o.twinkles(A, 14, (1, 6))
    return " ".join(L), "Hopping Lowrider With Spinning Rims", ["lowrider", "car", "hydraulics", "candy paint"]


def gang_grill(o, rng):
    """A smile full of gold and diamonds."""
    a, b, _f = _roll(rng, ["gold", "gold", "silver"], ["glitter"])
    w, h = o.w, o.h
    back(o, _pick("gl_back", rng.choice(["black", "smoke", "leopard", "fade"])), rng.choice(["red", "purple", "hot"]), rng)
    z, cx, cy = min(0.44 * w, 0.60 * h), w / 2, 0.40 * h
    M = lambda P: K.mask(w, h, [[(cx + x * z, cy + y * z) for x, y in P]])
    both = lambda P: P + [(-x, y) for x, y in P[::-1] if x]
    lips = K._curve(both([(0.0, -0.43), (0.13, -0.53), (0.27, -0.55), (0.56, -0.40), (0.84, -0.17), (1.0, -0.03), (0.86, 0.16), (0.60, 0.42), (0.32, 0.57), (0.0, 0.61)]))
    mouth = K._curve(both([(0.0, -0.25), (0.25, -0.285), (0.55, -0.215), (0.80, -0.08), (0.88, -0.02), (0.70, 0.13), (0.42, 0.285), (0.0, 0.34)]))
    A, B = M(lips), M(mouth)
    skin = rng.choice(["red", "hot", "purple", "red"])
    edge(o, A, _pick("gl_edge", "triple"), skin)
    o.gel(A, skin, False)
    u, v = (o.X - cx) / z, (o.Y - cy) / z
    C = K.RAMPS[skin]
    for k in range(-9, 10):                                                   # the folds of the lips
        x0 = k * 0.095
        q = np.abs(u - x0 * (1 + 0.35 * np.abs(v)) - 0.02 * np.sin(9 * v + k)) < 0.0065
        o.fill(A & q & ((v > 0.34 - 0.20 * x0 * x0) | (v < -0.28 + 0.16 * x0 * x0)), C[1], 0.55)
    for x, y, p, q, t in ((-0.27, -0.445, 0.15, 0.035, -0.28), (0.30, -0.44, 0.07, 0.022, 0.40), (-0.20, 0.44, 0.24, 0.045, 0.12), (0.24, 0.45, 0.10, 0.025, -0.14)):      # wet light
        d = 1 - np.hypot(((u - x) * math.cos(t) + (v - y) * math.sin(t)) / p, (-(u - x) * math.sin(t) + (v - y) * math.cos(t)) / q)
        o.fill(A & (d > 0), "#FFFFFF", np.clip(1.8 * d, 0, 0.95))
    o.fill(A & (o.grains(0.3) > 0.94), "#FFFFFF", 0.8)
    o.fill(K.grow(B, 2 * o.size), C[0])
    o.fill(B, "#120308")
    o.fill(B & (np.hypot(u / 0.50, (v - 0.33) / 0.24) < 1), "#7A1428")         # a tongue, far back
    metal = a if a in K.RAMPS else "gold"
    teeth = np.zeros((h, w), bool)
    wide = (0.205, 0.165, 0.160, 0.140, 0.120, 0.10)
    frame = max(1, 1.7 * o.size)
    for low in (True, False):
        for s_ in (-1, 1):
            x = 0.0
            for i, q in enumerate(wide):
                q *= 0.80 if low else 1.0
                bow = 0.16 * (x + q / 2) ** 2
                if low:
                    y0, y1 = 0.075 - 0.9 * bow + 0.01 * (i % 2), 0.37 - 1.6 * bow
                else:
                    y0, y1 = -0.32 + 1.3 * bow, 0.045 - 0.5 * bow - (0.030 if i == 1 else 0) + (0.030 if i == 2 else 0)
                m, e = 0.007, 0.030
                t = y1 if not low else y0
                n = y0 if not low else y1
                f = -1 if not low else 1
                tip = [(x + q - m, n), (x + q - m, t + f * 0.05), (x + q - m - e, t + f * 0.008), (x + q / 2, t - f * (0.030 if i == 2 and not low else 0.0)), (x + m + e, t + f * 0.008), (x + m, t + f * 0.05), (x + m, n)]
                T = M([(s_ * p, r_) for p, r_ in tip]) & B
                x += q
                if T.sum() < 12:
                    continue
                teeth |= T
                o.fill(K.grow(T, 1) & B, "#1A0A02")
                o.gel(T, metal, False)
                o.bevel(T, max(1, round(1.6 * o.size)), 0.85)
                inner = T & ~K.grow(~T, frame)
                kind = (i + low) % 3
                if kind != 1 and inner.sum() > 8:
                    o.fill(inner, K.RAMPS[metal][0])
                    o.pave(inner & ~K.grow(~inner, 1) if o.size > 1.4 else inner, "silver" if kind == 0 else rng.choice(["silver", "silver", "red", "blue"]) if b not in K.RAMPS or b == "gold" else b, max(3, round(3.1 * o.size)))
    o.fill(B & (v < -0.17 + 0.20 * u * u), "#000000", 0.35)                    # the upper lip throws a shadow
    o.twinkles(teeth, 14, (3, 11))
    flashes(o, teeth, rng, 3, 0.20 * h)
    L = _lines(rng, ["GRILLZ", "SMILE RICH", "ICED OUT", "GOLD MOUTH", "DIAMOND SMILE", "BLING BLING"], 1)
    T, _o = text(o, L, (0.10 * w, 0.765 * h, 0.90 * w, 0.93 * h), _pick("gl_font", rng.choice(["blackletter", "tag", "pirate", "rocker"])), [(_pick("gl_fill", "pave"), metal)], "iced" if metal != "gold" else "icedsilver", rng)
    o.twinkles(T, 10, (1, 5))
    return " ".join(L), "Smile With a Gold and Diamond Grill", ["grill", "lips", "teeth", "gold teeth"]


def gang_dice(o, rng):
    """Dice, a spade and dollars that tumble round the word."""
    a, b, fill = _roll(rng, ["red", "gold", "silver", "blue", "lime"], ["pave", "glitter", "halves"])
    w, h = o.w, o.h
    back(o, _pick("gl_back", rng.choice(["checker", "black", "glitter", "metal"])), rng.choice(["red", "gold", "blue", "lime"]), rng)
    L = _lines(rng, SAY, 3)
    wide = w > 1.15 * h
    n = 5 if wide else 3
    other = rng.choice(["spade", "diamond", "crown", "spade"])
    far = 0.345 if h < 1.3 * w else 0.25
    for row, y in ((0, 0.5 - far), (1, 0.5 + far)):                                   # a row above and one below, the dice the largest
        for i in range(n):
            k = (i + row * 2) % 3 if wide else (i + row) % 3
            x = w * (0.10 + 0.80 * i / (n - 1)) if wide else w * (0.16 + 0.68 * i / (n - 1))
            m = min(h, 0.62 * w) if wide else 0.62 * w
            r_ = m * (0.135 if k == 0 else 0.105) * (1.0 if wide else 1.25)
            turn = 0.34 * math.sin(i * 2.3 + row * 1.7) + (0.20 if k == 0 else 0.10) * (o.f % 3 - 1) * (-1) ** (i + row)
            yy = y * h + (0.018 * h * ((o.f + i) % 3 - 1) if k == 0 else 0)
            if k == 1:
                M = _dollar(w, h, x, yy, 2.1 * r_, turn)
                edge(o, M, "white", "lime")
                paint(o, M, "glitter", "lime" if a != "lime" else "gold")
            else:
                picture(o, "dice" if k == 0 else other, x, yy, r_, ("red", "silver")[row] if k == 0 and a != "red" else "silver" if k == 0 else "gold" if other == "crown" else "silver" if other == "diamond" else "black", "red", "flat", "white", turn)
    if len(L) == 2 and min(map(len, L)) * 1.6 < max(map(len, L)) or len(" ".join(L)) < 9:
        L = [" ".join(L)]
    A, out = text(o, L, box(o, 0.90, 0.42 if len(L) > 1 else 0.48), _pick("gl_font", rng.choice(["rocker", "pirate", "montserrat_bold", "shrikhand", "abril"])), [(fill, a)], _pick("gl_edge", rng.choice(["iced", "icedsilver", "stones"])), rng, gap=0.10)
    o.twinkles(A, 20, (2, 8))
    flashes(o, out, rng, 2)
    return " ".join(L), "Glitter Words With Dice and Dollars", ["dice", "casino", "dollar", "gamble"]


def gang_iced(o, rng):
    """Big heavy letters set with stones, a rim of gold, a deep block and stars all over it: nothing else."""
    a, b, fill = _roll(rng, ["silver", "silver", "silver", "gold", "red", "blue", "hot", "purple", "lime"], ["pave", "pave", "pave", "halves", "halves", "glitter"])
    back(o, _pick("gl_back", rng.choice(["black", "black", "black", "sparks", "smoke", "glitter", "white"])), rng.choice(["purple", "red", "blue", "gold"]), rng)
    L = _lines(rng, SAY, 3)
    light = o.px[0, 0].sum() > 600
    A, out = text(o, L, box(o, 0.84, 0.76, 0.47), _pick("gl_font", rng.choice(["shrikhand", "arvo", "montserrat_bold", "blackletter", "pirate", "rocker", "abril"])), [(fill, a)], _pick("gl_edge", rng.choice(["iced", "iced", "icedsilver", "stones", "stones"]) if a != "gold" else rng.choice(["icedsilver", "stones"])), rng,
                  slant=rng.choice([0, 0, 0.12]), gap=0.16, light=light)
    o.twinkles(A, 30, (3, 11), odd=0.1)
    flashes(o, out, rng, 5, 0.17 * o.h)
    o.twinkles(K.grow(out, 12) & ~out, 14, (1, 5))
    return " ".join(L), "Iced Out Letters on a Deep Gold Block", ["diamonds", "iced out", "bling", "3d"]


def gang_spin(o, rng):
    """A huge spinning rim of diamonds with a word across it."""
    a, b, fill = _roll(rng, ["silver", "silver", "gold"], ["glitter", "noise"])
    w, h = o.w, o.h
    back(o, _pick("gl_back", rng.choice(["black", "smoke", "sparks", "metal"])), rng.choice(["purple", "red", "blue", "gold"]), rng)
    r, x, y = (0.405 * h, w / 2, 0.425 * h) if w > h else (0.44 * w, w / 2, 0.42 * h)      # (the word below it, not across)
    D, T = np.hypot(o.X - x, o.Y - y), np.arctan2(o.Y - y, o.X - x)
    turn = TAU / 6 * o.f / o.many
    C = a if a in K.RAMPS else "silver"
    o.fill(D < r * 1.03, "#000000")
    o.chrome(D < r, "gold" if C == "gold" else "silver")
    o.fill(D < 0.90 * r, "#08080A")
    paint(o, (D < 0.98 * r) & (D > 0.91 * r), "noise", C)
    q = T * 6 - turn * 6 + 1.9 * D / r
    S = (D < 0.87 * r) & (np.cos(q) > 0.05 - 0.5 * (D < 0.34 * r))
    o.fill(K.grow(S, 1) & (D < 0.89 * r), "#3A3A3A")
    o.chrome(S, "gold" if C == "gold" else "silver")
    paint(o, S & (np.cos(q) > 0.55) & (D > 0.20 * r), "noise", C)
    M = D < 0.20 * r
    o.fill(K.grow(M, 2), "#101010")                                           # the hub: a ring of stones, and a dollar
    m = "gold" if C != "gold" else "silver"
    o.pave(M, "silver" if m == "gold" else "red", max(3, round(3.4 * o.size)))
    o.fill(D < 0.145 * r, "#140C02")
    o.chrome(D < 0.135 * r, m)
    o.fill(_dollar(w, h, x, y, 0.20 * r), "#140C02")
    for i in range(6):                                                        # a bolt between two spokes
        t = TAU / 6 * (i + 0.5) + turn - 0.5
        q = np.hypot(o.X - x - 0.27 * r * math.cos(t), o.Y - y - 0.27 * r * math.sin(t))
        o.fill(q < 0.028 * r, K.RAMPS[m][4])
    o.twinkles(D < r, 20, (3, 12))
    L = _lines(rng, ["KEEP SPINNIN", "24 INCHES", "SPINNERS", "STAY FLY", "BALLIN", "ROLLIN"], 1)
    A, out = text(o, L, (0.05 * w, 0.70 * h, 0.95 * w, 0.925 * h), _pick("gl_font", rng.choice(["shrikhand", "tag", "blackletter", "pirate"])), [(_pick("gl_fill", "glitter"), rng.choice(["red", "blue", "hot", "purple", "lime"]) if _p("gl_ramp") == "auto" else a)], _pick("gl_edge", rng.choice(["iced", "icedsilver", "triple"])), rng)
    o.twinkles(A, 16, (1, 6))
    flashes(o, out, rng, 2)
    return " ".join(L), "Spinning Diamond Rim With Glitter Words", ["rims", "spinners", "wheel", "diamonds"]


def gang_wall(o, rng):
    """The tiled page of a baller: dollars, dice, crowns, and his name on it."""
    a, b, fill = _roll(rng, ["gold", "silver", "red", "blue"], ["pave", "pave", "glitter"])
    w, h = o.w, o.h
    bg = _pick("gl_back", "own")
    if bg == "own":
        c = rng.choice(["#000000", "#1C0505", "#04140A", "#0A0A24"])
        o.fill(None, c)
        p = max(26, int(h / 7))
        T = [(_dollar(p, p, p / 2, p / 2, 0.80 * p), "lime"), (K.shape(p, p, "crown", p / 2, p / 2, 0.34 * p)[1], "gold"), (K.shape(p, p, "diamond", p / 2, p / 2, 0.36 * p)[1], "aqua"), (K.shape(p, p, "spade", p / 2, p / 2, 0.38 * p)[1], "red")]
        I, J = o.X.astype(int), o.Y.astype(int)
        n = (I // p + 2 * (J // p % 2) + J // p) % 4
        for k, (M, ramp) in enumerate(T):
            o.glitter((n == k) & M[J % p, I % p], ramp if c != "#04140A" or ramp != "lime" else "silver")
    else:
        back(o, bg, b if b in K.RAMPS else "gold", rng)
    L = _lines(rng, SAY, 3)
    A, out = text(o, L, box(o, 0.80, 0.66), _pick("gl_font", rng.choice(["blackletter", "tag", "pirate", "rocker", "montserrat_bold"])), [(fill, a)], _pick("gl_edge", rng.choice(["iced" if a != "gold" else "icedsilver", "iced" if a != "gold" else "icedsilver", "stones", "triple"])), rng, gap=0.10)
    o.twinkles(A, 24, (2, 9))
    flashes(o, out, rng, 3)
    return " ".join(L), "Glitter Words on a Wall of Dollars and Crowns", ["wallpaper", "pattern", "dollar", "crown"]


def gang_fire(o, rng):
    """Stones and gold, and behind them the whole page burns."""
    a, b, fill = _roll(rng, ["silver", "silver", "red", "gold", "blue", "purple", "lime"], ["pave", "pave", "halves", "halves", "glitter"])
    G._gas(o, a if a != "silver" and rng.random() < 0.6 else "red")
    back(o, _pick("gl_back", "fire"), a, rng)
    L = _lines(rng, [q for q in SAY if len(q) < 18] + G.HOT, 3)
    A, out = text(o, L, box(o, 0.84, 0.64, 0.47), _pick("gl_font", rng.choice(["shrikhand", "arvo", "montserrat_bold", "blackletter", "pirate", "rocker", "abril"])), [(fill, a)], _pick("gl_edge", rng.choice(["iced", "iced", "stones"]) if a != "gold" else "icedsilver"), rng, gap=0.16)
    o.twinkles(A, 26, (3, 10), odd=0.1)
    flashes(o, out, rng, 4, 0.16 * o.h)
    return " ".join(L), "Iced Out Letters Before Pixel Fire", ["fire", "flames", "diamonds", "iced out", "bling"]


STYLES = {"gang_iced": "Iced out letters on a gold block", "gang_plate": "Diamond static on a plate of gold", "gang_cash": "Gold glitter in raining money", "gang_crown": "Old English under a crown", "gang_ride": "Hopping lowrider, spinning rims", "gang_grill": "A smile with a diamond grill",
          "gang_dice": "Dice and dollars", "gang_spin": "Spinning rim of diamonds", "gang_wall": "Page tiled with dollars and crowns", "gang_fire": "Iced out letters before pixel fire"}
GENERATORS = {k: G.make(globals()[k], k, "Gangster Glitter Graphic") for k in STYLES}
