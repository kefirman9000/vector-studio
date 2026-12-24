"""Sticker animals with moods: one small animal, drawn again and again in another temper (own designs).

Every animal is built from the same kit: a big head, a small round body, arms that take a pose, a face that takes a mood and
something to hold. Units: the head sits round (0, -0.42), the feet stand at y = 1."""
import math

from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _polys
from .geoart5 import _off
from .geoart16 import _colors
from .overprint import SC, _to_path, _union
from .refs7 import _info

TAU = math.tau
#       fur, light parts, darker parts, accent
KINDS = {"duck": ("#FFCF3F", "#FFE58A", "#F0A81F", "#FF7A2A"), "capybara": ("#C98A55", "#E5B380", "#8A5636", "#6E4028"), "frog": ("#7CC84A", "#D8F0A0", "#4F9A36", "#F2688A"), "cat": ("#F59A45", "#FFE9CF", "#D9702A", "#F2849A"),
         "croc": ("#4FAF5A", "#F3EB9A", "#2F8048", "#F2688A"), "goat": ("#C4CBE6", "#EEF1FB", "#5A5F86", "#F2A0B4"), "bear": ("#A9714A", "#E8C49C", "#7A4B30", "#4A2A1E"), "penguin": ("#3A4672", "#FFFFFF", "#262F54", "#FFA52E"),
         "bunny": ("#F6EDF2", "#FFFFFF", "#D9C6D6", "#FF9CB6"), "pig": ("#FFB1C1", "#FFD3DC", "#EE8AA2", "#E26B8A"), "axolotl": ("#FFC2D6", "#FFE3EC", "#F48BB0", "#E9558F"), "koala": ("#A7B0C2", "#E4E8F0", "#7A849C", "#3A3F52")}
NAMES = {"duck": "Duck", "capybara": "Capybara", "frog": "Frog", "cat": "Cat", "croc": "Crocodile", "goat": "Goat", "bear": "Bear", "penguin": "Penguin", "bunny": "Bunny", "pig": "Pig", "axolotl": "Axolotl", "koala": "Koala"}
MOODS = ["happy", "laugh", "love", "sleepy", "cry", "angry", "shock", "party", "cool", "coffee", "think", "shy", "music"]
SAY = {"happy": "Happy", "laugh": "Laughing", "love": "In Love", "sleepy": "Sleepy", "cry": "Crying", "angry": "Angry", "shock": "Shocked", "party": "Partying", "cool": "Cool", "coffee": "Drinking Coffee", "think": "Thinking", "shy": "Shy", "music": "Listening To Music"}
GROUND = [("#FFFFFF", ["#FFE3A8", "#CDEBFF", "#FFD3DE", "#D9F2C8", "#E6DAFF"]), ("#FFF4E3", ["#FFD98F", "#B9E3E8", "#FFC3BC", "#CDE6B5", "#D9CCF5"]), ("#DFF3FF", ["#FFFFFF", "#FFF0B8", "#FFD6E4", "#C9F0D6", "#BFDFFF"]), ("#FFE1EA", ["#FFFFFF", "#FFC4D6", "#FFEFB8", "#D6ECFF", "#E5D6FF"]),
          ("#2A2550", ["#4A3F8A", "#2F6A8A", "#8A3F6E", "#3F7A5E", "#8A6A2F"]), ("#FFD84A", ["#FFFFFF", "#FFEFA0", "#FF9E7A", "#8AD8E6", "#FFB8D0"]), ("#C9EFD9", ["#FFFFFF", "#FFF0B0", "#FFC9D2", "#A8DCEB", "#E0D2FA"])]


def curve(P, closed=True, k=8):
    """A smooth line through the points."""
    n = len(P)
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (P[(i + q) % n] for q in (-1, 0, 1, 2)) if closed else (P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)])
        for j in range(k):
            t = j / k
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3) for q in (0, 1)))
    return out if closed else out + [P[-1]]


def oval(x, y, rx, ry=None, rot=0.0, n=56):
    ry = rx if ry is None else ry
    c, s = math.cos(rot), math.sin(rot)
    return [(x + rx * math.cos(t) * c - ry * math.sin(t) * s, y + rx * math.cos(t) * s + ry * math.sin(t) * c) for t in (TAU * i / n for i in range(n))]


def heart(x, y, r, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    P = [(r * 0.062 * 16 * math.sin(t) ** 3, -r * 0.062 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 60 for i in range(60))]
    return [(x + a * c - b * s, y + a * s + b * c) for a, b in P]


def limb(P, w0, w1):
    """A bent arm or leg: round at both ends, w0 wide at the start and w1 at the end."""
    L = curve(P, False, 8)
    n = len(L) - 1
    a, b = [], []
    for i, (x, y) in enumerate(L):
        p, q = L[max(0, i - 1)], L[min(n, i + 1)]
        d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        w = (w0 + (w1 - w0) * i / n) / 2
        a.append((x - (q[1] - p[1]) / d * w, y + (q[0] - p[0]) / d * w))
        b.append((x + (q[1] - p[1]) / d * w, y - (q[0] - p[0]) / d * w))
    t = math.atan2(L[-1][1] - L[-2][1], L[-1][0] - L[-2][0])
    s = math.atan2(L[0][1] - L[1][1], L[0][0] - L[1][0])
    end = [(L[-1][0] + w1 / 2 * math.cos(t + math.pi / 2 - math.pi * i / 10), L[-1][1] + w1 / 2 * math.sin(t + math.pi / 2 - math.pi * i / 10)) for i in range(1, 10)]
    top = [(L[0][0] + w0 / 2 * math.cos(s + math.pi / 2 - math.pi * i / 10), L[0][1] + w0 / 2 * math.sin(s + math.pi / 2 - math.pi * i / 10)) for i in range(1, 10)]
    return a + end + b[::-1] + top


def bent(P, w0, w1):
    """The same arm as many overlapping pieces: a sharp elbow leaves no hole."""
    L = curve(P, False, 9)
    n = len(L) - 1
    out = []
    for i, (x, y) in enumerate(L):
        r = (w0 + (w1 - w0) * i / n) / 2
        out.append(oval(x, y, r, None, 0, 36))
        if i:
            (a, b), q = L[i - 1], (w0 + (w1 - w0) * (i - 1) / n) / 2
            d = math.hypot(x - a, y - b) or 1
            u, w = -(y - b) / d, (x - a) / d
            out.append([(a + u * q, b + w * q), (x + u * r, y + w * r), (x - u * r, y - w * r), (a - u * q, b - w * q)])
    return out


class Toon:
    """Draws in the animal's own units and keeps everything, so a white rim can go underneath."""

    def __init__(o, x, y, s, ink, flip=False, tilt=0.0):
        o.x, o.y, o.s, o.ink, o.f, o.c, o.n = x, y, s, ink, -1 if flip else 1, math.cos(tilt), math.sin(tilt)
        o.w = s * 0.034
        o.L, o.sil, o.free = [], [], False

    def at(o, p):
        a, b = p[0] * o.f, p[1]
        return o.x + (a * o.c - b * o.n) * o.s, o.y + (a * o.n + b * o.c) * o.s

    def ps(o, R):
        return _polys([[o.at(p) for p in r] if r else None for r in R])

    def _add(o, P, fill=None, line=None, w=0.0, rim=True):
        if P:
            o.L.append(Shape(evenodd=True, path=_to_path(P), fill=fill, stroke=line, width=w))
            if rim and fill:
                o.sil.extend(P)

    def flat(o, R, c, rim=False):
        """A plain patch without a line. R is one ring."""
        o._add(o.ps([R]), c, rim=rim)

    def part(o, R, c, dark=None, lift=(0.09, 0.1), w=1.0, only=None):
        """A shape with a shadow along its lower edge and an outline."""
        P = o.ps([R]) if not isinstance(R, list) or not R or not isinstance(R[0], list) else _union(o.ps(R))
        if only:
            P = _clip(P, only, AND)
        o._add(P, c)
        if dark:
            d = (int(-lift[0] * o.s * o.f * SC), int(-lift[1] * o.s * SC))
            o._add(_clip(P, [[(a + d[0], b + d[1]) for a, b in r] for r in P], SUB), dark, rim=False)
        o._add(P, None, o.ink, o.w * w)
        return P

    def line(o, P, w=1.0, c=None):
        """A pen line."""
        Q = [o.at(p) for p in P]
        if o.free:                                                            # loose signs get a rim as well
            r = max(0.02, 0.017 * w)
            for i, (x, y) in enumerate(P):
                o.sil.extend(o.ps([oval(x, y, r, None, 0, 14)]))
                if i:
                    a, b = P[i - 1]
                    d = math.hypot(x - a, y - b) or 1
                    u, z = -(y - b) / d * r, (x - a) / d * r
                    o.sil.extend(o.ps([[(a + u, b + z), (x + u, y + z), (x - u, y - z), (a - u, b - z)]]))
        from .core import polyline
        o.L.append(Shape(polyline(Q), stroke=c or o.ink, width=o.w * w, cap="round", join="round"))

    def out(o, doc, rim=None, layer="Animals"):
        if rim:
            P = _off(_off(_union(o.sil), o.s * 0.13, 1), -o.s * 0.035, 1)                          # round joins, small gaps closed
            P = [r for r in P if len(r) > 2]
            import pyclipper as pc
            P = [r for r in P if pc.Orientation(r)]
            sh = [[(a, b + int(o.s * 0.035 * SC)) for a, b in r] for r in P]
            doc.add("Rims", Shape(evenodd=True, path=_to_path(sh), fill=rim[1]))
            doc.add("Rims", Shape(evenodd=True, path=_to_path(P), fill=rim[0]))
        for s in o.L:
            doc.add(layer, s)


ARMS = {"down": [(-0.34, 0.24), (-0.53, 0.46), (-0.5, 0.68)], "up": [(-0.34, 0.26), (-0.66, 0.16), (-0.86, -0.14)], "hold": [(-0.36, 0.28), (-0.5, 0.54), (-0.2, 0.6)], "hip": [(-0.34, 0.24), (-0.74, 0.42), (-0.4, 0.62)],
        "face": [(-0.36, 0.3), (-0.72, 0.2), (-0.52, -0.1)], "chin": [(-0.36, 0.3), (-0.6, 0.34), (-0.2, 0.12)]}


def _spec(kind):
    """Where the face sits: eyes (half distance, height, size), mouth (height, width), blush height."""
    e = {"duck": (0.2, -0.56, 0.082), "capybara": (0.34, -0.62, 0.066), "frog": (0.3, -0.87, 0.1), "cat": (0.25, -0.46, 0.088), "croc": (0.24, -0.9, 0.094), "goat": (0.25, -0.6, 0.085), "bear": (0.25, -0.55, 0.078),
         "penguin": (0.21, -0.52, 0.082), "bunny": (0.24, -0.44, 0.086), "pig": (0.27, -0.55, 0.078), "axolotl": (0.36, -0.44, 0.074), "koala": (0.27, -0.5, 0.074)}[kind]
    m = {"duck": (-0.3, 0.2), "capybara": (-0.13, 0.15), "frog": (-0.42, 0.34), "cat": (-0.23, 0.13), "croc": (-0.24, 0.3), "goat": (-0.16, 0.13), "bear": (-0.24, 0.13), "penguin": (-0.32, 0.14), "bunny": (-0.21, 0.13),
         "pig": (-0.13, 0.15), "axolotl": (-0.28, 0.17), "koala": (-0.13, 0.14)}[kind]
    b = {"frog": -0.52, "croc": -0.6, "capybara": -0.4, "goat": -0.38, "axolotl": -0.26}.get(kind, -0.3)
    return e, m, b


def _hat(t, y, c1, c2):
    P = [(-0.2, y + 0.04), (0.02, y - 0.5), (0.2, y + 0.02), (0.0, y + 0.08)]
    C = t.part([(-0.2, y + 0.03), (0.02, y - 0.48), (0.2, y + 0.01), (0.1, y + 0.06), (0.0, y + 0.075), (-0.1, y + 0.06)], c1)
    for k in (0.1, 0.27, 0.42):
        S = t.ps([[(-0.3, y - k + 0.05), (0.3, y - k - 0.06), (0.3, y - k + 0.0), (-0.3, y - k + 0.11)]])
        t._add(_clip(S, C, AND), c2, rim=False)
    t._add(C, None, t.ink, t.w)
    t.part(oval(0.02, y - 0.49, 0.07), "#FFFFFF")
    return P


def animal(kind, mood, x, y, s, ink, flip=False, tilt=0.0, col=None):
    """One animal in one mood, as a Toon that still has to be put on the page."""
    A, B, D, E = col or KINDS[kind]
    t = Toon(x, y, s, ink, flip, tilt)
    (ex, ey, er), (my, mw), by = _spec(kind)
    white = "#FFFFFF"
    beak = kind in ("duck", "penguin")
    pose = {"happy": ("up", "down"), "laugh": ("hip", "up"), "love": ("hold", "hold"), "sleepy": ("down", "down"), "cry": ("face", "face"), "angry": ("hip", "hip"), "shock": ("face", "face"), "party": ("up", "up"), "cool": ("hip", "down"),
            "coffee": ("hold", "hold"), "think": ("chin", "hip"), "shy": ("hold", "hold"), "music": ("up", "down")}[mood]
    # ---- behind everything
    if kind == "cat":
        t.part(limb([(0.3, 0.75), (0.72, 0.78), (0.76, 0.4), (0.92, 0.2)], 0.17, 0.15), A, D, (0.03, 0.05))
    elif kind == "croc":
        t.part(curve([(0.2, 0.4), (0.62, 0.72), (0.98, 0.66), (1.12, 0.4), (1.1, 0.8), (0.78, 1.02), (0.2, 0.98)]), A, D, (0.03, 0.07))
        for q, r in ((0.66, 0.68), (0.88, 0.64)):
            t.part([(q - 0.08, r + 0.03), (q + 0.03, r - 0.11), (q + 0.1, r - 0.01)], D)
    elif kind == "axolotl":
        t.part(curve([(0.2, 0.55), (0.6, 0.72), (0.95, 0.5), (0.98, 0.82), (0.6, 0.98), (0.2, 0.95)]), B, D, (0.02, 0.05))
    elif kind == "bunny":
        t.part(oval(0.44, 0.8, 0.14), white)
    elif kind == "pig":
        t.line([(0.42 + 0.07 * q / 10 + 0.06 * math.cos(q * 0.62), 0.7 - q * 0.004 + 0.07 * math.sin(q * 0.62)) for q in range(18)], 1.6, D)
    elif kind == "duck":
        t.part(curve([(0.3, 0.55), (0.62, 0.5), (0.76, 0.32), (0.74, 0.66), (0.4, 0.9)]), A, D, (0.03, 0.05))
    # ---- legs and feet
    fc = {"duck": E, "penguin": E, "goat": D, "capybara": D, "axolotl": A}.get(kind, A)
    for q in (-1, 1):
        if beak:
            t.part(curve([(q * 0.2 - 0.02, 0.86), (q * 0.2 + 0.13, 0.94), (q * 0.2 + 0.17, 1.04), (q * 0.2, 1.05), (q * 0.2 - 0.17, 1.04), (q * 0.2 - 0.14, 0.94)]), fc, mix(fc, ink, 0.2), (0.0, 0.05))
        else:
            t.part(oval(q * 0.22, 0.94, 0.175, 0.115), fc, mix(fc, ink, 0.18), (0.02, 0.05))
    # ---- body
    wide = {"capybara": 1.14, "bear": 1.08, "pig": 1.12, "penguin": 1.1, "goat": 0.94, "bunny": 0.92, "axolotl": 0.9}.get(kind, 1.0)
    body = t.part(curve([(0, -0.02), (0.3 * wide, 0.12), (0.44 * wide, 0.5), (0.36 * wide, 0.86), (0, 0.97), (-0.36 * wide, 0.86), (-0.44 * wide, 0.5), (-0.3 * wide, 0.12)]), A, D, (0.1, 0.05))
    if kind not in ("capybara", "goat"):
        b = _clip(t.ps([oval(0, 0.6, 0.27 * wide, 0.34)]), body, AND)
        t._add(b, B, rim=False)
        if kind == "croc":
            for q in (0.42, 0.55, 0.68, 0.81):
                t.line([(-0.2, q), (0, q + 0.02), (0.2, q)], 0.55, D)
    elif kind == "goat":
        t.line([(-0.06, 0.4), (0.0, 0.47), (0.05, 0.4), (0.1, 0.45)], 0.8)
    else:
        for q in ((-0.24, 0.34), (0.26, 0.5), (-0.1, 0.72), (0.18, 0.78)):
            t.line([q, (q[0] + 0.05, q[1] + 0.05)], 0.6, D)
    t._add(body, None, ink, t.w)
    front = []

    def arm(side, how, w0=0.19):
        P = [(p[0] * (1 if side < 0 else -1), p[1]) for p in ARMS[how]]
        if beak:
            t.part(bent(P, 0.23, 0.15), A if kind == "duck" else D, mix(A, ink, 0.18) if kind == "duck" else None, (0.03, 0.04))
        else:
            t.part(bent(P, w0, 0.18), A, D, (0.03, 0.045))
            if kind == "goat":
                a = P[-1]
                t.part(oval(a[0], a[1], 0.1), D)
    for side, how in zip((-1, 1), pose):
        if how in ("hold", "face", "chin"):
            front.append((side, how))
        else:
            arm(side, how)
    # ---- ears, horns and the like, then the head
    if kind == "cat":
        for q in (-1, 1):
            t.part(curve([(q * 0.56, -0.5), (q * 0.6, -1.0), (q * 0.36, -0.98), (q * 0.12, -0.86)], True, 6), A, D, (0.02, 0.03))
            t.flat(curve([(q * 0.48, -0.72), (q * 0.52, -0.92), (q * 0.36, -0.9), (q * 0.28, -0.82)]), E)
    elif kind in ("bear", "capybara"):
        r, ux, uy = (0.19, 0.44, -0.88) if kind == "bear" else (0.125, 0.4, -0.92)
        for q in (-1, 1):
            t.part(oval(q * ux, uy, r), A, D, (0.02, 0.03))
            t.flat(oval(q * ux, uy + 0.01, r * 0.55), D if kind == "capybara" else B)
    elif kind == "koala":
        for q in (-1, 1):
            t.part(curve([(q * 0.42, -0.98), (q * 0.7, -1.02), (q * 0.86, -0.8), (q * 0.82, -0.56), (q * 0.6, -0.44), (q * 0.4, -0.6)]), A, D, (0.03, 0.05))
            t.flat(curve([(q * 0.52, -0.88), (q * 0.68, -0.9), (q * 0.75, -0.74), (q * 0.7, -0.6), (q * 0.52, -0.62)]), B)
    elif kind == "bunny":
        for q in (-1, 1):
            bend = mood in ("sleepy", "cry", "shy") and q == 1
            P = [(q * 0.12, -0.86), (q * 0.14, -1.3), (q * 0.26, -1.52), (q * 0.4, -1.3), (q * 0.36, -0.84)] if not bend else [(q * 0.12, -0.86), (q * 0.2, -1.22), (q * 0.44, -1.32), (q * 0.74, -1.1), (q * 0.82, -0.86), (q * 0.64, -0.96), (q * 0.38, -0.84)]
            t.part(curve(P), A, D, (0.03, 0.03))
            t.flat(curve([(q * 0.2, -0.92), (q * 0.21, -1.24), (q * 0.27, -1.38), (q * 0.33, -1.24), (q * 0.3, -0.92)]) if not bend else curve([(q * 0.22, -0.94), (q * 0.29, -1.14), (q * 0.44, -1.22), (q * 0.66, -1.06), (q * 0.42, -1.04), (q * 0.33, -0.92)]), E)
    elif kind == "goat":
        for q in (-1, 1):
            t.part(curve([(q * 0.4, -0.72), (q * 0.7, -0.86), (q * 0.86, -0.7), (q * 0.66, -0.58), (q * 0.42, -0.56)]), A, D, (0.02, 0.04))
            h = t.part(curve([(q * 0.1, -0.88), (q * 0.16, -1.24), (q * 0.4, -1.5), (q * 0.5, -1.44), (q * 0.38, -1.22), (q * 0.32, -0.9)]), D, mix(D, ink, 0.4), (0.03, 0.03))
            for k in (-1.0, -1.12, -1.24):
                t._add(_clip(t.ps([[(q * 0.02, k), (q * 0.6, k - 0.05), (q * 0.6, k - 0.025), (q * 0.02, k + 0.025)]]), h, AND), ink, rim=False)
    elif kind == "pig":
        for q in (-1, 1):
            t.part(curve([(q * 0.2, -0.9), (q * 0.46, -1.08), (q * 0.64, -1.0), (q * 0.6, -0.72), (q * 0.44, -0.72)]), A, D, (0.02, 0.05))
    elif kind == "axolotl":
        for q in (-1, 1):
            for a, L in ((-0.62, 0.42), (-0.12, 0.46), (0.36, 0.4)):
                b0 = (q * 0.5, -0.46 + a * 0.32)
                tip = (b0[0] + q * L * math.cos(a), b0[1] + L * math.sin(a))
                n = (-(tip[1] - b0[1]) * 0.24, (tip[0] - b0[0]) * 0.24)
                t.part(curve([b0, ((b0[0] + tip[0]) / 2 + n[0], (b0[1] + tip[1]) / 2 + n[1]), tip, ((b0[0] + tip[0]) / 2 - n[0], (b0[1] + tip[1]) / 2 - n[1])]), E, mix(E, ink, 0.25), (0.0, 0.03))
    elif kind == "duck":
        t.part(curve([(-0.1, -0.92), (-0.2, -1.14), (-0.02, -1.1), (0.04, -1.3), (0.14, -1.1), (0.28, -1.08), (0.12, -0.9)]), A, D, (0.02, 0.02))
    HEAD = {"duck": [(0, -1.02), (0.36, -0.92), (0.56, -0.6), (0.5, -0.24), (0.28, -0.02), (0, 0.05)], "capybara": [(0, -0.98), (0.4, -0.96), (0.56, -0.74), (0.6, -0.4), (0.5, -0.02), (0, 0.08)],
            "frog": [(0, -0.84), (0.42, -0.84), (0.7, -0.58), (0.68, -0.26), (0.42, -0.02), (0, 0.04)], "cat": [(0, -1.0), (0.36, -0.92), (0.64, -0.56), (0.6, -0.22), (0.34, 0.0), (0, 0.05)],
            "croc": [(0, -0.82), (0.36, -0.86), (0.56, -0.62), (0.66, -0.3), (0.5, 0.0), (0, 0.08)], "goat": [(0, -0.94), (0.34, -0.9), (0.48, -0.62), (0.4, -0.24), (0.26, 0.02), (0, 0.08)],
            "bear": [(0, -1.03), (0.36, -0.93), (0.64, -0.56), (0.6, -0.22), (0.34, 0.01), (0, 0.06)], "penguin": [(0, -1.02), (0.4, -0.92), (0.6, -0.56), (0.56, -0.2), (0.32, 0.0), (0, 0.05)],
            "bunny": [(0, -0.99), (0.34, -0.9), (0.6, -0.52), (0.58, -0.2), (0.34, 0.0), (0, 0.05)], "pig": [(0, -1.0), (0.37, -0.91), (0.66, -0.54), (0.62, -0.18), (0.36, 0.02), (0, 0.07)],
            "axolotl": [(0, -0.89), (0.4, -0.83), (0.72, -0.5), (0.68, -0.2), (0.4, 0.0), (0, 0.04)], "koala": [(0, -1.03), (0.35, -0.93), (0.6, -0.56), (0.58, -0.2), (0.34, 0.02), (0, 0.07)]}[kind]
    ring = curve(HEAD + [(-a, b) for a, b in HEAD[-2:0:-1]])
    if kind in ("frog", "croc"):                                              # eyes stand up on the head
        head = t.part([ring] + [oval(q * ex, ey, er + 0.1) for q in (-1, 1)], A, D, (0.09, 0.07))
    else:
        head = t.part(ring, A, D, (0.09, 0.07))
    patch = lambda R, c: t._add(_clip(t.ps([R]), head, AND), c, rim=False)
    # ---- marks on the face
    if kind == "penguin":
        P = _clip(_union(t.ps([oval(-0.2, -0.46, 0.27, 0.34), oval(0.2, -0.46, 0.27, 0.34), oval(0, -0.22, 0.38, 0.24)])), head, AND)
        t._add(P, B, rim=False)
    elif kind == "cat":
        patch(curve([(-0.3, -0.1), (-0.12, -0.36), (0.12, -0.36), (0.3, -0.1), (0, 0.1)]), B)
        for q in (-0.15, 0, 0.15):
            patch(limb([(q, -1.0), (q * 0.75, -0.78)], 0.08, 0.045), D)
        for q in (-1, 1):
            patch(limb([(q * 0.7, -0.44), (q * 0.5, -0.4)], 0.07, 0.03), D)
            patch(limb([(q * 0.7, -0.3), (q * 0.5, -0.28)], 0.07, 0.03), D)
    elif kind == "goat":
        patch(curve([(-0.24, -0.02), (-0.28, -0.3), (0, -0.42), (0.28, -0.3), (0.24, -0.02), (0, 0.14)]), B)
        t.part(curve([(-0.1, 0.04), (0.1, 0.04), (0.06, 0.2), (0.0, 0.3), (-0.05, 0.2)]), B)
    elif kind == "koala":
        patch(curve([(-0.24, -0.02), (-0.3, -0.18), (0, -0.24), (0.3, -0.18), (0.24, -0.02), (0, 0.1)]), B)
    elif kind == "croc":
        patch(curve([(-0.62, -0.14), (-0.3, -0.2), (0, -0.17), (0.3, -0.2), (0.62, -0.14), (0.5, 0.2), (-0.5, 0.2)]), B)
    elif kind == "frog":
        patch(curve([(-0.62, -0.2), (-0.3, -0.24), (0, -0.2), (0.3, -0.24), (0.62, -0.2), (0.5, 0.2), (-0.5, 0.2)]), B)
    elif kind == "axolotl":
        for q in ((-0.2, -0.72), (0.12, -0.76), (0.26, -0.66)):
            patch(oval(*q, 0.025), D)
    t._add(head, None, ink, t.w)
    if kind == "cat":
        for q in (-1, 1):
            for k in (0, 0.09):
                t.line([(q * 0.42, -0.24 + k), (q * 0.76, -0.28 + k * 1.7)], 0.55)
    # ---- muzzle and nose
    if kind == "bear":
        t.part(oval(0, -0.24, 0.25, 0.19), B, None, w=0.7)
        t.flat(oval(0, -0.35, 0.095, 0.065), E)
        t.flat(oval(-0.03, -0.37, 0.025, 0.016), white)
    elif kind == "capybara":
        t.part(curve([(-0.24, -0.52), (0, -0.56), (0.24, -0.52), (0.33, -0.26), (0.24, -0.03), (0, 0.0), (-0.24, -0.03), (-0.33, -0.26)]), D, None, w=0.8)
        for q in (-1, 1):
            t.flat(oval(q * 0.12, -0.42, 0.05, 0.034, q * 0.4), ink)
    elif kind == "pig":
        t.part(oval(0, -0.33, 0.2, 0.135), mix(A, E, 0.45), None, w=0.8)
        for q in (-1, 1):
            t.flat(oval(q * 0.075, -0.33, 0.03, 0.05), mix(E, ink, 0.45))
    elif kind == "koala":
        t.part(curve([(0, -0.52), (0.115, -0.46), (0.125, -0.28), (0, -0.2), (-0.125, -0.28), (-0.115, -0.46)]), E, None, w=0.6)
        t.flat(oval(-0.04, -0.42, 0.03, 0.05, 0.2), mix(E, white, 0.55))
    elif kind in ("cat", "bunny"):
        t.flat(curve([(-0.065, my - 0.12), (0.065, my - 0.12), (0, my - 0.055)]), E if kind == "bunny" else mix(E, ink, 0.12))
    elif kind == "goat":
        for q in (-1, 1):
            t.line([(q * 0.05, -0.28), (q * 0.1, -0.31)], 1.1)
    elif kind in ("frog", "croc", "axolotl"):
        z = {"frog": -0.6, "croc": -0.62, "axolotl": -0.4}[kind]
        for q in (-1, 1):
            t.flat(oval(q * (0.05 if kind != "croc" else 0.12), z, 0.018 if kind != "croc" else 0.03, 0.013 if kind != "croc" else 0.045), mix(D, ink, 0.6))
    # ---- mouth
    red, tongue = "#8A1F35", "#FF7F92"
    how = {"happy": "open", "laugh": "wide", "love": "smile", "sleepy": "oh", "cry": "wail", "angry": "grit", "shock": "gasp", "party": "wide", "cool": "smirk", "coffee": "smile", "think": "flat", "shy": "small", "music": "smile"}[mood]
    mc = white if kind == "capybara" else ink                                 # a dark snout needs a light line

    def mouth(y, w):
        k = w
        if how in ("open", "wide", "wail"):
            h = {"open": 0.85, "wide": 1.25, "wail": 1.0}[how] * w
            top = -0.02
            R = curve([(-k, y + top), (0, y + top + 0.02), (k, y + top), (k * 0.72, y + h * 0.7), (0, y + h), (-k * 0.72, y + h * 0.7)]) if how != "wail" else curve([(-k * 0.9, y + h * 0.85), (-k * 0.62, y + 0.1 * h), (0, y - 0.1 * h), (k * 0.62, y + 0.1 * h), (k * 0.9, y + h * 0.85), (0, y + h * 0.7)])
            M = t.ps([R])
            t._add(M, red, rim=False)
            t._add(_clip(t.ps([oval(0, y + h * (1.0 if how != "wail" else 0.85), k * 0.6, h * 0.42)]), M, AND), tongue, rim=False)
            t._add(M, None, ink, t.w * 0.9)
        elif how in ("oh", "gasp"):
            z = 0.42 if how == "oh" else 0.7
            M = t.ps([oval(0, y + 0.04, w * z * 0.8, w * z)])
            t._add(M, red, ink, t.w * 0.8, rim=False)
        elif how == "grit":
            R = [(-k, y + 0.1), (-k * 0.6, y), (k * 0.6, y), (k, y + 0.1), (k * 0.7, y + 0.12), (-k * 0.7, y + 0.12)]
            t._add(t.ps([curve(R)]), white, ink, t.w * 0.8, rim=False)
            for q in (-0.35, 0, 0.35):
                t.line([(q * k, y + 0.0), (q * k, y + 0.115)], 0.55)
        elif how == "smirk":
            t.line(curve([(-k * 0.8, y + 0.03), (0, y + 0.075), (k * 0.8, y + 0.0), (k * 1.0, y - 0.05)], False), 1.0, mc)
        elif how == "flat":
            t.line([(-k * 0.55, y + 0.05), (k * 0.5, y + 0.02)], 1.0, mc)
        else:
            z = 0.55 if how == "small" else 1.0
            if kind in ("cat", "bunny", "bear", "koala", "pig", "capybara", "goat"):
                t.line(curve([(-k * z, y - 0.02), (-k * 0.55 * z, y + 0.055), (0, y - 0.02)], False), 1.0, mc)
                t.line(curve([(0, y - 0.02), (k * 0.55 * z, y + 0.055), (k * z, y - 0.02)], False), 1.0, mc)
            else:
                t.line(curve([(-k * z, y - 0.03), (-k * 0.5 * z, y + 0.06), (0, y + 0.085), (k * 0.5 * z, y + 0.06), (k * z, y - 0.03)], False), 1.0, mc)
    if beak:
        y, w = my - 0.05, mw * 1.25
        deep = mix(E, "#A02A10", 0.35)
        if how in ("open", "wide", "wail", "gasp", "oh"):
            h = {"open": 0.2, "wide": 0.28, "wail": 0.24, "gasp": 0.24, "oh": 0.12}[how]
            M = t.part(curve([(-w * 0.8, y), (0, y + 0.02), (w * 0.8, y), (w * 0.55, y + h * 0.8), (0, y + h), (-w * 0.55, y + h * 0.8)]), red)
            t._add(_clip(t.ps([oval(0, y + h * 0.85, w * 0.5, h * 0.42)]), M, AND), tongue, rim=False)
            t._add(M, None, deep, t.w * 1.2)
            t._add(M, None, ink, t.w * 0.8)
        elif how == "grit":
            t.part(curve([(-w * 0.75, y + 0.09), (0, y + 0.03), (w * 0.75, y + 0.09), (w * 0.4, y + 0.13), (0, y + 0.12), (-w * 0.4, y + 0.13)]), deep)
        else:
            t.part(curve([(-w * 0.66, y + 0.01), (0, y + 0.03), (w * 0.66, y + 0.01), (w * 0.4, y + 0.1), (0, y + 0.12), (-w * 0.4, y + 0.1)]), deep)
        up = -0.03 if how in ("smile", "small", "open", "wide", "smirk") else 0.05
        t.part(curve([(-w, y + up * 0.6), (-w * 0.5, y - 0.07), (0, y - 0.115), (w * 0.5, y - 0.07), (w, y + up * 0.6), (w * 0.5, y + 0.035), (0, y + 0.05), (-w * 0.5, y + 0.035)]), E, mix(E, "#A02A10", 0.2), (0.0, 0.05))
        for q in (-1, 1):
            t.line([(q * 0.045, y - 0.055), (q * 0.055, y - 0.045)], 0.8)
    else:
        mouth(my, mw)
        if kind == "croc" and how in ("smile", "smirk", "flat", "small", "open", "wide"):          # two teeth
            for q in (-1, 1):
                t._add(t.ps([[(q * mw * 0.62, my - 0.005 + (0.04 if how in ("smile",) else 0)), (q * mw * 0.36, my + (0.06 if how == "smile" else 0.0)), (q * mw * 0.48, my + 0.12)]]), white, ink, t.w * 0.55, rim=False)
        if kind == "bunny" and how in ("smile", "small", "smirk", "flat"):
            t._add(t.ps([[(-0.045, my + 0.0), (0.045, my + 0.0), (0.04, my + 0.09), (-0.04, my + 0.09)]]), white, ink, t.w * 0.6, rim=False)
    # ---- blush
    if mood in ("happy", "love", "shy", "party", "coffee", "laugh", "music", "sleepy"):
        bx = ex + {"frog": 0.2, "croc": 0.2, "axolotl": 0.12, "capybara": 0.1}.get(kind, 0.16)
        r = 0.1 if mood in ("shy", "love") else 0.075
        c = mix(A if kind != "penguin" else B, "#FF5A7A", 0.55 if mood in ("shy", "love") else 0.42)
        for q in (-1, 1):
            patch(oval(q * bx, by, r * 1.25, r * 0.78), c)
    # ---- eyes
    up = kind in ("frog", "croc")
    look = {"happy": "dot", "laugh": "arc", "love": "heart", "sleepy": "shut", "cry": "squeeze", "angry": "mad", "shock": "round", "party": "wink", "cool": "glasses", "coffee": "arc", "think": "upward", "shy": "aside", "music": "shut"}[mood]
    for q in (-1, 1):
        x0 = q * ex
        k = look
        if k == "wink":
            k = "arc" if q == 1 else "dot"
        if up and k in ("dot", "mad", "round", "upward", "aside"):
            t._add(t.ps([oval(x0, ey, er * 1.2)]), white, ink, t.w * 0.7, rim=False)
        if k in ("dot", "upward", "aside", "mad"):
            dx, dy = {"upward": (0.03, -0.04), "aside": (0.04, 0.03), "mad": (-q * 0.015, 0.01)}.get(k, (0, 0))
            r = er * (0.78 if up else 1.0)
            if not up and k in ("upward", "aside"):
                t._add(t.ps([oval(x0, ey, er * 1.35, er * 1.5)]), white, ink, t.w * 0.7, rim=False)
                r = er * 0.85
            t.flat(oval(x0 + dx, ey + dy, r * 0.92, r * 1.18), "#1C1622")
            t.flat(oval(x0 + dx - r * 0.3, ey + dy - r * 0.45, r * 0.34, r * 0.4), white)
            t.flat(oval(x0 + dx + r * 0.32, ey + dy + r * 0.45, r * 0.16), white)
        elif k in ("arc", "shut"):
            d = -1 if k == "arc" else 1
            t.line([(x0 + er * 1.15 * math.cos(a), ey + 0.02 * d + d * er * 0.8 * math.sin(a)) for a in (math.pi * i / 12 for i in range(13))], 1.35)
            if k == "shut":
                t.line([(x0 + q * er * 1.0, ey + er * 0.5), (x0 + q * er * 1.45, ey + er * 0.85)], 1.0)
        elif k == "heart":
            t.part(heart(x0, ey, er * 1.65, q * 0.1), "#F2304F", None, w=0.7)
            t.flat(oval(x0 - er * 0.65, ey - er * 0.6, er * 0.24, er * 0.32, 0.5), "#FFC2CE")
        elif k == "squeeze":
            t.line([(x0 + q * er * 1.0, ey - er * 0.85), (x0 - q * er * 0.8, ey), (x0 + q * er * 1.0, ey + er * 0.85)], 1.35)
        elif k == "round":
            t._add(t.ps([oval(x0, ey, er * 1.55, er * 1.75)]), white, ink, t.w * 0.8, rim=False)
            t.flat(oval(x0, ey, er * 0.42), "#1C1622")
        if mood == "angry":
            t.line([(x0 - q * er * 1.3, ey - er * 0.75), (x0 + q * er * 1.3, ey - er * 1.75)], 2.0)
        elif mood in ("cry", "shock", "shy"):
            h = 2.1 if mood != "shock" else 2.5
            t.line([(x0 - q * er * 0.9, ey - er * (h + 0.35)), (x0 + q * er * 0.9, ey - er * h * 0.86)], 1.2)
        elif mood == "think":
            t.line([(x0 - er * 0.9, ey - er * (2.3 if q > 0 else 1.8)), (x0 + er * 0.9, ey - er * (2.5 if q > 0 else 1.8))], 1.2)
    if look == "glasses":
        W = ex + er * 2.1
        z = ey
        t.part(curve([(-W, z - 0.12), (-W * 0.5, z - 0.13), (0, z - 0.09), (W * 0.5, z - 0.13), (W, z - 0.12), (W * 0.94, z + 0.07), (W * 0.62, z + 0.16), (W * 0.28, z + 0.1), (0, z - 0.02), (-W * 0.28, z + 0.1), (-W * 0.62, z + 0.16), (-W * 0.94, z + 0.07)]), "#241F3A", None)
        for q in (-0.62, 0.42):
            t.flat([(q * W, z - 0.08), (q * W + 0.08, z - 0.08), (q * W - 0.02, z + 0.08), (q * W - 0.09, z + 0.07)], "#8F9BE8")
    # ---- things
    t.free = mood in ("sleepy", "music", "shock", "laugh", "angry", "coffee")
    drop = lambda x, y, r, a=0.0: [(x + (px * math.cos(a) - py * math.sin(a)) * r, y + (px * math.sin(a) + py * math.cos(a)) * r) for px, py in curve([(0, -1.5), (0.55, -0.3), (0.72, 0.4), (0, 1.0), (-0.72, 0.4), (-0.55, -0.3)])]
    blue = "#6EC6F5"
    top = {"bunny": -1.0, "goat": -1.0, "duck": -1.12, "frog": -0.88, "croc": -0.86, "axolotl": -0.86}.get(kind, -0.99)
    if mood == "cry":
        for q in (-1, 1):
            t.part(curve([(q * (ex - 0.05), ey + 0.1), (q * (ex + 0.07), ey + 0.09), (q * (ex + 0.15), by + 0.12), (q * (ex + 0.12), by + 0.26), (q * (ex - 0.02), by + 0.22)]), blue, None, w=0.7)
            t.part(drop(q * 0.82, -0.66, 0.075, q * 0.6), blue, None, w=0.7)
    elif mood == "laugh":
        for q in (-1, 1):
            t.part(drop(q * (ex + 0.24), ey - 0.02, 0.06, q * 1.1), blue, None, w=0.7)
            for k in (0, 1, 2):
                a = -0.5 - k * 0.32
                t.line([(q * 0.84 * math.cos(a), -0.5 + 0.86 * math.sin(a)), (q * 0.97 * math.cos(a), -0.5 + 1.0 * math.sin(a))], 1.1)
    elif mood == "sleepy":
        for i, (x1, y1, r) in enumerate(((0.76, -0.98, 0.065), (0.92, -1.17, 0.09), (1.1, -1.42, 0.12))):
            t.line([(x1 - r, y1 - r), (x1 + r, y1 - r), (x1 - r, y1 + r), (x1 + r, y1 + r)], 1.3 + i * 0.25)
    elif mood == "angry":
        cx, cy = 0.8, -1.08
        for q in range(4):
            a = q * TAU / 4 + 0.4
            u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            t.line(curve([(cx + u[0] * 0.17 + w[0] * 0.05, cy + u[1] * 0.17 + w[1] * 0.05), (cx + u[0] * 0.055 + w[0] * 0.055, cy + u[1] * 0.055 + w[1] * 0.055), (cx + u[0] * 0.05 + w[0] * 0.17, cy + u[1] * 0.05 + w[1] * 0.17)], False), 1.7, "#E8263F")
        for q in (-1, 1):
            t.part(curve([(q * 0.74, -0.5), (q * 0.9, -0.62), (q * 1.04, -0.5), (q * 1.02, -0.36), (q * 0.84, -0.36)]), white, None, w=0.7)
    elif mood == "shock":
        for a in ((-2.35, -1.95, -1.2, -0.8) if kind not in ("bunny", "goat") else (-2.9, -2.6, -0.54, -0.24)):
            t.line([(0.92 * math.cos(a), -0.5 + 0.8 * math.sin(a)), (1.14 * math.cos(a), -0.5 + 1.02 * math.sin(a))], 1.6)
    elif mood == "love":
        for x1, y1, r, a in ((-0.8, -0.86, 0.13, -0.3), (0.86, -0.98, 0.17, 0.3), (0.96, -0.5, 0.09, 0.2), (-0.98, -0.5, 0.08, -0.2)):
            t.part(heart(x1, y1, r, a), "#FF5A7A", None, w=0.7)
        t.part(heart(0, 0.5, 0.36), "#F2304F", "#C41638", (0.05, 0.06))
        t.flat(oval(-0.17, 0.36, 0.045, 0.085, 0.7), "#FFB3C1")
    elif mood == "party":
        _hat(t, top + 0.08, "#7A4BE0", "#FFD84A")
        cs = ["#FF4F6E", "#2FB7E8", "#FFC21F", "#4CC76A", "#A05AF0"]
        for i, (x1, y1) in enumerate(((-0.62, -1.2), (-0.96, -0.72), (0.6, -1.26), (1.02, -0.62), (0.92, -1.02), (-0.4, -1.42), (-1.04, 0.2), (1.06, 0.14), (0.36, -1.5))):
            a = i * 1.3
            c, s_ = math.cos(a), math.sin(a)
            t.part([(x1 + (u * c - w * s_), y1 + (u * s_ + w * c)) for u, w in ((-0.07, -0.035), (0.07, -0.035), (0.07, 0.035), (-0.07, 0.035))], cs[i % 5], None, w=0.55)
    elif mood == "coffee":
        t.part(curve([(0.16, 0.42), (0.36, 0.4), (0.36, 0.64), (0.16, 0.66)]) , white, None, w=0.9)
        t._add(t.ps([curve([(0.17, 0.48), (0.28, 0.475), (0.28, 0.575), (0.17, 0.59)])]), B if kind not in ("capybara", "goat") else A, ink, t.w * 0.7, rim=False)
        t.part([(-0.22, 0.32), (0.22, 0.32)] + curve([(0.22, 0.32), (0.19, 0.66), (0.1, 0.76), (-0.1, 0.76), (-0.19, 0.66), (-0.22, 0.32)], False), "#FF6A5A", "#D9443A", (0.06, 0.03))
        t.part(oval(0, 0.32, 0.22, 0.05), "#6E3B22", None, w=0.9)
        t.flat(heart(0, 0.54, 0.09), white)
        for q in (-0.09, 0.09):
            t.line(curve([(q + 0.55, 0.1), (q + 0.6, 0.0), (q + 0.52, -0.08), (q + 0.58, -0.18)], False), 1.1, mix(ink, white, 0.4))
    elif mood == "think":
        from .geoart5 import _letter
        for x1, y1, h, a in ((0.78, -1.02, 0.46, 0.18), (1.04, -0.62, 0.28, 0.3)):
            P = _letter("?", "fredoka")[0]
            xs = [p[0] / SC for r in P for p in r]
            mx, k = (min(xs) + max(xs)) / 2, h / 1000
            c, s_ = math.cos(a), math.sin(a)
            Q = [[tuple(int(z * SC) for z in t.at((x1 + ((u / SC - mx) * c - (w / SC - 500) * s_) * k * t.f, y1 + ((u / SC - mx) * s_ * 1 + (w / SC - 500) * c) * k))) for u, w in r] for r in P]
            t._add(Q, "#4F8DF7", ink, t.w * 0.8)
    elif mood == "shy":
        t.line([(0.0, 0.92), (0.02, 0.5), (0.0, 0.34)], 1.8, "#3E9A4E")
        t.flat(curve([(0.01, 0.74), (0.12, 0.64), (0.2, 0.68), (0.1, 0.76)]), "#55B85F")
        for i in range(6):
            t.part(oval(0.0 + 0.1 * math.cos(TAU * i / 6), 0.3 + 0.1 * math.sin(TAU * i / 6), 0.07), "#FF8FB3" if kind != "pig" else "#8FB8FF", None, w=0.6)
        t.part(oval(0, 0.3, 0.06), "#FFD84A", None, w=0.6)
    elif mood == "music":
        hx = max(p[0] for p in HEAD) + 0.02
        ty = min(p[1] for p in HEAD) - 0.04
        L = [(hx * math.cos(a), -0.48 + (0.48 + ty) * math.sin(a)) for a in (math.pi * i / 24 for i in range(25))]
        t.part(limb(L[::3], 0.11, 0.11), "#FF5A7A", None)
        for q in (-1, 1):
            t.part(oval(q * (hx + 0.01), -0.4, 0.1, 0.19), "#3A2F6B", None)
            t.part(oval(q * (hx + 0.08), -0.4, 0.065, 0.15), "#FF5A7A", None)
        for x1, y1, r in ((-0.96, -1.0, 0.075), (1.0, -1.08, 0.09)):
            t.part([oval(x1, y1, r, r * 0.8, -0.3)], ink)
            t.line([(x1 + r * 0.85, y1 - r * 0.1), (x1 + r * 0.95, y1 - r * 3.6), (x1 + r * 2.4, y1 - r * 2.8)], 1.5)
    t.free = False
    for side, how in front:
        arm(side, how)
    return t


def mood_animals(rng, W, H, pal=None):
    bg, spots = _colors(rng, GROUND)
    doc = Doc(W, H, bg)
    ch, v = rng.choice, rng.uniform
    dark = luminance(bg) < 0.2
    ink = "#2A1B2E"
    r = W / H
    n, nx = ch([(6, 3), (8, 4), (12, 4)]) if r > 1.2 else ch([(6, 2), (6, 2), (12, 3)]) if r < 0.85 else ch([(4, 2), (9, 3), (9, 3)])
    ny = math.ceil(n / nx)
    how = ch(["one", "one", "one", "mood", "mix"])
    K = rng.sample(list(KINDS), len(KINDS))
    M = rng.sample(MOODS, len(MOODS))
    if how == "one":
        L = [(K[0], q) for q in M[:n]]
    elif how == "mood":
        L = [(k, M[0]) for k in (K * 2)[:n]]
    else:
        L = [((K * 2)[i], (M * 2)[i]) for i in range(n)]
    cw, chh = W / nx, H / ny
    s = min(cw / 2.75, chh / 2.95)
    rim = ch([None, ("#FFFFFF", mix(bg, "#000000", 0.16)), ("#FFFFFF", mix(bg, "#000000", 0.16))]) if not dark else ("#FFFFFF", mix(bg, "#000000", 0.3))
    back = ch(["disc", "blob", "none"]) if rim is None else ch(["none", "none", "disc"])
    for i, (k, q) in enumerate(L):
        x, y = cw * (i % nx + 0.5), chh * (i // nx + 0.5) + s * 0.22
        c = spots[i % len(spots)]
        if back == "disc":
            doc.add("Spots", Shape(polygon(oval(x, y - s * 0.12, s * 1.12, None, 0, 90)), fill=c))
        elif back == "blob":
            w = [1.12 + 0.12 * math.sin(3 * a + i) for a in (TAU * j / 14 for j in range(14))]
            doc.add("Spots", Shape(polygon(curve([(x + s * e * math.cos(TAU * j / 14), y - s * 0.12 + s * e * math.sin(TAU * j / 14)) for j, e in enumerate(w)])), fill=c))
        if rim is None:
            doc.add("Spots", Shape(polygon(oval(x, y + s * 1.03, s * 0.56, s * 0.075)), fill=mix(c if back != "none" else bg, "#000000", 0.14)))
        animal(k, q, x, y, s, ink, rng.random() < 0.5 and q not in ("sleepy", "music"), v(-0.05, 0.05)).out(doc, rim)
    if how == "one":
        nm = NAMES[K[0]]
        title = f"Cute Cartoon {nm} Character Sticker Set, {SAY[M[0]]}, {SAY[M[1]]}, {SAY[M[2]]} And More Moods, Funny Animal Expressions"
        words = [f"Cute {nm} Stickers", f"{nm} Emotions Set", f"Funny {nm} Character"]
        tags = [nm.lower(), "cute", "cartoon", "sticker", "emotion"]
    else:
        title = f"Cute Cartoon Animal Sticker Set, {NAMES[K[0]]}, {NAMES[K[1]]}, {NAMES[K[2]]} And Friends " + (f"All {SAY[M[0]]}" if how == "mood" else "In Different Moods")
        words, tags = ["Cute Animal Stickers", "Animal Emotions Set", "Funny Animal Characters"], [NAMES[k].lower() for k in K[:3]] + ["animals", "cute", "cartoon", "sticker", "emotion"]
    return doc, _info("mood_animals", words[0], title, words, "Little animals, each in another mood.", tags + ["kawaii", "funny", "expression", "character", "mascot", "feelings", "kids"], spots[:3], bg)


STYLES = {"mood_animals": "Animals with moods (stickers)"}
GENERATORS = {"mood_animals": mood_animals}
