"""Visitors and the things people whisper about: classic green aliens with great black eyes, saucers, an eye on a pyramid,
a head in tin foil, listening dishes, cameras, a carved slab, the moon."""
import math

from .figures import Make, eye
from .figures2 import bot, rbox
from .wire import TAU, _egg, _head, _net, _shift, _tilt, ball, curve, hand, limb, ring, turn

CULT = ("grey", "grey", "grey", "peace", "peace", "hood", "hood", "trio", "pyramid", "foil", "dish", "camera", "eyehand", "slab", "moon", "ufo", "brain", "skull", "screen")
ALIENS = ("grey", "peace", "hood", "trio")
FOLK = ("wave", "rock", "shades", "phones", "suit", "pilot", "zen", "jar", "treat", "cat", "beanie", "scarf", "cowboy", "king", "astro", "santa", "bloom", "wizard", "triclops", "boombox")          # the friendlier ones
HATS = ("hood", "suit", "beanie", "cowboy", "king", "santa", "wizard", "phones", "shades", "triclops", "astro")
BUSTS = ("grey", "peace", "hood", "trio", "foil", "screen", "wave", "rock", "shades", "phones", "suit", "treat", "cat", "beanie", "scarf", "cowboy", "king", "astro", "santa", "bloom", "wizard", "triclops", "boombox")

WIDE = [(0, 0.03), (0.03, 0.13), (0.1, 0.225), (0.22, 0.35), (0.38, 0.54), (0.54, 0.715), (0.68, 0.795), (0.8, 0.765), (0.9, 0.6), (0.965, 0.37), (1, 0.02)]


SAME = dict(wide=1.0, tall=0.0, low=1.0, chin=0.0, jaw=0.0, size=1.0, slant=0.52, gap=0.4, eyez=0.085, round=1.0, mouth=0.0, grin=1.0, neck=1.0, deep=1.0)


def features(rng, hat=False):
    """What makes one visitor a little different from the next. Under a hat only the face changes."""
    v = rng.uniform
    d = dict(wide=v(0.9, 1.09), tall=v(-0.1, 0.24), low=v(0.86, 1.2), chin=v(-0.3, 0.55), jaw=v(-0.06, 0.09), size=v(0.84, 1.13), slant=v(0.3, 0.72), gap=v(0.375, 0.43), eyez=v(0.0, 0.14), round=v(0.82, 1.3), mouth=v(-0.05, 0.06), grin=v(0.7, 1.35), neck=v(0.78, 1.25), deep=v(0.92, 1.1))
    if hat:
        d.update(wide=v(0.97, 1.02), tall=0.0, low=1.0, deep=1.0, eyez=v(0.0, 0.09), size=v(0.86, 1.05))
    d["gap"] = max(d["gap"], 0.375 * d["size"] * math.cos(d["slant"]) + 0.055) * d["wide"] ** 0.5       # the eyes never meet
    return d


def visitor(m, at=(0, 0, 0), k=1.0, skin="lime", look=0.0, mood="flat", eyes="glint"):
    """The head: a drop on its point, two slanting black eyes, two holes for a nose and a small mouth."""
    c, s = math.cos(look), math.sin(look)
    F = getattr(m, "shape", None) or SAME

    def pt(a, b):
        r = curve(WIDE, a ** F["low"] if a > 0 else 0)
        r *= (1 + F["chin"] * math.exp(-((a - 0.14) / 0.13) ** 2) * 0.55 + F["jaw"] * math.exp(-((a - 0.36) / 0.13) ** 2)) * F["wide"]
        z = 1.95 * a - 0.95
        return r * math.cos(TAU * b), 0.86 * F["deep"] * r * math.sin(TAU * b), z + F["tall"] * max(0.0, z - 0.15) + 0.0

    def f(a, b):
        x, y, z = pt(a, b)
        if y < 0:                                                             # the eyes stand out a little, the brow over them more
            for e in (-1, 1):
                q = _almond(x, z, e, F)
                if q < 1.7:
                    y -= 0.05 * max(0.0, 1 - q / 1.7) ** 0.7
            y -= 0.035 * math.exp(-((x / 0.09) ** 2)) * math.exp(-(((z + 0.28) / 0.16) ** 2))
        return at[0] + k * (x * c - y * s), at[1] + k * (x * s + y * c), at[2] + k * z

    def mat(a, b):
        x, y, z = pt(a, b)
        if y > 0:
            return skin
        ox, oz = F["gap"] - 0.4, F["eyez"] - 0.085
        for e in (-1, 1):
            if eyes == "none":
                break
            q = _almond(x, z, e, F)
            if q < 1:
                if eyes == "glint" and math.hypot((x - e * (0.41 + ox) + 0.05) / 0.075, (z - 0.2 - oz) / 0.042) < 1:
                    return "white"
                if eyes == "glint" and math.hypot((x - e * (0.41 + ox) - 0.06) / 0.026, (z - 0.17 - oz) / 0.024) < 1:
                    return "white"
                if eyes == "hills" and z - oz < 0.03 + 0.05 * abs(((x * 7.3) % 1) - 0.5) + 0.05 * abs(((x * 3.1 + 0.4) % 1) - 0.5):
                    return "blue"
                return "void"
            if q < 1.16 and eyes == "hills":
                return "yellow"
        if any(math.hypot((x - e * 0.05) / 0.021, (z + 0.33 + abs(x) * 0.3) / 0.034) < 1 for e in (-1, 1)):
            return "void"
        if mood == "o" and math.hypot(x / 0.07 / F["grin"], (z + 0.56 - F["mouth"]) / 0.06) < 1:
            return "void"
        if mood != "o" and abs(x) < 0.13 * F["grin"] and abs(z + 0.55 - F["mouth"] - (0.9 * x * x if mood == "smile" else -0.35 * x * x)) < 0.0115:
            return "void"
        return skin
    m.add(_net(f, 130, 180), mat)


def _almond(x, z, e, F=SAME):
    """How far a point is from the middle of an eye: 1 at its rim. The inner corner is low and pointed."""
    a = F["slant"] * e
    L = 0.372 * F["size"]
    u, w = x - e * F["gap"], z - F["eyez"]
    p, q = (u * math.cos(a) + w * math.sin(a)) * e, -u * math.sin(a) + w * math.cos(a)
    t = max(-1.0, min(1.0, p / L))
    h = 0.212 * F["size"] * F["round"] * (1 - abs(t) ** 2.0) ** 0.8 * (1.0 + 0.22 * t) + 1e-3
    return max(abs(p) / L, abs(q) / h)


def _body(m, skin, suit=None):
    """A thin neck, narrow shoulders and a chest."""
    k = (getattr(m, "shape", None) or SAME)["neck"]
    m.add(limb([(0, 0.06, -0.55), (0, 0.08, -0.95), (0, 0.06, -1.28)], [0.17 * k, 0.155 * k, 0.2 * k], 26), skin)
    S = [(0, 0.66), (0.25, 0.6), (0.5, 0.64), (0.72, 0.74), (0.86, 0.74), (0.95, 0.5), (1.0, 0.16)]
    m.add(_net(lambda a, b: (curve(S, a) * math.cos(TAU * b), 0.06 + 0.44 * curve(S, a) * math.sin(TAU * b), -2.45 + 1.3 * a), 50, 90, True, False), suit or skin)
    if not suit:
        for e in (-1, 1):                                                     # collar bones and chest
            m.add(limb([(e * 0.1, -0.18, -1.3), (e * 0.36, -0.2, -1.27), (e * 0.62, -0.08, -1.3)], [0.035, 0.03, 0.02], 10), skin)


def _arm(m, e, J, skin, r=0.13):
    m.add(ball(r * 1.32, J[0], 16), skin)
    m.add(limb(J, [r * 1.15, r * 0.92, r * 0.8, r * 0.72][:len(J)], 20), skin)


def _raise(m, e, pose, skin, sleeve=None):
    """An arm held up with an open palm: the thumb is on the side of the head, as it is on a real hand."""
    wrist = (e * 1.24, -0.42, -1.1)
    _arm(m, e, [(e * 0.72, 0.06, -1.42), (e * 1.12, -0.05, -2.02), (e * 1.25, -0.32, -1.55), wrist], sleeve or skin)

    class R:                                                                  # a fixed hand with its thumb at -x
        uniform = staticmethod(lambda a, b: (a + b) / 2)
        choice = staticmethod(lambda L: 1 if L == [-1, 1] else L[0])
    H, _v = hand(pose, R, cuff=False)
    k = 0.56
    m.add([([[(wrist[0] + p[0] * e * 0.92 * k, wrist[1] + p[1] * 0.92 * k, wrist[2] - 0.02 + p[2] * 1.12 * k) for p in row] for row in Q], w, s) for Q, w, s in H], skin)


def _low(m, e, skin):
    _arm(m, e, [(e * 0.72, 0.06, -1.42), (e * 0.86, 0.02, -2.0), (e * 0.9, -0.02, -2.45)], skin)


def _folk(kind, m, rng, skin):
    """Visitors that have settled in."""
    v, ch = rng.uniform, rng.choice
    mood = ch(["smile", "smile", "flat", "o"])
    e = ch([-1, 1])
    c1, c2 = rng.sample(["red", "yellow", "blue", "purple", "orange", "pink"], 2)
    view = turn(v(-0.25, 0.25), v(0.0, 0.13))
    if kind in ("wave", "rock"):
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, mood)
        _body(m, skin)
        _raise(m, e, "open" if kind == "wave" else "rock", skin)
        _low(m, -e, skin)
    elif kind == "shades":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, ch(["flat", "smile"]), "none")
        for s in (-1, 1):
            m.add(_egg(0.35, (s * 0.37, -0.66, 0.16), (1.0, 0.34, 0.78), (0.12, 0), 34), lambda u, b, s=s: "white" if 0.56 < u < 0.63 and 0.66 < b < 0.76 else "void")
            m.add([([[(s * 0.37 + (0.35 + 0.045 * math.cos(q)) * math.cos(t), -0.7 + 0.055 * math.sin(q), 0.16 + (0.275 + 0.045 * math.cos(q)) * math.sin(t)) for q in [z * TAU / 10 for z in range(10)]] for t in [z * TAU / 60 for z in range(61)]], True, False)], c1)
            m.add(limb([(s * 0.7, -0.66, 0.22), (s * 0.86, -0.25, 0.26), (s * 0.84, 0.1, 0.24)], [0.045, 0.04, 0.035], 10), c1)
        m.add(limb([(-0.08, -0.79, 0.2), (0, -0.82, 0.23), (0.08, -0.79, 0.2)], [0.045] * 3, 10), c1)
        _body(m, skin)
        m.add([([[((0.38 + 0.045 * math.cos(q)) * math.cos(t), -0.13 + (0.27 + 0.045 * math.cos(q)) * math.sin(t), -1.37 + 0.22 * math.sin(t) + 0.045 * math.sin(q)) for q in [z * TAU / 8 for z in range(8)]] for t in [z * TAU / 60 for z in range(61)]], True, False)], "yellow")
        m.add(ball(0.12, (0, -0.46, -1.64), 14), "yellow")
        for s in (-1, 1):
            _low(m, s, skin)
    elif kind == "phones":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, mood)
        m.add(limb([(0.93 * math.cos(t), 0.0, 0.3 + 0.86 * math.sin(t)) for t in [math.pi * q / 20 for q in range(21)]], [0.062] * 21, 12), c1)
        for s in (-1, 1):
            m.add(_egg(0.26, (s * 0.87, -0.04, 0.24), (0.5, 0.95, 1.15), (0, 0), 24), c2)
            m.add(_egg(0.2, (s * 0.99, -0.04, 0.24), (0.42, 0.95, 1.15), (0, 0), 20), c1)
        _body(m, skin)
        for s in (-1, 1):
            _low(m, s, skin)
    elif kind == "suit":                                                      # passing for one of us
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, "flat")
        c = ch(["void", "void", "blue", "purple"])

        def cloth(a, b):
            d = abs(b - 0.75)
            if a > 0.36 and d < 0.115 * (a - 0.36) / 0.5:
                return c1 if d < (0.016 + 0.012 * (1 - a)) or (a > 0.83 and d < 0.03) else "white"
            return c
        _body(m, skin, cloth)
        for s in (-1, 1):
            _low(m, s, c)
        if ch([0, 1]):                                                        # a hat, well worn
            m.add(_net(lambda a, b: ((1.08 * a + 0.02) * math.cos(TAU * b), (0.98 * a + 0.02) * math.sin(TAU * b), 0.71 + 0.05 * math.cos(2 * TAU * b) * a), 16, 70, True, False), c if c != "void" else "steel")
            H = [(0, 0.79), (0.2, 0.78), (0.7, 0.66), (0.9, 0.6), (1, 0.03)]
            m.add(_net(lambda a, b: (curve(H, a) * math.cos(TAU * b), 0.93 * curve(H, a) * math.sin(TAU * b), 0.7 + 0.62 * min(1, a / 0.88) - (0.07 if a > 0.93 else 0)), 40, 80, True, False), lambda u, b: c1 if 0.02 < u < 0.24 else (c if c != "void" else "steel"))
    elif kind == "pilot":                                                     # out for a drive
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, mood)
        _body(m, skin)
        P = [(0, 0.5), (0.1, 0.95), (0.35, 1.75), (0.5, 2.0), (0.62, 1.95), (0.8, 1.4), (0.95, 0.95), (1.0, 0.78)]
        m.add(_net(lambda a, b: (curve(P, a) * math.cos(TAU * b), curve(P, a) * math.sin(TAU * b), -2.5 + 1.0 * a), 60, 160, True, False), lambda u, b: c1 if u > 0.62 else c2 if u > 0.4 else "steel")
        for i in range(16):
            t = i * TAU / 16
            m.add(ball(0.115, (1.98 * math.cos(t), 1.98 * math.sin(t), -1.94), 10), ("yellow", "red", "lime", "white")[i % 4])
        m.add(_shift(ring(0.82, 0.075, 70, 12), (0, 0, -1.5)), "steel")
        view = turn(v(-0.22, 0.22), v(0.16, 0.26), v(-0.1, 0.1))
    elif kind == "zen":                                                       # at peace, a little above the ground
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, "smile")
        _body(m, skin)
        for s in (-1, 1):
            m.add(limb([(s * 0.3, 0.05, -2.4), (s * 1.2, -0.45, -2.5), (s * 0.55, -0.85, -2.62), (-s * 0.3, -0.95, -2.66)], [0.27, 0.2, 0.15, 0.12], 22), skin)
            _arm(m, s, [(s * 0.72, 0.06, -1.42), (s * 1.12, 0.05, -1.95), (s * 1.18, -0.42, -2.18)], skin)
            m.add(ball(0.13, (s * 1.18, -0.5, -2.2), 14), skin)
            for q in range(3):
                m.add(limb([(s * (1.12 + 0.06 * q), -0.55, -2.19), (s * (1.1 + 0.08 * q), -0.78, -2.17)], [0.05, 0.042], 10), skin)
        for q in range(3):
            m.add(_shift(ring(1.0 - 0.24 * q, 0.05, 70, 10), (0, -0.2, -3.05 - 0.24 * q)), (c1, "yellow", c2)[q])
        view = turn(v(-0.2, 0.2), v(0.14, 0.26))
    elif kind == "jar":                                                       # kept on a shelf
        visitor(m, (0, 0, 0.12), 0.8, skin, 0.0, ch(["flat", "o"]))
        m.add(limb([(0, 0.05, -0.4), (0, 0.05, -0.8), (0, 0.0, -1.2), (0, -0.05, -1.55)], [0.12, 0.27, 0.32, 0.24], 24), skin)
        for s in (-1, 1):
            m.add(limb([(s * 0.24, 0, -0.78), (s * 0.5, -0.12, -1.12), (s * 0.22, -0.42, -1.2)], [0.095, 0.08, 0.075], 14), skin)
            m.add(limb([(s * 0.15, -0.05, -1.55), (s * 0.42, -0.42, -1.5), (s * 0.24, -0.35, -1.88)], [0.13, 0.11, 0.085], 14), skin)
        for z, h in ((-2.12, 0.17), (1.32, 0.13)):
            m.add(_net(lambda a, b, z=z, h=h: (min(1, 6 * a, 6 * (1 - a) + 1e-3) * 1.08 * math.cos(TAU * b), min(1, 6 * a, 6 * (1 - a) + 1e-3) * 0.95 * math.sin(TAU * b), z + h * math.cos(math.pi * a) * -1), 14, 80, True, False), c1)
        m.add(_shift(ring(1.0, 0.05, 80, 10), (0, 0, -1.9)), "steel").add(_shift(ring(1.0, 0.05, 80, 10), (0, 0, 1.14)), "steel")
        for t in (0.12, 0.88, 0.32, 0.68):                                    # the glass is only its rims and glints
            x, y = 1.0 * math.cos(math.pi * (1 + t)), 0.9 * math.sin(math.pi * (1 + t))
            m.add(limb([(x, y, -1.86), (x, y, 1.1)] if t in (0.12, 0.88) else [(x, y, 0.35 + t), (x, y, 1.0)] if t == 0.32 else [(x, y, -1.7), (x, y, -1.2)], [0.03, 0.03], 8), "mint" if t in (0.12, 0.88) else "white")
        for _ in range(7):
            m.add(ball(v(0.03, 0.07), (ch([-1, 1]) * v(0.45, 0.75), v(-0.4, 0.2), v(-1.7, -0.5)), 9), "mint")
        m.melt = 0
        view = turn(v(-0.3, 0.3), v(0.06, 0.18))
    elif kind == "treat":                                                     # the best thing on this planet
        from .figures import snack
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, "smile")
        _body(m, skin)
        _low(m, -e, skin)
        at = (e * 1.2, -0.62, -1.02)
        _arm(m, e, [(e * 0.72, 0.06, -1.42), (e * 1.12, -0.05, -2.0), (e * 1.22, -0.36, -1.5), (at[0], at[1] + 0.12, at[2] - 0.12)], skin)
        N, _v = snack("cone", rng)
        Z = [p[2] for R, _w, _s in N for row in R for p in row]
        z0, k = min(Z), 1.5 / (max(Z) - min(Z))
        m.N += [([[(at[0] + p[0] * k, at[1] + p[1] * k, at[2] - 0.3 + (p[2] - z0) * k) for p in row] for row in R], w, s) for R, w, s in N]
        m.M += list(N.mats)
        for q in range(4):                                                    # fingers round it
            z = at[2] - 0.13 + 0.1 * q
            r = 0.16 + 0.035 * q
            m.add(limb([(at[0] + r * math.cos(t) * e, at[1] + r * math.sin(t), z) for t in (0.9, 0.2, -0.6, -1.4, -2.0)], [0.062, 0.062, 0.06, 0.057, 0.05], 12), skin)
    elif kind == "cat":                                                       # it has made a friend
        from .figures import beast
        from .figures2 import _facing
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, "smile")
        _body(m, skin)
        N, _v = beast("cat", rng)
        N0 = _facing(list(N), 0.0)
        Z = [p[2] for R, _w, _s in N0 for row in R for p in row]
        z0, k = min(Z), 1.2 / (max(Z) - min(Z))
        m.N += [([[(p[0] * k, -0.82 + p[1] * k, -2.28 + (p[2] - z0) * k) for p in row] for row in R], w, s) for R, w, s in N0]
        m.M += list(N.mats)
        for s in (-1, 1):
            z = -2.2 if s < 0 else -2.08
            _arm(m, s, [(s * 0.72, 0.06, -1.42), (s * 1.0, -0.12, -2.05), (s * 0.62, -0.95, z), (-s * 0.1, -1.4, z)], skin)
            for q in range(3):
                m.add(limb([(-s * 0.08, -1.4, z - 0.07 + 0.075 * q), (-s * 0.32, -1.3, z - 0.08 + 0.085 * q)], [0.05, 0.043], 10), skin)
    elif kind == "beanie":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, mood)
        K = [c1, "yellow", c2, "white"]
        m.add(_net(lambda a, b: (1.05 * curve(WIDE, 0.77 + 0.225 * a) * math.cos(TAU * b), 0.92 * curve(WIDE, 0.77 + 0.225 * a) * math.sin(TAU * b), 1.95 * (0.77 + 0.23 * a) - 0.9), 26, 96, True, False), lambda u, b: K[int(b * 8 + 0.5) % 4])
        m.add([([[((0.81 + 0.055 * math.cos(q)) * math.cos(t), (0.71 + 0.055 * math.cos(q)) * math.sin(t), 0.6 + 0.055 * math.sin(q)) for q in [z * TAU / 10 for z in range(10)]] for t in [z * TAU / 80 for z in range(81)]], True, False)], c1)
        m.add(limb([(0, 0, 1.02), (0, 0, 1.24)], [0.035, 0.035], 10), "steel").add(ball(0.075, (0, 0, 1.27), 12), "red")
        for s in (-1, 1):
            m.add(_egg(0.3, (s * 0.32, -s * 0.06, 1.27), (1.0, 0.42, 0.16), (0, 0), 20), ("yellow", c2)[s > 0])
        _body(m, skin)
        for s in (-1, 1):
            _low(m, s, skin)
    elif kind == "cowboy":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, "flat")
        c = ch(["brown", "brown", "red", "void", "white"])
        band = "yellow" if c != "white" else "red"
        m.add(_net(lambda a, b: ((1.32 * a + 0.02) * math.cos(TAU * b), (1.02 * a + 0.02) * math.sin(TAU * b), 0.72 + 0.42 * (a * math.cos(TAU * b)) ** 2 - 0.03 * a), 24, 90, True, False), c)
        m.add(limb([(1.34 * math.cos(t), 1.04 * math.sin(t), 0.7 + 0.42 * (math.cos(t)) ** 2 - 0.03) for t in [TAU * q / 60 for q in range(61)]], [0.05] * 61, 10), c)
        H = [(0, 0.8), (0.2, 0.78), (0.65, 0.64), (0.88, 0.54), (1, 0.03)]
        m.add(_net(lambda a, b: (curve(H, a) * math.cos(TAU * b), 0.93 * curve(H, a) * math.sin(TAU * b), 0.7 + 0.72 * min(1, a / 0.88) - (0.2 * math.exp(-(curve(H, a) * math.cos(TAU * b) / 0.2) ** 2) if a > 0.6 else 0)), 50, 90, True, False), lambda u, b: band if 0.04 < u < 0.22 else c)
        _body(m, skin)
        t = [(-0.42, -0.2, -1.12), (-0.2, -0.36, -1.3), (0, -0.44, -1.4), (0.2, -0.36, -1.3), (0.42, -0.2, -1.12)]
        m.add(limb(t, [0.1, 0.13, 0.16, 0.13, 0.1], 16), c1 if c1 != c else c2).add(_egg(0.2, (0, -0.46, -1.62), (0.8, 0.5, 1.2), (0, 0), 14), c1 if c1 != c else c2)
        for s in (-1, 1):
            _low(m, s, skin)
    elif kind == "king":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, mood)
        m.add(_net(lambda a, b: ((0.78 + 0.1 * a) * math.cos(TAU * b), 0.88 * (0.78 + 0.1 * a) * math.sin(TAU * b), 0.62 + a * (0.34 + 0.3 * abs((b * 8) % 1 - 0.5) * 2)), 26, 160, True, False), "yellow")
        m.add([([[((0.8 + 0.06 * math.cos(q)) * math.cos(t), (0.7 + 0.06 * math.cos(q)) * math.sin(t), 0.64 + 0.06 * math.sin(q)) for q in [z * TAU / 10 for z in range(10)]] for t in [z * TAU / 80 for z in range(81)]], True, False)], "orange")
        for i in range(8):
            t = TAU * i / 8
            m.add(ball(0.085, (0.89 * math.cos(t), 0.78 * math.sin(t), 1.32), 12), "red")
            m.add(ball(0.07, (0.85 * math.cos(t + TAU / 16), 0.75 * math.sin(t + TAU / 16), 0.82), 10), ("blue", "red")[i % 2])
        cl = ch(["red", "purple", "blue"])
        _body(m, skin, cl)
        for s in (-1, 1):
            _low(m, s, cl)
        for i in range(15):
            t = math.pi * (1.02 + 0.96 * i / 14)
            m.add(ball(0.16, (0.66 * math.cos(t), 0.02 + 0.42 * math.sin(t), -1.3 - 0.12 * abs(math.sin(t))), 12), "white")
    elif kind == "astro":                                                     # a guest in a borrowed suit: the glass is only its rim and its glints
        visitor(m, (0, 0, 0), 0.92, skin, 0.0, mood)
        c = ch(["white", "white", "orange", "pink"])
        _body(m, skin, c)
        for s in (-1, 1):
            _low(m, s, c)
            m.add(_shift(ring(0.17, 0.05, 30, 8), (s * 0.87, 0.02, -2.05)), c1)
        m.add(_shift(ring(0.62, 0.12, 70, 14), (0, 0.02, -1.12)), "steel")
        for r0, t0, t1, w in ((1.16, 0.62, 0.86, 0.055), (1.16, 0.9, 0.95, 0.055)):
            m.add(limb([(r0 * math.cos(math.pi * t), -0.5, -0.02 + r0 * math.sin(math.pi * t)) for t in [t0 + (t1 - t0) * q / 10 for q in range(11)]], [w] * 11, 10), "white")
        m.add([([[((1.2 + 0.03 * math.cos(q)) * math.cos(t), 0.1 + 0.03 * math.sin(q), -0.02 + (1.2 + 0.03 * math.cos(q)) * math.sin(t)) for q in [z * TAU / 8 for z in range(8)]] for t in [-0.3 * math.pi + 1.6 * math.pi * z / 90 for z in range(91)]], True, False)], "mint")
        m.add(rbox(0, -0.36, -1.78, 0.3, 0.09, 0.18, 0.3, 0.4), "steel")
        for q in range(3):
            m.add(ball(0.055, (-0.16 + 0.16 * q, -0.47, -1.74), 10), ("red", "yellow", "lime")[q])
        view = turn(v(-0.16, 0.16), v(0.0, 0.1))
    elif kind == "santa":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, "smile")
        P = [(0, 0.04, 0.98), (0.02, 0.02, 1.12), (0.14 * e, 0.0, 1.4), (0.46 * e, -0.02, 1.62), (0.86 * e, -0.06, 1.5), (1.06 * e, -0.1, 1.16)]
        m.add(limb(P, [0.7, 0.62, 0.44, 0.28, 0.18, 0.12], 40), "red").add(_net(lambda a, b: ((0.8 - 0.06 * a) * math.cos(TAU * b), 0.03 + 0.9 * (0.8 - 0.06 * a) * math.sin(TAU * b), 0.68 + 0.36 * a), 14, 80, True, False), "red").add(ball(0.2, (1.1 * e, -0.12, 0.98), 18), "white")
        for i in range(22):
            t = TAU * i / 22
            m.add(ball(0.155, (0.83 * math.cos(t), 0.73 * math.sin(t), 0.68), 12), "white")
        _body(m, skin, lambda a, b: "white" if abs(b - 0.75) < 0.03 or a < 0.03 else "red")
        for s in (-1, 1):
            _low(m, s, "red")
        for i in range(17):
            t = TAU * i / 17
            m.add(ball(0.14, (0.4 * math.cos(t), 0.04 + 0.34 * math.sin(t), -1.18), 12), "white")
    elif kind == "bloom":                                                     # it brought you a flower
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, "smile")
        _body(m, skin)
        _low(m, -e, skin)
        at = (e * 1.2, -0.62, -1.1)
        _arm(m, e, [(e * 0.72, 0.06, -1.42), (e * 1.12, -0.05, -2.0), (e * 1.22, -0.36, -1.55), (at[0], at[1] + 0.12, at[2] - 0.08)], skin)
        m.add(limb([(at[0], at[1], -1.5), (at[0], at[1], -0.9), (at[0] + 0.04 * e, at[1], -0.2)], [0.045, 0.045, 0.04], 10), "green")
        m.add(_egg(0.17, (at[0] + 0.16, at[1], -0.62), (1.2, 0.35, 0.5), (0, -0.5), 14), "green")
        O = (at[0] + 0.05 * e, at[1] - 0.02, 0.02)
        for q in range(7):
            t = q * TAU / 7
            m.add(_egg(0.2, (O[0] + 0.27 * math.cos(t), O[1], O[2] + 0.27 * math.sin(t)), (1, 0.5, 1), (0, 0), 16), c1)
        m.add(_egg(0.18, (O[0], O[1] - 0.09, O[2]), (1, 0.6, 1), (0, 0), 16), "yellow" if c1 != "yellow" else "brown")
        for q in range(4):
            z = at[2] - 0.13 + 0.1 * q
            m.add(limb([(at[0] + 0.11 * math.cos(t) * e, at[1] + 0.11 * math.sin(t), z) for t in (0.9, 0.2, -0.6, -1.4, -2.0)], [0.062, 0.062, 0.06, 0.057, 0.05], 12), skin)
    elif kind == "wizard":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, mood)
        c = ch(["purple", "blue", "void"])
        q0 = v(0, 1)
        star = lambda u, b: "yellow" if (((u * 9 + q0) % 1 - 0.5) / 0.3) ** 2 + ((((b * 9 + int(u * 9 + q0) * 0.5) % 1) - 0.5) / 0.3) ** 2 < 0.7 and u > 0.12 else "orange" if u < 0.09 else c
        P = [(0, 0.03, 0.98), (0, 0.03, 1.2), (0.05 * e, 0.02, 1.6), (0.2 * e, 0, 2.05), (0.5 * e, -0.02, 2.3)]
        H = [(0, 0.82), (0.5, 0.79), (1, 0.6)]
        m.add(_net(lambda a, b: (curve(H, a) * math.cos(TAU * b), 0.03 + 0.92 * curve(H, a) * math.sin(TAU * b), 0.62 + 0.45 * a), 16, 90, True, False), lambda u, b: "orange" if u < 0.35 else star(0.13 + u * 0.1, b))
        m.add(limb(P, [0.62, 0.5, 0.33, 0.17, 0.05], 50), star)
        m.add(limb([(1.31 * math.cos(t), 1.13 * math.sin(t), 0.6 + 0.05 * math.sin(3 * t)) for t in [TAU * q / 60 for q in range(61)]], [0.05] * 61, 10), c)
        m.add(_net(lambda a, b: ((1.3 * a + 0.02) * math.cos(TAU * b), (1.12 * a + 0.02) * math.sin(TAU * b), 0.7 - 0.1 * a + 0.05 * math.sin(3 * TAU * b) * a), 20, 90, True, False), c)
        _body(m, skin, c)
        for s in (-1, 1):
            _low(m, s, c)
        m.add(_shift(ring(0.36, 0.09, 50, 12), (0, 0.03, -1.2)), "yellow")
    elif kind == "triclops":                                                  # a cousin with three eyes and feelers
        visitor(m, (0, 0, 0), 1.0, ch(["purple", "pink", "blue", "orange", skin]), 0.0, ch(["smile", "o"]), "none")
        sk = m.M[-1]
        sk = sk(0.5, 0.2)
        for x, z, r in ((-0.42, 0.12, 0.24), (0, 0.42, 0.29), (0.42, 0.12, 0.24)):
            m.add(*eye(r, (x, -0.6 if x else -0.62, z), (x * 0.25, -1, 0.02), iris=ch(["green", "blue", "red", "purple"]), size=0.3))
        for s in (-1, 1):
            m.add(limb([(s * 0.3, 0, 0.9), (s * 0.42, 0, 1.2), (s * 0.66, -0.02, 1.42)], [0.05, 0.042, 0.04], 10), sk).add(ball(0.13, (s * 0.7, -0.02, 1.48), 14), "yellow")
        _body(m, sk)
        for s in (-1, 1):
            _low(m, s, sk)
    elif kind == "boombox":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, mood)
        _body(m, skin)
        m.add(rbox(0, -0.92, -1.86, 0.92, 0.2, 0.44, 0.12, 0.2), c1)
        for s in (-1, 1):
            m.add(_shift(_tilt(ring(0.26, 0.05, 50, 10), math.pi / 2, 0), (s * 0.55, -1.13, -1.88)), "steel").add(_egg(0.25, (s * 0.55, -1.1, -1.88), (1, 0.2, 1), (0, 0), 20), "void").add(_egg(0.09, (s * 0.55, -1.15, -1.88), (1, 0.4, 1), (0, 0), 12), "yellow")
            _arm(m, s, [(s * 0.72, 0.06, -1.42), (s * 1.12, -0.2, -2.0), (s * 1.06, -0.86, -1.95)], skin)
            for q in range(3):
                m.add(limb([(s * 1.02, -0.92, -1.98 + 0.1 * q), (s * 0.9, -1.16, -1.98 + 0.1 * q)], [0.05, 0.045], 10), skin)
        m.add(rbox(0, -1.12, -1.96, 0.2, 0.03, 0.14, 0.1, 0.1), "white")
        for q in range(4):
            m.add(rbox(-0.18 + 0.12 * q, -1.12, -1.6, 0.04, 0.05, 0.04, 0.1, 0.1), ("red", "yellow", "lime", "mint")[q])
        m.add(limb([(-0.7, -0.92, -1.45), (-0.62, -0.92, -1.2), (0.62, -0.92, -1.2), (0.7, -0.92, -1.45)], [0.05] * 4, 10), "steel")
    else:                                                                     # scarf: it is cold out there
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, mood)
        _body(m, skin)
        for z, r in ((-1.18, 0.4), (-0.98, 0.35)):
            m.add([([[((r + 0.135 * math.cos(q)) * math.cos(t), 0.02 + (r + 0.135 * math.cos(q)) * math.sin(t), z + 0.04 * math.sin(t + z * 9) + 0.13 * math.sin(q)) for q in [i * TAU / 16 for i in range(16)]] for t in [i * TAU / 80 for i in range(81)]], True, False)], lambda u, b: c1 if int(u * 14) % 2 else c2)
        m.add(limb([(e * 0.2, -0.42, -1.2), (e * 0.3, -0.52, -1.6), (e * 0.33, -0.5, -2.15)], [0.12, 0.15, 0.17], 18), lambda u, b: c1 if int(u * 7) % 2 else c2)
        for s in (-1, 1):
            _low(m, s, skin)
    return m.done(view)


def cult(kind, rng, skin=None):
    v, ch = rng.uniform, rng.choice
    if kind in ("ufo", "brain", "skull", "screen"):
        return bot(kind, rng)
    m = Make(0.012)
    skin = skin or ch(["lime", "lime", "lime", "green", "acid"])
    view = turn(v(-0.35, 0.35), v(0.0, 0.16), v(-0.05, 0.05))
    m.shape = features(rng, kind in HATS)
    if kind in FOLK:
        return _folk(kind, m, rng, skin)
    if kind == "grey":
        visitor(m, (0, 0, 0), 1.0, skin, 0.0, ch(["flat", "o", "smile"]), ch(["glint", "glint", "hills"]))
        _body(m, skin)
        for e in (-1, 1):
            _arm(m, e, [(e * 0.72, 0.06, -1.42), (e * 0.86, 0.02, -2.0), (e * 0.9, -0.02, -2.45)], skin)
    elif kind == "peace":                                                     # friendly: two fingers up
        visitor(m, (0, 0, 0), 1.0, skin, v(-0.15, 0.15), "smile", "glint")
        _body(m, skin)
        e = ch([-1, 1])
        _raise(m, e, "peace", skin)
        _arm(m, -e, [(-e * 0.72, 0.06, -1.42), (-e * 0.88, 0.02, -2.0), (-e * 0.92, -0.02, -2.45)], skin)
        view = turn(v(-0.22, 0.22), v(0.0, 0.12))
    elif kind == "hood":                                                      # one of the order, in a hood with a silver hem
        visitor(m, (0, 0, 0), 0.96, skin, 0.0, ch(["o", "flat"]), "glint")
        cl = ch(["void", "void", "purple", "red", "blue"])
        rim = "steel" if cl != "steel" else "yellow"

        def hood(a, b, k=1.0):                                                # cloth from the edge round the face, over the head, to the back
            t = TAU * b
            u, s = math.cos(t), math.sin(t)
            g = curve([(0, 1.0), (0.08, 1.1), (0.25, 1.26), (0.45, 1.36), (0.62, 1.3), (0.8, 1.0), (0.93, 0.5), (1, 0.01)], a) * (1 + 0.022 * math.cos(7 * t) * math.sin(math.pi * a)) * (k if a > 0.02 else 1.0)
            x = 0.77 * s * (1 - 0.42 * max(0.0, -u) ** 1.5)
            z = 0.84 * u if u > 0 else 1.1 * u
            top = max(0.0, u) ** 6                                            # it stands up in a soft point
            return x * g, -0.66 + 0.1 * abs(s) - 0.05 * top + 1.72 * a ** 0.9 * k, z * g + 0.07 * top * math.sin(math.pi * min(1, a * 1.15)) + 0.02
        m.add(_net(hood, 60, 130, False, False), cl)
        m.add(_net(lambda a, b: hood(0.02 + a * 0.9, b, 0.965), 40, 90, False, False), "void")
        m.add(limb([hood(0.0, b) for b in [q / 48 for q in range(49)]], [0.06] * 49, 12), rim)
        m.add(_egg(0.13, (0, -0.68, -1.12), (1, 0.6, 1), (0, 0), 16), "yellow" if rim == "steel" else "steel")
        S = [(0, 1.0), (0.3, 0.98), (0.6, 0.9), (0.85, 0.74), (1.0, 0.5)]
        m.add(_net(lambda a, b: (curve(S, a) * (1 + 0.035 * math.cos(9 * TAU * b) * (1 - a)) * math.cos(TAU * b), 0.1 + 0.7 * curve(S, a) * (1 + 0.035 * math.cos(9 * TAU * b) * (1 - a)) * math.sin(TAU * b), -2.5 + 1.45 * a), 50, 160, True, False), cl)
        m.add(limb([(-0.5, -0.46, -1.36), (-0.25, -0.62, -1.52), (0, -0.7, -1.58), (0.25, -0.62, -1.52), (0.5, -0.46, -1.36)], [0.028] * 5, 10), rim)
        m.add(limb([(0, 0.05, -0.5), (0, 0.05, -1.1)], [0.17, 0.2], 18), skin)
        s_ = ch(["eye", "ball", "tri"])
        if s_ == "eye":
            m.add(*eye(0.17, (0, -0.76, -1.86), (0, -1, 0.1), (1.3, 0.5, 0.9), iris="red", size=0.3))
        elif s_ == "ball":
            m.add(ball(0.13, (0, -0.76, -1.76), 14), "yellow")
        else:
            for a, b in ((0, 1), (1, 2), (2, 0)):
                P = [(0.2 * math.sin(q * TAU / 3), -0.78, -1.84 + 0.2 * math.cos(q * TAU / 3)) for q in range(3)]
                m.add(limb([P[a], P[b]], [0.03, 0.03], 8), "yellow")
        view = turn(v(-0.3, 0.3), v(0.0, 0.14))
    elif kind == "trio":
        cs = ch([(skin,) * 3, ("lime", "acid", "green"), (skin, "purple", "blue")])
        for x, y, z, k, c, l_ in ((-1.12, 0.6, -0.12, 0.86, cs[1], 0.25), (1.12, 0.6, -0.12, 0.86, cs[2], -0.25), (0, -0.1, 0.0, 1.0, cs[0], 0.0)):
            m.shape = features(rng)
            visitor(m, (x, y, z), k, c, l_, ch(["flat", "flat", "o"]), "glint")
            m.add(limb([(x, y + 0.05, z - 0.55 * k), (x, y + 0.05, z - 1.35)], [0.16 * k, 0.2 * k], 20), c)
            m.add(_shift(_net(lambda a, b: ((0.72 - 0.5 * a ** 2.4) * math.cos(TAU * b), 0.4 * (0.95 - 0.6 * a ** 2.4) * math.sin(TAU * b), -2.6 + 1.37 * a), 30, 60, True, False), (x, y + 0.05, z)), c)
        view = turn(v(-0.15, 0.15), v(0.0, 0.12))
    elif kind == "pyramid":                                                   # courses of stone, and what watches from the top
        n = 7
        for i in range(n):
            w = 1.35 - 0.165 * i
            m.add(rbox(0, 0, -1.1 + 0.2 * i, w, w, 0.1, 0.05, 0.12), lambda u, b, i=i: "wafer" if int(b * 28 + (i % 2) * 0.5) % 7 else "brown")
        z = 0.62
        for i in range(4):                                                    # the cap floats
            a0, a1 = i * TAU / 4 + TAU / 8, (i + 1) * TAU / 4 + TAU / 8
            r = 0.56
            A, B, C = (r * math.cos(a0), r * math.sin(a0), z), (r * math.cos(a1), r * math.sin(a1), z), (0, 0, z + 0.86)
            m.add([([[A, B], [C, tuple(q + 1e-4 for q in C)]], False, False)], "yellow")
            m.add([([[A, B], [(0, 0, z), (1e-4, 0, z)]], False, False)], "orange")
        m.add(*eye(0.17, (0, -0.32, z + 0.24), (0.0, -1, 0.15), (1.35, 0.6, 0.95), iris=ch(["blue", "red", "green"]), size=0.28))
        for i in range(12):
            a = i * TAU / 12
            if math.sin(a) > -0.55:
                m.add(limb([(0.72 * math.cos(a), 0.1, z + 0.36 + 0.72 * math.sin(a)), (1.02 * math.cos(a), 0.1, z + 0.36 + 1.02 * math.sin(a))], [0.035, 0.02], 8), "yellow")
        m.melt = 0
        view = turn(v(0.25, 0.6), v(0.14, 0.3))
    elif kind == "foil":                                                      # no one shall listen in
        R = _head(100, 90)[0][0]
        m.add([([[(-p[1], -p[0], p[2]) for p in row] for row in R], True, True)], ch(["peach", "pink", "cream", "brown", "lime"]))
        q0 = [v(0, 6) for _ in range(4)]

        def hat(a, b):
            r = (0.66 - 0.6 * a ** 1.15) * (1 + 0.05 * math.sin(11 * TAU * b + q0[0] + 7 * a) + 0.04 * math.sin(17 * TAU * b + q0[1] - 11 * a) + 0.03 * math.sin(23 * a + q0[2]))
            return r * 0.94 * math.cos(TAU * b), 0.07 + r * 1.12 * math.sin(TAU * b), 0.5 + 0.04 * math.sin(5 * TAU * b + q0[3]) * (1 - a) + 1.0 * a
        m.add(_net(hat, 60, 200), "steel")
        for e in (-1, 1):
            m.add(limb([(e * 0.26, 0.05, 1.05), (e * 0.62, 0.05, 1.55), (e * 0.55, 0.05, 1.62), (e * 0.8, 0.05, 1.9)], [0.03, 0.028, 0.028, 0.025], 8), "grey").add(ball(0.08, (e * 0.81, 0.05, 1.93), 12), "red")
            m.add(*eye(0.17, (e * 0.22, -0.5, 0.2), (e * 0.1, -1, 0.05), (1, 0.75, 1.15), iris="blue", size=0.17))
        view = turn(v(-0.45, 0.45), v(0.0, 0.15))
    elif kind == "dish":
        D = [([[(p[0], p[1], p[2]) for p in row] for row in Q], w, k) for Q, w, k in _net(lambda a, b: (1.15 * a * math.cos(TAU * b), 1.15 * a * math.sin(TAU * b), 0.42 * a * a), 40, 110, True, False)]
        D = _tilt(D, 0.95, 0.0)
        m.add(D, lambda u, b: "white" if (int(u * 5) + int(b * 16)) % 2 or u > 0.96 else "steel")
        c, s = math.cos(0.95), math.sin(0.95)
        T = lambda p: (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)
        for i in range(3):
            a = i * TAU / 3 + 0.5
            m.add(limb([T((0.85 * math.cos(a), 0.85 * math.sin(a), 0.24)), T((0, 0, 0.98))], [0.028, 0.028], 8), "grey")
        m.add(ball(0.12, T((0, 0, 1.0)), 14), "red")
        m.add(limb([(0, 0.08, -0.05), (0, 0.2, -0.5), (0, 0.2, -1.0)], [0.16, 0.14, 0.2], 18), "steel")
        m.add(rbox(0, 0.2, -1.15, 0.5, 0.42, 0.14, 0.3, 0.3), "blue")
        for i in range(3):                                                    # what it hears
            r = 0.26 + 0.2 * i
            P = [T((r * math.cos(a), 0.0, 1.35 + 0.16 * i + r * 0.9 * math.sin(a))) for a in [math.pi * (0.2 + 0.6 * q / 14) for q in range(15)]]
            m.add(limb(P, [0.035] * 15, 10), "yellow")
        view = turn(v(-0.55, 0.55), v(0.02, 0.2))
    elif kind == "camera":                                                    # it follows you
        B = rbox(0, 0, 0, 0.36, 0.85, 0.32, 0.2, 0.35)
        m.add(_shift(_tilt(B, 0.28, 0), (0, 0, 0.35)), "white")
        m.add(_shift(_tilt(rbox(0, -0.1, 0.4, 0.44, 0.98, 0.05, 0.2, 0.4), 0.28, 0), (0, 0, 0.35)), "steel")
        c, s = math.cos(0.28), math.sin(0.28)
        P = (0, -0.86 * c, 0.35 - 0.86 * s)
        m.add(*eye(0.27, P, (0, -c, -s), (1, 1, 1), iris="red", size=0.3)).add(_shift(_tilt(ring(0.28, 0.06, 50, 12), math.pi / 2 + 0.28, 0), (0, P[1] - 0.05, P[2])), "grey")
        m.add(ball(0.05, (0.26, P[1] + 0.02, P[2] + 0.26), 10), "red")
        m.add(limb([(0, 0.3, 0.2), (0, 0.55, -0.15), (0, 0.6, -0.6)], [0.1, 0.095, 0.095], 14), "grey").add(limb([(0, 0.6, -0.6), (0, 0.6, -1.5)], [0.11, 0.12], 16), "steel")
        for i in range(3):
            m.add(_shift(ring(0.14, 0.035, 30, 8), (0, 0.6, -0.75 - 0.25 * i)), "grey")
        view = turn(v(-0.75, -0.3) * ch([-1, 1]), v(-0.12, 0.1))
    elif kind == "eyehand":
        N, view = hand("open", rng)
        m.N, m.M, m.melt = list(N), [skin if q == "skin" else "void" if q == "sleeve" else "steel" for q in N.mats], 0.016
        m.add(*eye(0.25, (0.02, -0.07, 0.55), (0, -1, 0.05), (1.3, 0.75, 0.95), iris=ch(["red", "blue", "purple"]), size=0.27))
    elif kind == "slab":                                                      # a black slab with signs that nobody can read
        G = {(i, j) for i in range(9) for j in range(26) if rng.random() < 0.45 and j % 5 != 4 and i % 3 != 2}
        lit = ch(["lime", "red", "yellow", "blue"])
        m.add(rbox(0, 0, 0, 0.62, 0.2, 1.45, 0.06, 0.12), "void")
        m.add(_net(lambda a, b: ((b - 0.5) * 1.0, -0.206, (a - 0.5) * 2.7), 4, 4, False, False), lambda u, b: lit if (int(b * 9), int(u * 26)) in G and 0.12 < (b * 9) % 1 < 0.9 and 0.15 < (u * 26) % 1 < 0.85 else "void")
        for i in range(14):
            a, r = v(0, TAU), v(0.7, 1.15)
            m.add(_egg(v(0.08, 0.22), (r * math.cos(a), 0.6 * r * math.sin(a), -1.5 + v(0, 0.06)), (1.2, 1, 0.7), (v(-1, 1), v(-1, 1)), 7), "grey")
        m.melt = 0
        view = turn(v(0.3, 0.65) * ch([-1, 1]), v(0.05, 0.2))
    else:                                                                     # the moon, with a door in it
        n = 30
        D = [(math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z) for i in range(n) for z in (1 - 2 * (i + 0.5) / n,)]
        Rr = [v(0.09, 0.34) for _ in D]

        def f(a, b):
            d = (math.sin(math.pi * a) * math.cos(TAU * b), math.sin(math.pi * a) * math.sin(TAU * b), -math.cos(math.pi * a))
            h = 0.0
            for c, r in zip(D, Rr):
                q = math.acos(min(1, max(-1, sum(x * y for x, y in zip(c, d))))) / r
                if q < 1.35:
                    h += r * (0.85 * (q ** 4 - 1) * 0.5 if q < 1 else 0.9 * (1.35 - q) / 0.35 * (q - 1) / 0.35)
            return tuple(x * (1 + 0.6 * h) for x in d)
        m.add(_net(f, 90, 170), ch(["grey", "cream", "steel"]))
        if rng.random() < 0.7:
            m.add(_shift(_net(lambda a, b: ((b - 0.5) * 0.42, 0.0, a * 0.62 - 0.05), 2, 2, False, False), (0.1, -1.05, -0.35)), "void")
            m.add(_shift(_net(lambda a, b: ((b - 0.5) * 0.3, 0.0, a * 0.5), 2, 2, False, False), (0.1, -1.07, -0.35)), "yellow")
        view = turn(v(-0.3, 0.3), v(-0.05, 0.2))
    return m.done(view)
